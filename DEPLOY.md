# DEPLOY.md — Journal de déploiement & configuration GitHub

Ce document trace l'ensemble des opérations de déploiement et de configuration effectuées sur **GitHub** pour le dépôt de démonstration **PulseBoard (AGY Cloud × GitHub × BMAD)**.

---

## 1. Liens essentiels

| Ressource | URL |
| :--- | :--- |
| **Dépôt GitHub** | https://github.com/tonyriyanto/pulseboard-agy-bmad-demo |
| **Tableau de bord live (GitHub Pages)** | https://tonyriyanto.github.io/pulseboard-agy-bmad-demo/ |
| **Issues (déclenchement AGY)** | https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/issues |
| **Pull Requests** | https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/pulls |
| **GitHub Actions (CI & Pages)** | https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/actions |

---

## 2. Opérations réalisées sur GitHub

### 2.1 Initialisation Git & Push initial sur `main`
Un dépôt Git autonome a été initialisé localement sur la branche `main` puis poussé vers le dépôt distant :

```powershell
git init -b main
git remote add origin https://github.com/tonyriyanto/pulseboard-agy-bmad-demo.git
git add .
git commit -m "feat(story-001): initialize PulseBoard MVP with BMAD docs and GitHub Actions"
git push -u origin main
```

- **Commit initial** : `ddd5f5b` (24 fichiers : socle Python `src/pulseboard/`, tests `pytest`, template `index.html.j2`, artefacts BMAD `docs/` + `_bmad/`, workflows CI & Pages).
- **Workflow CI déclenché automatiquement** : `CI — Lint, Test & Build` (run `50511677444`) → **Succès (14 s)** (`ruff check .`, `pytest -v`, `python -m pulseboard build`).

---

### 2.2 Création des Labels GitHub
Les 5 labels normalisés du workflow **AGY × BMAD** ont été créés via `gh label create --force` :

| Label | Couleur | Description |
| :--- | :---: | :--- |
| `agy-ready` | `#0E8A16` | Prêt à être traité par AGY au prochain cycle horaire |
| `agy-pr-opened` | `#1D76DB` | Pull Request ouverte par AGY, en attente de revue |
| `agy-blocked` | `#D93F0B` | Besoin incomplet ou ambigu - action humaine requise |
| `bmad-story` | `#5319E7` | Story gérée selon le framework BMAD-METHOD |
| `demo` | `#FBCA04` | Issue de démonstration |

Commandes exécutées :
```powershell
gh label create "agy-ready" --repo tonyriyanto/pulseboard-agy-bmad-demo --color "0E8A16" --description "Pret a etre traite par AGY au prochain cycle horaire" --force
gh label create "agy-pr-opened" --repo tonyriyanto/pulseboard-agy-bmad-demo --color "1D76DB" --description "Pull Request ouverte par AGY, en attente de revue" --force
gh label create "agy-blocked" --repo tonyriyanto/pulseboard-agy-bmad-demo --color "D93F0B" --description "Besoin incomplet ou ambigu - action humaine requise" --force
gh label create "bmad-story" --repo tonyriyanto/pulseboard-agy-bmad-demo --color "5319E7" --description "Story geree selon le framework BMAD-METHOD" --force
gh label create "demo" --repo tonyriyanto/pulseboard-agy-bmad-demo --color "FBCA04" --description "Issue de demonstration" --force
```

---

### 2.3 Permissions GitHub Actions
Les permissions par défaut des workflows ont été passées en **Read and write** (`default_workflow_permissions=write`) afin de permettre les déploiements GitHub Pages et opérations de workflow :

```powershell
gh api --method PUT repos/tonyriyanto/pulseboard-agy-bmad-demo/actions/permissions/workflow `
  -f default_workflow_permissions=write `
  -F can_approve_pull_request_reviews=false
```

---

### 2.4 Activation & vérification de GitHub Pages
GitHub Pages a été activé en mode **GitHub Actions (`build_type=workflow`)** avec **HTTPS forcé** :

```powershell
gh api --method POST repos/tonyriyanto/pulseboard-agy-bmad-demo/pages -f build_type=workflow
```

Le workflow `Deploy PulseBoard to GitHub Pages` (`.github/workflows/pages.yml`) a ensuite été déclenché et vérifié :

```powershell
gh workflow run pages.yml --repo tonyriyanto/pulseboard-agy-bmad-demo
```

- **Run vérifié** : `50511782915` → **Succès** (`build` en 16 s + `deploy` en 11 s).
- **Vérification HTTP** : `https://tonyriyanto.github.io/pulseboard-agy-bmad-demo/` retourne **HTTP 200** et affiche bien le dashboard **PulseBoard** ainsi que `STORY-001`.

---

### 2.5 Protection de la branche `main` (Gouvernance HITL)
Une règle de protection stricte a été appliquée sur `main` via l'API GitHub afin de garantir le **HITL (Human-in-the-Loop)** techniquement (aucun push direct autorisé même via un token OAuth admin, passage obligatoire par Pull Request + CI verte) :

- **Pull Request obligatoire avant merge** (`required_pull_request_reviews`, `required_approving_review_count: 0` en mode démo solo afin que le propriétaire du dépôt puisse reviewer et merger lui-même ; à passer à `>= 1` avec compte bot dédié en entreprise).
- **Check CI obligatoire** : `test-and-build` (job du workflow `.github/workflows/ci.yml`).
- **Force push et suppression de branche désactivés** (`allow_force_pushes: false`, `allow_deletions: false`).
- **`enforce_admins: true`** : applique strictement la protection y compris aux administrateurs (empêche techniquement l'agent connecté via l'OAuth du propriétaire de pusher directement sur `main` ou de contourner la CI).

Commande exécutée (payload JSON envoyé à `PUT /repos/tonyriyanto/pulseboard-agy-bmad-demo/branches/main/protection`) :
```json
{
  "required_status_checks": {
    "strict": false,
    "contexts": ["test-and-build"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 0,
    "dismiss_stale_reviews": false
  },
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
```

---

### 2.6 Environnement `github-pages` avec relecteur requis (HITL #4 — Publier)
Un verrou d'approbation humaine a été activé sur l'environnement GitHub Actions `github-pages` : après le merge d'une PR sur `main`, le job `deploy` de `.github/workflows/pages.yml` passe en état **Waiting** jusqu'à ce que le mainteneur clique sur **Actions → Review deployments → Approve and deploy**.

- **Relecteur requis** : `tonyriyanto` (`id: 116257920`).
- **`can_admins_bypass: false`** : les administrateurs ne peuvent pas contourner l'approbation.
- **`prevent_self_review: false`** : autorise le mainteneur solo à approuver en démo (en entreprise, passer `prevent_self_review: true` et désigner un second compte relecteur).
- **Politique de branche préservée** : `custom_branch_policies: true` (compatibilité GitHub Pages).

Commande exécutée (`PUT /repos/tonyriyanto/pulseboard-agy-bmad-demo/environments/github-pages`) :
```json
{
  "can_admins_bypass": false,
  "prevent_self_review": false,
  "reviewers": [{ "type": "User", "id": 116257920 }],
  "deployment_branch_policy": {
    "protected_branches": false,
    "custom_branch_policies": true
  }
}
```

---

## 3. Étape finale OBLIGATOIREMENT MANUELLE : Antigravity Cloud (`agy`)

> **⚠️ ACTION MANUELLE REQUISE — NON AUTOMATISABLE VIA CLI/API**
>
> Contrairement à toute la configuration GitHub ci-dessus, la connexion du dépôt à **Google Antigravity Cloud (Remote Agents)** et l'activation de l'**Automation planifiée** doivent **impérativement être réalisées manuellement par un humain** :
> 1. **Autorisation GitHub OAuth interactive** : l'association du dépôt à un projet Remote Agents exige une validation OAuth explicite.
> 2. **Activation de la tâche planifiée Cloud** : la CLI `agy` ne propose pas de commande non-interactive pour créer et activer une *Scheduled Automation* dans le cloud (un timer local `/schedule` ne convient pas car il s'arrête dès que le poste local est éteint).

La configuration GitHub est 100 % terminée. Choisissez l'une des **2 procédures manuelles** ci-dessous (< 1 minute) :

### Option A — Via l'interface web (recommandé, le plus rapide)
1. Ouvrir **https://antigravity.google.com** et se connecter avec un compte éligible aux Remote Agents (Google AI Pro/Ultra, Workspace éligible ou projet GCP).
2. Cliquer sur **Create Project** (ex. `pulseboard-agy-bmad-demo`) → **Add Resource → GitHub**.
3. Valider l'autorisation **GitHub OAuth** et sélectionner le dépôt **`tonyriyanto/pulseboard-agy-bmad-demo`** (droits `Contents`, `Issues`, `Pull requests` en lecture/écriture).
4. Ouvrir l'onglet **Automations** → **Create with Prompt** (ou taper `/automation` dans une conversation de ce projet) :
   - **Nom** : `PulseBoard Hourly BMAD Worker`
   - **Fréquence (Cron)** : `0 * * * *` (toutes les heures, fuseau `Europe/Paris`)
   - **Prompt** : copier-coller intégralement le prompt autonome de la **section 5 de [SPEC.md](SPEC.md)**
5. Cliquer sur **Run now** pour valider une première exécution à vide, puis basculer manuellement l'Automation de **Paused** à **Active**.

### Option B — Depuis le terminal via une session interactive `agy --remote-agent`
1. Lancer une session cloud interactive dédiée au projet :
   ```powershell
   agy --remote-agent --new-project
   ```
2. Dans la session interactive, exécuter `/projects` → **Add Resource → GitHub**, compléter l'autorisation OAuth et sélectionner **`tonyriyanto/pulseboard-agy-bmad-demo`**.
3. Dans cette même session remote, exécuter `/automation`, configurer la cadence horaire (`0 * * * *`, fuseau `Europe/Paris`), fournir le prompt autonome de la **section 5 de [SPEC.md](SPEC.md)**, puis valider et activer l'Automation (**Active**).

Une fois l'Automation active, suivez le déroulé de **[BMAD_DEMO.md](BMAD_DEMO.md)** pour tester une première Issue `agy-ready` et préparer la démonstration.

---

## 4. Commandes utiles d'exploitation & vérification

```powershell
# Vérifier les derniers runs CI et GitHub Pages
gh run list --repo tonyriyanto/pulseboard-agy-bmad-demo --limit 10

# Vérifier les labels présents sur le dépôt
gh label list --repo tonyriyanto/pulseboard-agy-bmad-demo

# Relancer manuellement le déploiement GitHub Pages
gh workflow run pages.yml --repo tonyriyanto/pulseboard-agy-bmad-demo

# Vérifier l'état de la protection de branche main
gh api repos/tonyriyanto/pulseboard-agy-bmad-demo/branches/main/protection

# Lister les Issues prêtes pour AGY
gh issue list --repo tonyriyanto/pulseboard-agy-bmad-demo --label agy-ready
```
