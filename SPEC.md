# SPEC.md — Démo AGY Cloud Execution × GitHub × BMAD (Python)

## 1. Objectif du projet

Ce document spécifie le projet de démonstration **PulseBoard** (*Self-Evolving Status & KPI Board*), conçu pour démontrer trois capacités clés de manière simple, visuelle et reproductible :

1. **Exécution autonome sur Gemini Cloud (`agy` Remote Agents & Scheduled Automations)** : un agent Antigravity s'exécute automatiquement **toutes les heures** sur l'infrastructure cloud Google, sans que le poste local du développeur soit allumé.
2. **Intégration native avec GitHub** : toute modification demandée sur GitHub (création d'une *Issue* ou mise à jour d'une *Story*) est détectée lors du cycle horaire, transformée en code testé, livrée via une *Pull Request*, puis visible en ligne dès le merge via **GitHub Pages**.
3. **Développement structuré avec le framework BMAD-METHOD en Python** : l'agent ne fait pas de génération de code opportuniste (« *vibe coding* »). Il suit un processus Agile piloté par des artefacts versionnés dans le dépôt (`docs/prd.md`, `docs/architecture.md`, `docs/stories/`), avec spécification des critères d'acceptation, implémentation Python propre et couverture de tests `pytest`.

---

## 2. Présentation fonctionnelle : PulseBoard

**PulseBoard** est un générateur statique léger en **Python** qui produit un tableau de bord HTML moderne (`dist/index.html`) présentant la santé et les indicateurs clés (KPI) d'une équipe ou d'un projet.

### Pourquoi ce projet est idéal pour la démo
- **Zéro infrastructure applicative à gérer** : le site généré est 100 % statique et hébergé gratuitement sur **GitHub Pages**.
- **Preuve visuelle instantanée** : toute évolution demandée sur GitHub (nouvelle carte KPI, règle d'alerte, thème visuel, filtre…) se traduit par une modification immédiate et visible dans le navigateur après merge.
- **Traçabilité BMAD intégrée** : le bas du tableau de bord affiche automatiquement une section **« Livré par AGY × BMAD »** alimentée par les stories terminées dans `docs/stories/`.

### Périmètre initial (MVP — v0.1)
Le socle initial du projet contient volontairement un périmètre minimaliste et propre :
- **Chargement de données** depuis un fichier structuré `data/metrics.yaml` (nom du projet, statut global, liste de KPI avec valeur, unité, tendance et seuil).
- **Moteur de calcul & validation** en Python (`src/pulseboard/`) calculant le statut de chaque indicateur (`ok`, `warning`, `critical`) et les statistiques globales.
- **Rendu HTML autonome** via `Jinja2` (`templates/index.html.j2`) générant `dist/index.html` (CSS inline ou fichier statique unique dans `dist/`).
- **Journal des livraisons BMAD** : lecture des métadonnées des stories `Done` dans `docs/stories/` pour afficher l'historique des fonctionnalités ajoutées par l'agent.
- **Suite de tests automatisés** (`pytest`) couvrant le chargement YAML, les règles métiers et la génération HTML.

---

## 3. Architecture technique & arborescence cible

### Stack technique
- **Langage** : Python 3.11+
- **Dépendances runtime** : `Jinja2`, `PyYAML`
- **Tests & Qualité** : `pytest`, `ruff` (lint/format)
- **Packaging** : `pyproject.toml` (compatible `uv` et `pip`)
- **CI/CD & Hébergement** : GitHub Actions + GitHub Pages
- **Méthodologie** : BMAD-METHOD (artefacts markdown versionnés dans le repo)

### Arborescence du dépôt
```text
pulseboard/
├── SPEC.md                          # Présente spécification
├── BMAD_DEMO.md                     # Conducteur de démo step-by-step
├── README.md                        # Présentation rapide + lien vers le site live
├── pyproject.toml                   # Configuration Python, dépendances, pytest, ruff
├── _bmad/                           # Configuration & instructions du framework BMAD
│   └── config.yaml                  # Règles d'exécution, personas et conventions
├── docs/                            # Artefacts vivants BMAD (source de vérité)
│   ├── prd.md                       # Product Requirements Document
│   ├── architecture.md              # Architecture technique & conventions Python
│   └── stories/                     # User Stories numérotées (ex: story-001.md)
│       └── story-001-mvp.md         # Story socle déjà livrée (statut: Done)
├── data/
│   └── metrics.yaml                 # Données d'entrée du tableau de bord
├── src/
│   └── pulseboard/
│       ├── __init__.py
│       ├── loader.py                # Lecture & validation de metrics.yaml et stories
│       ├── evaluator.py             # Règles métiers (statuts KPI, santé globale)
│       ├── renderer.py              # Génération de dist/index.html via Jinja2
│       └── cli.py                   # Point d'entrée CLI (`python -m pulseboard build`)
├── templates/
│   └── index.html.j2                # Template HTML/CSS du dashboard
├── tests/
│   ├── test_loader.py
│   ├── test_evaluator.py
│   └── test_renderer.py
└── .github/
    ├── ISSUE_TEMPLATE/
    │   └── bmad-story.md            # Formulaire d'Issue prêt pour déclencher AGY
    └── workflows/
        ├── ci.yml                   # Exécute ruff + pytest + build sur chaque PR
        └── pages.yml                # Génère et publie dist/ sur GitHub Pages au merge sur main
```

---

## 4. Fonctionnement de la boucle autonome (AGY Cloud × BMAD × GitHub)

À chaque heure pile, l'automation **Antigravity Cloud** démarre dans un environnement sandbox isolé avec un contexte neuf et exécute le flux suivant :

```text
[Humain sur GitHub]
   │  Ouvre une Issue avec le label `agy-ready`
   ▼
[Antigravity Cloud — Cron horaire : 0 * * * *]
   │  1. Clone / synchronise le dépôt (branche `main`)
   │  2. Recherche la plus ancienne Issue ouverte portant le label `agy-ready`
   │     └─ Si aucune Issue : arrêt propre (aucun commit, aucun bruit)
   ▼
[Cycle BMAD-METHOD]
   │  3. Rôle PM / Scrum :
   │     • Crée `docs/stories/story-XXX-<slug>.md` (Contexte, User Story,
   │       Critères d'Acceptation vérifiables, Plan de tâches, Statut: In Progress)
   │     • Met à jour `docs/prd.md` si la fonctionnalité étend le produit
   │  4. Rôle Architect :
   │     • Vérifie/met à jour `docs/architecture.md` si un module ou schéma évolue
   │  5. Rôle Dev (Python) :
   │     • Crée une branche dédiée `feat/issue-<num>-<slug>`
   │     • Implémente le code Python + template Jinja2 + données si nécessaire
   │     • Écrit les tests unitaires `pytest` correspondant aux critères d'acceptation
   │  6. Rôle QA :
   │     • Exécute `pytest`, `ruff check`, et `python -m pulseboard build`
   │     • Vérifie la génération propre de `dist/index.html`
   │     • Passe la story BMAD au statut `Done` (ou `Ready for Review`)
   ▼
[Livraison sur GitHub]
   │  7. Push de la branche + ouverture d'une Pull Request (`Closes #<num>`)
   │     contenant le résumé BMAD, les fichiers modifiés et le résultat des tests
   │  8. Mise à jour des labels de l'Issue (`agy-ready` → `agy-pr-opened`)
   │     et publication d'un commentaire avec le lien vers la PR
   ▼
[Validation humaine & déploiement]
      9. Revue & Merge de la PR sur `main`
     10. GitHub Actions (`pages.yml`) déploie `dist/index.html` sur GitHub Pages (< 1 min)
```

### Garde-fous d'exécution & HITL (Human-in-the-Loop — 4 portes)
- **Porte HITL #1 — Lancer (`agy-ready`)** : l'humain ouvre l'Issue et pose délibérément le label `agy-ready` (non pré-coché par défaut ; seuls les collaborateurs étiquettent). Si aucune Issue ne porte `agy-ready`, ou si une PR est déjà ouverte, l'agent est **idempotent** et s'arrête proprement.
- **Porte HITL #2 — Clarifier (`agy-blocked`)** : si une Issue est incomplète ou ambiguë, l'agent ne devine pas : il pose ses questions en commentaire, remplace `agy-ready` par `agy-blocked` et rend la main à l'humain.
- **Porte HITL #3 — Merger (PR Gate)** : aucun push direct sur `main` (`enforce_admins: true`), **interdiction stricte pour l'agent de merger ou d'activer l'auto-merge** ; toute modification passe par une Pull Request atomique (1 seule Issue par heure), validée par la CI (`test-and-build`) et mergée **exclusivement par un humain**.
- **Porte HITL #4 — Publier (`github-pages`)** : l'environnement GitHub Actions `github-pages` impose un **relecteur requis (`required_reviewers`, `can_admins_bypass: false`)** ; après merge sur `main`, le mainteneur clique sur **Review deployments → Approve and deploy** pour publier en ligne.
- *Limite assumée (démo solo)* : l'agent agit avec l'identité OAuth du mainteneur, donc GitHub ne peut pas les distinguer. Pour un verrou strict en entreprise, faire relire/approuver par un **second compte** (ou un compte bot non-admin dédié).

---

## 5. Prompt autonome de référence (BMAD-METHOD v7.2.1 pour l'Automation AGY Cloud)

Ce prompt autonome est configuré dans l'Automation horaire d'Antigravity (`/automation`, cron `0 * * * *`). Il s'appuie sur les **skills officiels BMAD-METHOD v7.2.1** installés dans `.agents/skills/` (`bmad-agent-pm`, `bmad-agent-po`, `bmad-agent-architect`, `bmad-agent-dev`, `bmad-build-auto`, `bmad-code-review`) et impose une **trace explicite des 4 personas & Quality Gates BMAD** :

```text
Tu es un orchestrateur autonome opérant sur le dépôt PulseBoard avec le framework officiel BMAD-METHOD v7.2.1 installé dans `.agents/skills/` et `_bmad/config.toml`.

ÉTAPE 0 — Synchronisation & Backlog GitHub
1. Lis `AGENTS.md`, `_bmad/config.toml`, `docs/prd.md`, `docs/architecture.md`, `docs/sprint-status.yaml` et les stories existantes dans `docs/stories/`.
2. Synchronise-toi avec `main` et liste les Issues GitHub ouvertes ayant le label `agy-ready` sans PR associée.
   - Si aucune Issue `agy-ready` n'existe : termine immédiatement avec le message "BMAD Orchestrator — Aucune Issue agy-ready en attente.".
   - S'il y en a plusieurs : traite uniquement la plus ancienne (1 seule Issue par exécution).
3. Si l'Issue est trop ambiguë : commente l'Issue avec tes questions, remplace `agy-ready` par `agy-blocked`, puis arrête-toi.

EXÉCUTION OBLIGATOIRE EN 4 PHASES BMAD-METHOD (trace visible par persona)
Pour chaque phase ci-dessous, consulte le skill officiel correspondant dans `.agents/skills/` (ou délègue à un sous-agent dédié si disponible) et structure clairement ta trace et tes livrables :

### Phase 1/4 — [BMAD · John (PM) & Sofia (PO)] (`bmad-agent-pm` / `bmad-agent-po`)
- Crée la branche git `feat/issue-<numero>-<slug>` depuis `main`.
- Crée `docs/stories/story-<NNN>-<slug>.md` avec frontmatter YAML (`id`, `title`, `status: "In Progress"`, `issue: "#<numero>"`, `delivered_by: "AGY Cloud × BMAD v7.2.1"`).
- Rédige la section `## 1. Spécification Produit (BMAD · PM/PO)` : User Story, critères d'acceptation numérotés et testables (`AC1`, `AC2`, ...), hors-périmètre.
- Ajoute la story dans `docs/sprint-status.yaml` (`status: in-progress`).

### Phase 2/4 — [BMAD · Winston (Architect)] (`bmad-agent-architect`)
- Vérifie la conformité avec `docs/architecture.md` (modularité Python, zéro CDN externe, typage strict).
- Ajoute dans la story la section `## 2. Conception Technique (BMAD · Architect)` : fichiers impactés, décisions d'architecture, cas limites et risques identifiés.
- Mets à jour `docs/architecture.md` si un contrat ou module évolue.

### Phase 3/4 — [BMAD · Amelia (Dev)] (`bmad-agent-dev` / `bmad-build-auto`)
- Implémente les changements Python / Jinja2 / YAML conformément au plan validé par Winston.
- Ajoute les tests unitaires et de rendu `pytest` couvrant 100 % des AC.
- Complète dans la story la section `## 3. Journal d'Implémentation (BMAD · Dev)` avec une table de traçabilité `AC → Fichiers modifiés → Tests pytest`.

### Phase 4/4 — [BMAD · Adversarial Code Review & QA Gate] (`bmad-code-review`)
- Effectue une revue adversariale critique du diff (cas limites, régressions, respect des AC, qualité code).
- Exécute (en utilisant le python système hors ligne si `uv` n'a pas accès réseau, cf. `AGENTS.md`) :
  - `pytest -v`
  - `ruff check .`
  - `python -m pulseboard build` (vérifie la présence des éléments attendus dans `dist/index.html`)
- Si un défaut est trouvé, corrige-le et relance la vérification jusqu'à obtenir 100 % vert.
- Ajoute dans la story la section `## 4. Revue Adversariale & QA Gate (BMAD · Code Review)` avec verdict explicite `QA GATE: PASS`, puis passe la story à `status: "Done"` (dans le frontmatter et dans `docs/sprint-status.yaml`).

LIVRAISON GITHUB & COMPTE-RENDU FINAL (HITL STRICT)
1. Commit et push uniquement sur la branche `feat/issue-<numero>-<slug>` (NE JAMAIS pusher sur `main`).
2. Ouvre une Pull Request vers `main` — **NE JAMAIS merger la PR ni activer l'auto-merge** (`gh pr merge` strictement interdit : la validation et le merge sont exclusivement humains — HITL) :
   - Titre : `feat(story-<NNN>): <titre court>`
   - Corps incluant obligatoirement :
     - `Closes #<numero>`
     - Un tableau **BMAD Quality Gates & HITL** (`Phase 1 PM/PO ✅ | Phase 2 Architect ✅ | Phase 3 Dev ✅ | Phase 4 Adversarial Review / QA: PASS ✅ | Phase 5 HITL Merge Humain ⏳`)
     - Le lien vers `docs/stories/story-<NNN>-<slug>.md` et `docs/sprint-status.yaml`
     - La table de traçabilité `AC → Tests pytest` et le résultat des commandes (`pytest`, `ruff`, `build`).
3. Sur l'Issue GitHub : retire `agy-ready`, ajoute `agy-pr-opened`, et poste un commentaire contenant le lien PR + le tableau des 4 Gates BMAD et mentionnant que la PR attend la revue humaine (HITL).
4. Dans ta réponse finale d'exécution cloud, présente explicitement le récapitulatif structuré par les **4 phases BMAD (John/Sofia, Winston, Amelia, Code Review QA Gate)** + le statut **HITL : en attente de revue et merge humain**.
```

---

## 6. Prérequis à configurer avant la démo

### 6.1 Prérequis sur GitHub

#### A. Création du dépôt
- [ ] Créer un dépôt GitHub dédié (ex. `pulseboard-agy-bmad-demo`).
- [ ] **Visibilité recommandée** : **Public** (permet d'utiliser **GitHub Pages** gratuitement sans plan payant, et rend la démo immédiatement consultable par le public via URL/QR code).

#### B. Activation de GitHub Pages
- [ ] Aller dans **Settings → Pages**.
- [ ] Dans *Build and deployment → Source*, sélectionner **GitHub Actions**.
- [ ] Après le premier push sur `main`, noter l'URL publique du site : `https://<votre-org-ou-user>.github.io/<nom-du-repo>/`.

#### C. Permissions GitHub Actions
- [ ] Aller dans **Settings → Actions → General**.
- [ ] Dans *Workflow permissions*, sélectionner **Read and write permissions** (nécessaire pour le déploiement Pages et les statuts).
- [ ] Sauvegarder.

#### D. Création des Labels GitHub
Aller dans **Issues → Labels** et créer les 5 labels suivants :

| Label | Couleur suggérée | Rôle |
| :--- | :--- | :--- |
| `agy-ready` | `#0E8A16` (Vert) | Déclencheur : indique à `agy` que l'Issue est prête à être traitée au prochain cycle horaire. |
| `agy-pr-opened` | `#1D76DB` (Bleu) | Posé automatiquement par `agy` une fois la Pull Request créée. |
| `agy-blocked` | `#D93F0B` (Rouge) | Posé par `agy` si le besoin est incomplet ou ambigu. |
| `bmad-story` | `#5319E7` (Violet) | Identifie les demandes suivies via le workflow BMAD. |
| `demo` | `#FBCA04` (Jaune) | Optionnel : permet de filtrer rapidement les Issues de démonstration. |

#### E. Protection de la branche `main` & Environnement `github-pages` (Gouvernance HITL 4 portes)
- [ ] Aller dans **Settings → Branches** (ou **Rules → Rulesets**).
- [ ] Ajouter une règle sur `main` :
  - [x] **Require a pull request before merging** (empêche tout push direct, y compris par l'agent).
  - [x] **Require status checks to pass before merging** → sélectionner le job CI (`test-and-build` défini dans `.github/workflows/ci.yml`).
  - [x] **Do not allow bypassing the above settings (`enforce_admins: true`)** : indispensable pour que même un agent connecté via OAuth admin ne puisse techniquement ni pusher sur `main` ni contourner la CI.
  - *Mode démo solo vs entreprise* : laisser `required_approving_review_count: 0` en démo solo afin de pouvoir merger vous-même après revue ; en équipe/entreprise, passer à `>= 1` approbation + compte bot non-admin dédié.
- [ ] Aller dans **Settings → Environments → `github-pages`** :
  - [x] Cocher **Required reviewers** et ajouter le mainteneur (ou un second compte relecteur en entreprise), avec `can_admins_bypass: false` (et `prevent_self_review: false` en solo). Ainsi, chaque déploiement Pages attend une approbation humaine explicite (**HITL #4**).

#### F. Authentification & accès pour l'agent
- [ ] Vérifier que l'application GitHub d'**Antigravity** est autorisée sur ce dépôt avec les droits :
  - `Contents`: Read & Write (cloner, créer des branches, pusher)
  - `Issues`: Read & Write (lire les issues, commenter, modifier les labels)
  - `Pull requests`: Read & Write (ouvrir les PR)
- [ ] Si l'agent utilise `gh` CLI ou un token dans l'environnement cloud, préparer un **Fine-grained Personal Access Token (PAT)** limité uniquement à ce dépôt avec les mêmes 3 permissions (et le stocker en secret côté environnement cloud, jamais dans le repo).

---

### 6.2 Prérequis sur Google Antigravity (Cloud Execution)

- [ ] Disposer d'un compte Google éligible à **Antigravity Remote Agents / Cloud Execution** (Google AI Pro, AI Ultra, Google Workspace éligible ou projet GCP).
- [ ] Accéder à la console web Antigravity (`antigravity.google.com`) et **connecter le dépôt GitHub** `pulseboard-agy-bmad-demo`.
- [ ] Créer l'**Automation planifiée** (via `/automation` dans une session remote ou depuis l'onglet *Automations*) :
  - **Nom** : `PulseBoard Hourly BMAD Worker`
  - **Planification (Cron)** : `0 * * * *` (toutes les heures)
  - **Fuseau horaire** : `Europe/Paris`
  - **Prompt** : coller le prompt autonome de la section 5.
  - **Statut** : `Active`.
- [ ] Effectuer **au moins 1 exécution test (dry-run)** avant le jour J :
  1. Test sans Issue `agy-ready` → vérifier que l'agent sort proprement sans rien modifier.
  2. Test avec 1 Issue réelle `agy-ready` → vérifier la création de la story BMAD, les tests `pytest`, la PR ouverte et le changement de label `agy-ready` → `agy-pr-opened`.

---

## 7. Critères de réussite de la démo

La démo est considérée comme réussie si le public constate de bout en bout :
1. Une **configuration horaire réelle** sur Gemini Cloud (historique de runs visible dans Antigravity).
2. Une **modification initiée uniquement depuis l'interface GitHub** (zéro code tapé localement, zéro IDE ouvert).
3. La production automatique d'artefacts **BMAD** (`docs/stories/story-XXX.md`) alignés avec le PRD et l'architecture.
4. Une **Pull Request propre avec CI verte (`pytest`)** qui respecte la protection de `main`.
5. Un **changement visible en direct sur l'URL GitHub Pages** moins d'une minute après le merge.
