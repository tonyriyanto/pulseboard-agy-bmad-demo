# AGENTS.md — Contexte Projet PulseBoard (BMAD-METHOD v7.2.1)

Ce dépôt utilise officiellement **BMAD-METHOD v7.2.1** (`Core Tools` + `Method`) installé dans `.agents/skills/` et configuré dans `_bmad/config.toml`.

## Architecture & Commandes Python
- **Code source** : `src/pulseboard/` (`models.py`, `loader.py`, `evaluator.py`, `renderer.py`, `cli.py`)
- **Template HTML** : `templates/index.html.j2` (autonome, zéro CDN externe)
- **Données** : `data/metrics.yaml`
- **Tests** : `tests/` (`pytest -v`)
- **Lint** : `ruff check .` (longueur max 100, `.agents/` et `_bmad/` exclus)
- **Build statique** : `python -m pulseboard build` → génère `dist/index.html`

> **Note environnement cloud hors ligne (Gemini Cloud Sandbox) :**
> Si la VM n'a pas accès à PyPI, utiliser l'interpréteur `python3` système (où `jinja2` et `yaml` sont préinstallés) avec `PYTHONPATH=src` pour exécuter `pytest`, `python3 -m pulseboard build`, ainsi que les scripts BMad (`python3 _bmad/scripts/render_skill.py ...` si `uv run --no-cache` échoue hors ligne).

## Règles BMAD-METHOD obligatoires pour les runs autonomes (`agy`)
1. **Artefacts vivants** : lire `docs/prd.md`, `docs/architecture.md`, `docs/sprint-status.yaml` et les stories existantes dans `docs/stories/`.
2. **Skills officiels installés** (`.agents/skills/`) :
   - **PM / PO** : `bmad-agent-pm` (John) / `bmad-agent-po` (Sofia) — formalisation de la story, critères d'acceptation EARS/numérotés, mise à jour de `docs/sprint-status.yaml`.
   - **Architect** : `bmad-agent-architect` (Winston) — revue d'impact technique, invariants `docs/architecture.md`, risques et plan de fichiers.
   - **Dev** : `bmad-agent-dev` (Amelia) / `bmad-build-auto` — implémentation Python propre + tests `pytest` liés 1-à-1 aux AC.
   - **Review / QA** : `bmad-code-review` / `bmad-review` — revue adversariale (cas limites, conformité AC, `ruff`, `pytest`, build) et verdict explicite **`QA GATE: PASS`**.
3. **Traçabilité obligatoire** :
   - Chaque story dans `docs/stories/story-NNN-<slug>.md` doit contenir le frontmatter YAML standard (`id`, `title`, `status: "Done"`, `issue`, `delivered_by: "AGY Cloud × BMAD v7.2.1"`) **et** les 4 sections signées par persona BMAD (`PM`, `Architect`, `Dev`, `QA / Code Review`) avec la matrice `AC → Fichiers → Tests`.
   - Mettre à jour `docs/sprint-status.yaml` à chaque story livrée.
   - Ne jamais pusher directement sur `main` : toujours ouvrir une Pull Request depuis `feat/issue-<num>-<slug>`.
