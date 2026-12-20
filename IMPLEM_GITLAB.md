# IMPLEM_GITLAB.md — Porter PulseBoard (AGY Cloud × BMAD v7.2.1 × HITL) sur GitLab Ultimate

Ce guide détaille comment reproduire l'intégralité de l'architecture **PulseBoard** (**AGY × BMAD-METHOD v7.2.1 × HITL en 4 portes**) dans un environnement **GitLab Ultimate** (GitLab.com SaaS, GitLab Dedicated ou Self-Managed), en tirant parti des contrôles de gouvernance natifs d'Ultimate — ainsi que les **points de vigilance critiques** à anticiper avant la mise en œuvre.

---

## 1. Correspondance d'architecture : GitHub vs GitLab Ultimate

| Brique PulseBoard | Implémentation GitHub (actuelle) | Équivalent GitLab Ultimate | Gain / Différence clé |
| :--- | :--- | :--- | :--- |
| **Demande métier** | GitHub Issue + `.github/ISSUE_TEMPLATE/bmad-story.md` | GitLab Issue + `.gitlab/issue_templates/bmad-story.md` | Identique (syntaxe Markdown + *Quick actions*) |
| **Labels de pilotage** | 5 labels simples (`agy-ready`, `agy-pr-opened`, `agy-blocked`, `bmad-story`, `demo`) | **Scoped Labels** (`agy::ready`, `agy::mr-opened`, `agy::blocked`) + `bmad-story`, `demo` | **Avantage Ultimate** : les *Scoped Labels* (`agy::*`) sont **mutuellement exclusifs** nativement (poser `agy::mr-opened` retire automatiquement `agy::ready`) |
| **Proposition de code** | Pull Request (`Closes #N`) | Merge Request (`Closes #N`) | Équivalent (`glab mr create` / API REST) |
| **CI Lint, Test & Build** | `.github/workflows/ci.yml` | `.gitlab-ci.yml` (stages `quality`, `security`, `build`) | **Avantage Ultimate** : SAST, Secret Detection & Dependency Scanning inclus nativement |
| **Hébergement statique** | GitHub Pages (`dist/` via `pages.yml`) | **GitLab Pages** (job `pages` publiant `public/` ou `publish: dist`) | Supporte le **contrôle d'accès privé** (Pages Access Control) sur dépôt privé |
| **Porte HITL #1 (Lancer)** | Label `agy-ready` non pré-coché | Label `agy::ready` non pré-coché (droits `Reporter`+ requis pour étiqueter) | Identique |
| **Porte HITL #2 (Clarifier)** | Commentaire + label `agy-blocked` | Commentaire + label `agy::blocked` (règle `AGENTS.md` + prompt) | Identique |
| **Porte HITL #3 (Merger)** | Branch Protection (`enforce_admins: true`, CI `test-and-build`) + interdiction `gh pr merge` | **Protected Branch** (`Push: No one`, `Merge: Maintainers`) + **MR Approval Rules** + **Security Approval Policies** + `CODEOWNERS` | **Verrou technique strict** : un compte agent `Developer` **ne peut physiquement pas merger** |
| **Porte HITL #4 (Publier)** | Environment `github-pages` (`required_reviewers`, `can_admins_bypass: false`) | **Protected Environment `pages`** + **Deployment Approvals** (`required_approvals >= 1`) | **Verrou technique strict** : l'agent `Developer` ne peut ni déclencher ni approuver le déploiement |
| **Identité de l'agent** | OAuth du mainteneur (*Limite assumée* en solo) | **Service Account** (Ultimate) ou **Project Access Token** au rôle **`Developer`** | **Lève la limite assumée de GitHub** : séparation cryptographique stricte entre agent et mainteneur |

---

## 2. Choix de topologie d'exécution AGY × GitLab

Contrairement à GitHub, **Antigravity Cloud (`antigravity.google.com`) ne propose pas de connecteur OAuth dépôt natif 1-clic pour GitLab**. Deux topologies sont donc possibles selon votre contexte réseau (GitLab.com SaaS vs GitLab Self-Managed privé) :

### Topologie A — Sandbox AGY Cloud + Connecteur MCP / Token GitLab *(Recommandé pour GitLab.com SaaS)*
- **Exécution** : Scheduled Automation horaire (`0 * * * *`) dans le sandbox managé **Google Antigravity Cloud** (jetons inclus dans l'abonnement AGY : Team Standard/Premium, Gemini Enterprise, AI Pro/Ultra).
- **Connexion GitLab** :
  - **MCP GitLab** installé depuis l'Antigravity MCP Store (lecture/écriture Issues, Merge Requests, commentaires, labels), **et/ou**
  - **Git HTTPS + `glab` CLI / API REST** authentifié par une variable secrète `GITLAB_TOKEN` (Service Account ou Project Access Token `Developer`) injectée dans la configuration d'environnement du projet Remote Agent (`/env-setup`).
- **Avantage FinOps** : si aucune Issue `agy::ready` n'existe, le sandbox AGY s'arrête en ~15 s sans consommer de *compute minutes* GitLab Runner.
- **Limite** : nécessite que votre instance GitLab soit joignable depuis le sandbox AGY Cloud (ok pour `gitlab.com`, bloquant si GitLab Self-Managed est derrière un pare-feu privé).

### Topologie B — GitLab CI/CD Scheduled Pipeline sur Runner interne *(Recommandé pour GitLab Self-Managed / réseau privé)*
- **Exécution** : un **Pipeline Schedule** GitLab (`0 * * * *`) lance un job dédié sur un **GitLab Runner** interne (Kubernetes/Docker) qui exécute `agy` CLI (ou l'SDK Python Antigravity) dans le réseau privé de l'entreprise.
- **Connexion GitLab** : directe en local/intranet vers l'instance GitLab Self-Managed via `GITLAB_TOKEN` (variable CI/CD masquée & protégée) + accès au miroir PyPI interne.
- **Authentification & Facturation LLM (Headless CI/CD)** :
  - Sur un runner CI/CD éphémère, l'OAuth interactif (*Continue with Google*) des plans personnels / Workspace Team ne fonctionne pas, et les clés API personnelles Google AI Studio (`GEMINI_API_KEY` BYOK) ne sont pas supportées en entreprise.
  - Il faut utiliser **Application Default Credentials (ADC)** sur un **projet Google Cloud** (compte de service GCP via `GOOGLE_APPLICATION_CREDENTIALS` ou *Workload Identity Federation*), avec l'API **Vertex AI** (`aiplatform.googleapis.com`) activée, le rôle IAM `roles/aiplatform.user` et la région souhaitée (`eu` pour la résidence des données en Europe) :
    - **Google Cloud Project Pay As You Go (PAYG)** : **facturé au token** au tarif API sur Cloud Billing (zéro quota inclus, ToS Google Cloud, télémétrie désactivée).
    - **Gemini Enterprise** *(si votre entreprise dispose de licences)* : **quotas mutualisés (*pooled*)** + dépassements facturés au tarif API, sous gouvernance centralisée.
- **Avantage Sécurité** : aucun flux entrant vers votre réseau d'entreprise ; traçabilité complète dans les journaux GitLab CI/CD et les **Audit Events** Ultimate.
- **Optimisation FinOps (Pré-check 0-token)** : placer une vérification API GitLab légère (`curl` / Python) en début de job pour quitter immédiatement (`exit 0`) s'il n'y a aucune Issue `agy::ready` → **0 appel LLM et 0 token facturé** sur les cycles à vide.

---

## 3. Mise en œuvre pas à pas sur GitLab Ultimate

### Étape 1 — Créer l'identité non-humaine de l'agent (Séparation des rôles)

C'est le principal gain de gouvernance de GitLab Ultimate par rapport à la démo solo GitHub : **l'agent n'emprunte jamais l'identité d'un Maintainer**.

1. **Option recommandée (GitLab Ultimate) — Service Account** :
   - Créer un **Group/Instance Service Account** dédié (ex. `agy-bmad-bot`).
   - L'ajouter au projet PulseBoard avec le rôle **`Developer`** (jamais `Maintainer` ni `Owner`).
   - Générer un Personal Access Token sur ce Service Account avec les scopes minimaux : `api`, `read_repository`, `write_repository` et une durée de vie maîtrisée (ex. 90 jours).
2. **Option projet — Project Access Token (PrAT)** :
   - *Settings → Access Tokens → Add new token* : nom `agy-bmad-bot`, rôle **`Developer`**, scopes `api`, `read_repository`, `write_repository`.

> **Effet immédiat sur le HITL :** avec le rôle `Developer`, GitLab **refuse côté serveur (HTTP 403)** toute tentative de l'agent de pusher sur `main`, de merger une Merge Request ou d'approuver un déploiement vers `pages` — même en cas de dérive de prompt.

---

### Étape 2 — Créer les Scoped Labels et le Template d'Issue (HITL #1)

#### A. Créer les labels via `glab` CLI (ou API GitLab)
```bash
PROJECT="mon-groupe/pulseboard-agy-bmad"

glab label create "agy::ready"     --repo "$PROJECT" --color "#0E8A16" --description "HITL #1 : pret pour traitement par AGY"
glab label create "agy::mr-opened" --repo "$PROJECT" --color "#1D76DB" --description "Merge Request ouverte par AGY, en attente de revue"
glab label create "agy::blocked"   --repo "$PROJECT" --color "#D93F0B" --description "HITL #2 : ambiguite, clarification humaine requise"
glab label create "bmad-story"     --repo "$PROJECT" --color "#5319E7" --description "Story geree selon BMAD-METHOD v7.2.1"
glab label create "demo"           --repo "$PROJECT" --color "#FBCA04" --description "Issue de demonstration"
```

#### B. Template d'Issue : `.gitlab/issue_templates/bmad-story.md`
Ne **pas** mettre `/label ~"agy::ready"` dans le template afin que le déclenchement reste un geste humain délibéré (**HITL #1**) :

```markdown
<!-- HITL Gate #1 : ajouter explicitement le label ~"agy::ready" une fois le besoin pret pour AGY. -->

## Besoin utilisateur
En tant qu'utilisateur de PulseBoard, je veux ... afin de ...

## Critères d'acceptation souhaités
- [ ] AC1 : ...
- [ ] AC2 : ...
- [ ] Tests `pytest` ajoutés et passants.

## Contraintes ou notes complémentaires (optionnel)
- ...

/label ~"bmad-story"
```

---

### Étape 3 — Configurer les verrous de branche, MR & Sécurité (HITL #3)

1. **Protected Branch `main`** (*Settings → Repository → Protected branches*) :
   - **Allowed to merge** : `Maintainers` (exclut `agy-bmad-bot` qui est `Developer`).
   - **Allowed to push and merge** : **`No one`** (interdit tout push direct sur `main`, y compris pour les Maintainers — équivalent strict de `enforce_admins: true`).
   - **Allowed to force push** : **Désactivé**.
   - **Require approval from code owners** : **Activé**.

2. **Fichier `CODEOWNERS`** à la racine (protège la gouvernance BMAD/HITL elle-même contre toute modification non relue) :
   ```text
   # Gouvernance AGY, BMAD & CI/CD — validation Maintainer / SecOps obligatoire
   /AGENTS.md @mon-groupe/maintainers
   /.gitlab-ci.yml @mon-groupe/maintainers
   /CODEOWNERS @mon-groupe/maintainers
   /_bmad/ @mon-groupe/maintainers
   /.agents/ @mon-groupe/maintainers
   /docs/architecture.md @mon-groupe/architects
   ```

3. **Merge Request Approvals** (*Settings → Merge requests*) :
   - **Approval rules** : `All eligible users` ou groupe `@mon-groupe/maintainers`, **`Approvals required: 1`** (ou `2` en critique).
   - Cocher :
     - [x] **Prevent approval by author**
     - [x] **Prevent approvals by users who add commits**
     - [x] **Remove all approvals when commits are added** (*Reset approvals on push*)
     - [x] **Pipelines must succeed**
     - [x] **All threads must be resolved**

4. **Security & Compliance Ultimate** (*Secure → Policies → New Merge Request Approval Policy*) :
   - Exiger une approbation AppSec supplémentaire si une MR introduit une vulnérabilité **Critical / High** détectée par **SAST**, **Secret Detection** ou **Dependency Scanning**.
   - Activer **Secret Push Protection** (*Settings → Security & Compliance*) pour rejeter à la volée tout commit contenant un token.

---

### Étape 4 — Configurer l'environnement protégé `pages` (HITL #4)

Dans *Settings → CI/CD → Protected environments* :
1. Sélectionner l'environnement **`pages`** (le créer d'abord via *Operate → Environments* si besoin).
2. **Allowed to deploy** : `@mon-groupe/maintainers` (ou un groupe *Release Managers*). Ne **pas** inclure `Developer` / `agy-bmad-bot`.
3. **Approval rules** :
   - Ajouter le groupe de relecteurs humains requis (`Required approvals: 1`).
   - En entreprise : laisser **Prevent self-approval** activé (l'approbateur du déploiement est distinct de la personne qui a mergé la MR).
   - En POC solo (1 seul humain) : désactiver temporairement *Prevent self-approval* pour pouvoir tester soi-même le clic d'approbation.

---

### Étape 5 — Pipeline `.gitlab-ci.yml` (Lint, Tests, Sécurité Ultimate & Pages HITL)

Remplace `.github/workflows/ci.yml` et `.github/workflows/pages.yml` par un unique fichier `.gitlab-ci.yml` :

```yaml
stages:
  - quality
  - test
  - build
  - deploy

variables:
  PIP_CACHE_DIR: "$CI_PROJECT_DIR/.cache/pip"

# Évite les doubles pipelines (branche + Merge Request)
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH && $CI_OPEN_MERGE_REQUESTS == null
    - if: $CI_PIPELINE_SOURCE == "web"

# Scanners de sécurité inclus dans GitLab Ultimate (stage `test`)
include:
  - template: Security/SAST.gitlab-ci.yml
  - template: Security/Secret-Detection.gitlab-ci.yml

.python-base:
  image: python:3.11-slim
  cache:
    key: pip-pulseboard-py311
    paths:
      - .cache/pip
  before_script:
    - python -m pip install --upgrade pip
    - pip install -e ".[dev]"

lint-and-pytest:
  extends: .python-base
  stage: quality
  script:
    - ruff check .
    - pytest -v --junitxml=report.xml
  artifacts:
    when: always
    reports:
      junit: report.xml

build-static:
  extends: .python-base
  stage: build
  script:
    - python -m pulseboard build --output public
    - test -f public/index.html
  artifacts:
    paths:
      - public
    expire_in: 1 day

# Porte HITL #4 : le job se met en attente d'approbation sur l'environnement protégé `pages`
pages:
  stage: deploy
  needs:
    - job: build-static
      artifacts: true
  script:
    - echo "Publishing PulseBoard static site from public/"
  artifacts:
    paths:
      - public
  environment:
    name: pages
    url: $CI_PAGES_URL
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

> **Note :** GitLab Pages exige que l'artefact déployé soit dans `public/` (ou déclaré via `publish: dist` sur GitLab 16.4+). La CLI PulseBoard supporte déjà `--output public` sans aucune modification du code Python (`src/pulseboard/cli.py`).

#### Complément Topologie B — Job Pipeline Schedule (`agy-scheduled-worker`) avec pré-check 0-token
Si vous utilisez un **GitLab Runner interne** (GitLab Self-Managed privé), ajoutez ce job déclenché uniquement par un **Pipeline Schedule** (`0 * * * *`) :

```yaml
agy-scheduled-worker:
  image: python:3.11-slim
  stage: quality
  tags:
    - private-vpc
  rules:
    - if: $CI_PIPELINE_SOURCE == "schedule"
  variables:
    # Authentification non-interactive GCP Vertex AI (ADC)
    # GOOGLE_APPLICATION_CREDENTIALS ou Workload Identity Federation configuré sur le runner
    CLOUD_ML_REGION: "eu"
  script:
    - |
      # 1. Pré-check 0-token : vérifier s'il existe au moins 1 Issue agy::ready ouverte
      READY_COUNT=$(python3 -c '
      import os, json, urllib.request, urllib.parse
      url = f"{os.environ[\"CI_API_V4_URL\"]}/projects/{os.environ[\"CI_PROJECT_ID\"]}/issues?state=opened&labels=" + urllib.parse.quote("agy::ready")
      req = urllib.request.Request(url, headers={"PRIVATE-TOKEN": os.environ["GITLAB_TOKEN"]})
      with urllib.request.urlopen(req, timeout=15) as r:
          print(len(json.loads(r.read())))
      ')
      if [ "$READY_COUNT" -eq 0 ]; then
        echo "BMAD Orchestrator — Aucune Issue agy::ready en attente (0 token LLM consommé)."
        exit 0
      fi
    # 2. Exécuter l'agent AGY uniquement si une Issue est prête
    - echo "Issue agy::ready détectée ($READY_COUNT) — lancement de l'agent BMAD..."
```

---

### Étape 6 — Adapter `AGENTS.md` et le prompt autonome BMAD v7.2.1 (`SPEC.md` §5)

Les 4 phases BMAD-METHOD v7.2.1 (`John/Sofia → Winston → Amelia → Adversarial Code Review`) restent **100 % identiques**. Seules les interactions forge changent :

| Élément GitHub | Remplacement GitLab Ultimate |
| :--- | :--- |
| CLI `gh issue` / `gh pr` | `glab issue` / `glab mr` (ou outils MCP GitLab / API REST `/api/v4/projects/:id/...`) |
| Pull Request | Merge Request (`glab mr create --source-branch feat/issue-<iid>-<slug> --target-branch main --title "feat(story-<NNN>): ..." --description "..."`) |
| Référence de fermeture | `Closes #<iid>` dans la description de la MR |
| Labels | `agy::ready` → `agy::mr-opened` (ou `agy::blocked` en cas d'ambiguïté) |
| Interdiction HITL #3 | Interdiction stricte d'appeler `glab mr merge`, `--auto-merge` ou `merge_when_pipeline_succeeds=true` (doublée techniquement par le rôle `Developer`) |
| Interdiction HITL #4 | Ne jamais approuver ni déclencher manuellement l'environnement protégé `pages` |

---

## 4. Points de vigilance critiques (Checklist avant passage en production)

### 🔴 Critiques (Bloquants sécurité ou architecture)

1. **Absence de connecteur OAuth dépôt natif GitLab dans Antigravity Cloud**
   - Contrairement à GitHub (`Add Resource → GitHub`), l'attachement d'un projet GitLab dans le sandbox AGY Cloud passe par **MCP GitLab** +/ou **Git HTTPS avec token (`GITLAB_TOKEN`)**.
   - **Action** : valider dès le POC la chaîne complète *clone → push branche → création MR → changement de label* depuis le sandbox cible (Topologie A) ou basculer sur un GitLab Runner interne (Topologie B).

2. **Accessibilité réseau de GitLab Self-Managed / Dedicated**
   - Si votre instance GitLab Ultimate est hébergée sur un réseau privé (VPN, pare-feu corporate, IP allowlisting), le sandbox managé AGY Cloud ne pourra pas l'atteindre directement.
   - **Action** : privilégier la **Topologie B** (GitLab Runner interne), ou exposer un endpoint API/Git restreint via passerelle sécurisée/mTLS si votre politique sécurité l'autorise.

3. **Ne jamais réutiliser le token personnel d'un Maintainer / Owner**
   - Utiliser un PAT personnel d'un Maintainer recréerait exactement la *« Limite assumée »* de GitHub (GitLab ne pourrait plus distinguer l'agent de l'humain).
   - **Action** : utiliser exclusivement un **Service Account** (Ultimate) ou **Project Access Token** au rôle **`Developer`**, et verrouiller `main` sur `Allowed to push: No one` / `Allowed to merge: Maintainers`.

4. **Expiration, rotation et fuite de `GITLAB_TOKEN`**
   - Les *Project Access Tokens* et tokens de Service Account expirent obligatoirement (souvent 30 à 90 jours dans les politiques Ultimate). Un token expiré interrompt silencieusement les runs horaires.
   - **Action** : activer les notifications d'expiration GitLab, stocker le token en variable **Masked & Protected** (jamais dans Git ni dans les logs), et activer **Secret Push Protection** (Ultimate) + le job `Secret-Detection` dans `.gitlab-ci.yml`.

### 🟠 Majeurs (Pièges techniques GitLab CI / Pages)

5. **GitLab Pages : nom du job, dossier `public/` et visibilité privée**
   - Le job de déploiement doit s'appeler **`pages`** (ou utiliser `pages: true` en GitLab récent) et produire un artefact `public/index.html` (via `python -m pulseboard build --output public`).
   - Sur un projet GitLab **Privé**, **GitLab Pages Access Control** exige par défaut une authentification GitLab pour consulter le tableau de bord (à régler dans *Settings → General → Visibility → Pages* selon le public cible).

6. **Verrou `Protected Environments` + `Prevent self-approval` en test solo**
   - Si vous testez seul avec *Prevent self-approval* activé sur l'environnement `pages`, le pipeline déclenché par votre propre merge sur `main` restera bloqué sans personne d'autre pour cliquer *Approve*.
   - **Action** : en POC solo, désactiver *Prevent self-approval* ; en équipe/entreprise, le laisser **activé** avec au moins 2 approbateurs humains éligibles.

7. **Doubles pipelines, `Merged Results Pipelines` et `Merge Trains`**
   - Sans bloc `workflow:rules` explicite dans `.gitlab-ci.yml`, pousser sur une branche qui possède une MR ouverte lance **deux pipelines concurrents** (un *branch pipeline* + un *MR pipeline*).
   - Si votre groupe active **Merge Trains** (Ultimate), veillez à ce que toutes les règles de jobs de `quality` et `build` incluent `$CI_PIPELINE_SOURCE == "merge_request_event"`.

8. **Environnement hors ligne / Miroir PyPI interne**
   - Comme dans le sandbox AGY Cloud, un GitLab Runner d'entreprise isolé n'a souvent pas accès à `pypi.org`.
   - **Action** : conserver BMAD v7.2.1 vendored dans `.agents/skills/` (mode `--copy`, zéro accès `npm`), configurer `PIP_INDEX_URL` / `PIP_TRUSTED_HOST` vers votre registre interne (GitLab Package Registry, Artifactory, Nexus) ou construire une image Docker Python pré-chargée avec `jinja2`, `pyyaml`, `pytest` et `ruff`.

### 🟡 Attention (Exploitation, FinOps & Conformité)

9. **Consommation de *Compute Minutes* & Coût API (Topologie B)**
   - Avec la **Topologie B** (Pipeline Schedule horaire `0 * * * *`), un job runner démarre toutes les heures (720 exécutions/mois) et l'inférence LLM passe par **Vertex AI PAYG** (ou quotas *pooled* **Gemini Enterprise**) : toujours implémenter le **pré-check API GitLab 0-token** avant de démarrer l'agent afin qu'un backlog vide ne coûte aucun token LLM.
   - Avec la **Topologie A**, GitLab CI ne se déclenche que lorsqu'une MR est effectivement ouverte par AGY.

10. **Conformité, Auditabilité & Coexistence avec GitLab Duo**
    - **Audit Events (Ultimate)** : filtrer et exporter vers votre SIEM les événements générés par `agy-bmad-bot` (créations de branches/MR, accès API) afin de disposer d'une piste d'audit complète.
    - **Résidence des données & DLP** : vérifier avec votre DPO/RSSI les conditions contractuelles Antigravity (Gemini Enterprise / Workspace / GCP région UE) avant de connecter des dépôts propriétaires.
    - **Coexistence GitLab Duo** : si votre souscription Ultimate inclut aussi **GitLab Duo**, clarifier la répartition des rôles (ex. *AGY × BMAD* pour le cycle complet Issue → Story → Archi → Dev → QA, et *GitLab Duo* pour la revue de sécurité / explication de vulnérabilités dans l'interface MR) pour éviter que deux agents ne commentent ou modifient la même MR en boucle.

---

## 5. Résumé des 4 portes HITL sur GitLab Ultimate

| Point de contrôle | Geste humain | Ce qui l'impose (GitLab Ultimate) |
| :--- | :--- | :--- |
| **1 · Lancer** | Poser `agy::ready` | GitLab : seuls les membres autorisés étiquettent (non pré-coché dans le template) |
| **2 · Clarifier** | Répondre quand l'agent pose `agy::blocked` | Règle du prompt & `AGENTS.md` (Scoped Label exclusif) |
| **3 · Merger** | Relire la MR, puis **Merge** | **Verrou serveur GitLab** : `main` (`Push: No one`, `Merge: Maintainers`) + agent `Developer` + MR Approvals + `CODEOWNERS` + Security Policies + CI verte |
| **4 · Publier** | **Approuver** le déploiement | **Protected Environment `pages`** : `Allowed to deploy: Maintainers` + `Deployment Approvals >= 1` |

> **Différence majeure avec la démo GitHub solo :** sur GitLab Ultimate avec un **Service Account `Developer`**, il n'y a plus de *« limite assumée »* liée au partage d'identité — la séparation entre l'agent qui propose et l'humain qui décide est **techniquement garantie côté serveur**.
