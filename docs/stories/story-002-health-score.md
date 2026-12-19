---
id: "STORY-002"
title: "Score de santé global (0 à 100) calculé automatiquement"
status: "Done"
issue: "#1"
delivered_by: "AGY × BMAD"
---

# STORY-002 — Score de santé global (0 à 100) calculé automatiquement

- **Issue GitHub** : `#1`
- **Statut** : `Done`

## User Story
En tant qu'utilisateur de PulseBoard, je veux voir un **score de santé global sur 100** calculé automatiquement à partir des statuts des KPI de `data/metrics.yaml`, afin d'évaluer la santé du projet en un seul chiffre dans l'en-tête du tableau de bord.

## Critères d'Acceptation
- [x] **AC1 (Règle métier Python)** : Ajouter une fonction `compute_health_score(kpis)` dans `src/pulseboard/evaluator.py` attribuant `100` pts pour un KPI `ok`, `60` pts pour `warning` et `20` pts pour `critical`, puis calculant la moyenne arrondie à l'entier (`round`). Si la liste de KPI est vide, retourner `0`.
- [x] **AC2 (Modèle de vue)** : Exposer `health_score: int` et `health_score_level: str` (`good` si >= 80, `moderate` si 50–79, `poor` si < 50) sur `DashboardViewModel`.
- [x] **AC3 (Affichage HTML)** : Afficher un badge/indicateur lisible **« Score de santé : XX/100 »** dans l'en-tête de `templates/index.html.j2`, stylisé selon le niveau (`good` vert, `moderate` orange, `poor` rouge).
- [x] **AC4 (Tests `pytest`)** : Ajouter des tests unitaires dans `tests/test_evaluator.py` (liste vide, 100 % `ok`, mixte, tous `critical`, seuils `good`/`moderate`/`poor`) et dans `tests/test_renderer.py` (présence du score dans le HTML généré).
- [x] **AC5 (Artefact BMAD)** : Créer la story correspondante dans `docs/stories/story-002-health-score.md` (frontmatter YAML avec `status: Done` et référence à l'Issue `#1`) afin qu'elle apparaisse automatiquement dans la section *« Livré par AGY × BMAD »*.

## Tâches techniques
- [x] Ajouter `HealthScoreLevel` et les champs `health_score` / `health_score_level` sur `DashboardViewModel` dans `src/pulseboard/models.py`.
- [x] Implémenter `compute_health_score(kpis)` et `compute_health_score_level(score)` dans `src/pulseboard/evaluator.py`, puis les intégrer dans `build_view_model`.
- [x] Mettre à jour `templates/index.html.j2` pour afficher le badge `Score de santé : XX/100` avec styles `health-good`, `health-moderate` et `health-poor`.
- [x] Ajouter les tests unitaires et de rendu dans `tests/test_evaluator.py` et `tests/test_renderer.py`.
- [x] Mettre à jour `docs/architecture.md` pour refléter l'ajout du score de santé dans `evaluator.py`.
- [x] Valider `pytest -v`, `ruff check .` et `python -m pulseboard build`.
