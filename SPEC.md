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

### Garde-fous d'exécution
- **Atomique** : 1 seule Issue traitée par exécution horaire afin de produire des PR propres, lisibles et faciles à revoir.
- **Sécurisé** : aucun push direct sur `main` ; toute modification passe obligatoirement par une Pull Request validée par la CI (`pytest`).
- **Idempotent** : si aucune Issue ne porte le label `agy-ready`, ou si une PR est déjà ouverte pour l'Issue, l'agent n'effectue aucune modification et termine proprement.
- **Gestion des blocages** : si une Issue est trop ambiguë, l'agent ne devine pas : il commente l'Issue avec ses questions et remplace le label `agy-ready` par `agy-blocked`.

---

## 5. Prompt autonome de référence (pour l'Automation AGY Cloud)

Ce prompt autonome sera configuré dans l'Automation horaire d'Antigravity (`/automation`, cron `0 * * * *`) :

```text
Tu es un agent autonome opérant sur le dépôt PulseBoard selon la méthodologie BMAD-METHOD.

1. Synchronise-toi avec la branche `main` du dépôt GitHub connecté.
2. Liste les Issues GitHub ouvertes ayant le label `agy-ready` et ne possédant pas déjà une PR associée.
   - S'il n'y a aucune Issue `agy-ready`, termine immédiatement en indiquant "Aucune action en attente".
   - S'il y en a plusieurs, sélectionne uniquement la plus ancienne (1 seule Issue par exécution).
3. Lis impérativement `docs/prd.md`, `docs/architecture.md` et les stories existantes dans `docs/stories/`.
4. Si l'Issue est trop floue pour être implémentée sans hypothèse risquée :
   - Commente l'Issue avec les précisions attendues,
   - Remplace le label `agy-ready` par `agy-blocked`, puis arrête-toi.
5. Sinon, applique strictement le flux BMAD :
   - Crée une nouvelle branche git `feat/issue-<numero>-<slug>` depuis `main`.
   - Crée le fichier `docs/stories/story-<NNN>-<slug>.md` avec : référence à l'Issue, User Story, Critères d'Acceptation numérotés, tâches techniques et statut `Done`.
   - Mets à jour `docs/architecture.md` ou `docs/prd.md` uniquement si nécessaire.
   - Implémente l'évolution en Python propre (respect des conventions du projet) et ajoute les tests `pytest` couvrant chaque critère d'acceptation.
   - Exécute les tests (`pytest`), le linter (`ruff check .` si disponible) et la génération (`python -m pulseboard build`) pour vérifier que tout passe à 100 %.
6. Commit et push la branche `feat/issue-<numero>-<slug>`.
7. Ouvre une Pull Request vers `main` :
   - Titre : `feat(story-<NNN>): <titre court>`
   - Corps : référence `Closes #<numero>`, lien vers la story BMAD créée, checklist des critères d'acceptation validés, résumé des résultats `pytest`.
8. Sur l'Issue GitHub : retire le label `agy-ready`, ajoute le label `agy-pr-opened`, et publie un commentaire contenant le lien vers la PR et le résumé BMAD.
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

#### E. Protection de la branche `main` (recommandé pour la crédibilité en démo)
- [ ] Aller dans **Settings → Branches** (ou **Rules → Rulesets**).
- [ ] Ajouter une règle sur `main` :
  - [x] **Require a pull request before merging** (empêche tout push direct, y compris par l'agent).
  - [x] **Require status checks to pass before merging** → sélectionner le job CI (`test-and-build` défini dans `.github/workflows/ci.yml`).
  - *Astuce démo* : ne pas activer « Require approvals from someone else » si vous êtes seul propriétaire du repo, afin de pouvoir merger vous-même la PR d'`agy` pendant la démo.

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
