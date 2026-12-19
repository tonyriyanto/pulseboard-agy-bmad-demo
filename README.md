# PulseBoard — Démo AGY Cloud × GitHub × BMAD (Python)

**PulseBoard** est un générateur Python léger de tableau de bord KPI & Statut statique (`dist/index.html`), déployé automatiquement sur **GitHub Pages** et maintenu de façon autonome selon la méthodologie **BMAD-METHOD** par **Google Antigravity (`agy`)** en exécution cloud horaire.

## Documentation clé
- [SPEC.md](SPEC.md) — Spécification technique, workflow autonome et prérequis GitHub / Antigravity Cloud
- [BMAD_DEMO.md](BMAD_DEMO.md) — Conducteur de démonstration *step-by-step*
- [docs/prd.md](docs/prd.md) — Product Requirements Document (BMAD)
- [docs/architecture.md](docs/architecture.md) — Architecture technique & conventions Python (BMAD)
- [docs/stories/](docs/stories/) — Historique des User Stories livrées

## Démarrage rapide en local

```bash
# Créer un environnement virtuel et installer les dépendances
python -m venv .venv
# Windows PowerShell :
.\.venv\Scripts\Activate.ps1
# Linux / macOS :
# source .venv/bin/activate

pip install -e ".[dev]"

# Lancer les tests
pytest

# Générer le dashboard statique dans dist/index.html
python -m pulseboard build
```

Ouvrez ensuite `dist/index.html` dans votre navigateur.

## Déclencher une évolution autonome via GitHub
1. Ouvrez une **GitHub Issue** (template *BMAD Story*).
2. Ajoutez le label **`agy-ready`**.
3. Lors du prochain cycle horaire sur Gemini Cloud, `agy` génère la story BMAD, implémente le code Python + tests `pytest`, et ouvre une **Pull Request** prête à merger.
4. Après merge sur `main`, **GitHub Actions** publie automatiquement la nouvelle version sur **GitHub Pages**.
