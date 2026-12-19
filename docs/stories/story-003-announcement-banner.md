---
id: "STORY-003"
title: "Bandeau d'annonce configurable dans data/metrics.yaml"
status: "Done"
issue: "#3"
delivered_by: "AGY Cloud × BMAD v7.2.1"
---

# STORY-003 — Bandeau d'annonce configurable dans `data/metrics.yaml`

- **Issue GitHub** : `#3`
- **Branche** : `feat/issue-3-announcement-banner`
- **Statut** : `Done`

## 1. Spécification Produit (BMAD · PM/PO)

> **Personas** : John (`bmad-agent-pm`) & Sofia (`bmad-agent-po`)

### User Story
En tant qu'équipe produit utilisant PulseBoard, je veux pouvoir afficher un **bandeau d'annonce configurable** en haut du tableau de bord lorsqu'un champ optionnel `announcement` est renseigné dans `data/metrics.yaml`, afin de communiquer une information importante (maintenance, release, démo en cours) sans modifier le code Python.

### Critères d'Acceptation (testables)
- [x] **AC1 (Modèle & Chargement YAML)** : WHEN `data/metrics.yaml` contient (ou omet) le champ optionnel `announcement`, `BoardData` et `DashboardViewModel` exposent `announcement: str = ""`, chargé et nettoyé (`strip()`) dans `src/pulseboard/loader.py` (si absent, `null`, ou uniquement composé d'espaces, vaut `""`).
- [x] **AC2 (Rendu conditionnel HTML)** : WHEN `board.announcement` est non vide, `templates/index.html.j2` affiche un bandeau d'annonce stylisé en haut du tableau de bord portant l'attribut `data-testid="announcement-banner"`. IF `board.announcement` est vide (`""`), THEN aucun élément `data-testid="announcement-banner"` n'est rendu dans le HTML.
- [x] **AC3 (Sécurité / Échappement)** : WHEN le texte de `announcement` contient des caractères ou balises HTML/JS (ex. `<script>alert(1)</script>`), le moteur Jinja2 échappe automatiquement le contenu afin d'empêcher toute injection HTML brute.
- [x] **AC4 (Données démo)** : `data/metrics.yaml` renseigne le champ `announcement: "Démo live AGY Cloud × BMAD-METHOD v7.2.1 — Tableau de bord mis à jour automatiquement via GitHub"` afin que le bandeau soit visible immédiatement après build et déploiement.
- [x] **AC5 (Tests `pytest`)** : Des tests unitaires dans `tests/test_loader.py` (présent, absent, `null`, espaces seuls) et des tests de rendu dans `tests/test_renderer.py` (bandeau rendu si présent, absent du DOM si vide, échappement HTML vérifié) couvrent 100 % des comportements attendus.
- [x] **AC6 (Traçabilité BMAD v7.2.1)** : L'artefact `docs/stories/story-003-announcement-banner.md` contient les 4 sections signées par persona (`PM/PO`, `Architect`, `Dev`, `QA / Code Review` avec `QA GATE: PASS`), `docs/sprint-status.yaml` reflète `STORY-003: done` et `docs/architecture.md` documente l'évolution du contrat.

### Hors-périmètre
- Support de niveaux de sévérité multiples (`info`, `warning`, `alert`) ou de dates d'expiration automatiques pour l'annonce.
- Rendu Markdown ou HTML enrichi dans le texte de l'annonce (texte brut échappé uniquement pour garantir AC3).
- Bouton de fermeture côté client (`localStorage` / JavaScript).

## 2. Conception Technique (BMAD · Architect)

> **Persona** : Winston (`bmad-agent-architect`)

### Conformité `docs/architecture.md`
- **Modularité Python** : séparation stricte respectée — stockage du champ dans `models.py`, lecture/normalisation dans `loader.py`, propagation dans `evaluator.py`, rendu échappé dans `templates/index.html.j2` via `renderer.py`.
- **Typage strict** : champ typé `announcement: str = ""` sur les dataclasses immuables (`frozen=True`) `BoardData` et `DashboardViewModel`.
- **Zéro CDN externe** : styles CSS du bandeau intégrés directement dans `templates/index.html.j2` à partir des variables CSS existantes.
- **Déterminisme & rétrocompatibilité** : valeur par défaut `""` en fin de dataclass pour préserver la compatibilité avec les appels existants dans les tests et scripts.

### Fichiers impactés
1. `src/pulseboard/models.py` : ajout de `announcement: str = ""` à `BoardData` et `DashboardViewModel`.
2. `src/pulseboard/loader.py` : extraction, validation de type et nettoyage (`strip()`) du champ optionnel `announcement` dans `load_board_data`.
3. `src/pulseboard/evaluator.py` : propagation normalisée (`board.announcement.strip()`) dans `build_view_model`.
4. `templates/index.html.j2` : ajout du style `.announcement-banner` et rendu conditionnel `{% if board.announcement %}` en haut du `<div class="container">` avec `data-testid="announcement-banner"`.
5. `data/metrics.yaml` : ajout de l'annonce de démo demandée (AC4).
6. `tests/test_loader.py` & `tests/test_renderer.py` (+ test propagation dans `tests/test_evaluator.py`) : couverture complète des AC.
7. `docs/architecture.md` : documentation du champ optionnel `announcement` dans le contrat `data/metrics.yaml` et les modules.

### Cas limites & risques identifiés
- **Piège YAML `null` (`announcement: null` ou `announcement:`)** : `dict.get("announcement", "")` retourne `None` lorsque la clé existe avec valeur `null` ; un simple `str(raw.get(...))` produirait `"None"`. **Mitigation** : tester explicitement `if raw_announcement is None: announcement = ""`.
- **Chaîne d'espaces uniquement (`"   "`)** : doit être considérée vide (`""`) tant au chargement (`loader.py`) qu'à la construction du view model (`evaluator.py`) et au rendu (`{% if board.announcement | trim %}` en défense en profondeur).
- **Type YAML invalide (liste, mapping ou booléen)** : lever une `ValueError` explicite dans `load_board_data` plutôt que sérialiser silencieusement un objet Python.
- **Sécurité XSS / injection HTML** : Jinja2 est configuré avec `autoescape=select_autoescape(enabled_extensions=("html", "j2"))` dans `renderer.py` ; ne jamais utiliser le filtre `| safe` sur `board.announcement`.

## 3. Journal d'Implémentation (BMAD · Dev)

> **Persona** : Amelia (`bmad-agent-dev` / `bmad-build-auto`)

### Résumé des modifications
- Ajout du champ `announcement: str = ""` sur `BoardData` (`src/pulseboard/models.py`) et `DashboardViewModel` (`src/pulseboard/models.py`).
- Lecture, validation de type et nettoyage (`strip()`) dans `load_board_data` (`src/pulseboard/loader.py`), avec gestion explicite de `None` (`null` YAML) et rejet des types non scalaires (`dict`, `list`, `bool`).
- Propagation normalisée (`board.announcement.strip()`) dans `build_view_model` (`src/pulseboard/evaluator.py`).
- Intégration du bandeau CSS + HTML conditionnel `data-testid="announcement-banner"` dans `templates/index.html.j2`.
- Configuration de l'annonce de démo dans `data/metrics.yaml`.

### Matrice de traçabilité (`AC → Fichiers modifiés → Tests pytest`)

| AC | Description courte | Fichiers modifiés | Tests `pytest` associés |
| :--- | :--- | :--- | :--- |
| **AC1** | Modèle `announcement: str = ""` & chargement YAML nettoyé | `src/pulseboard/models.py`, `src/pulseboard/loader.py`, `src/pulseboard/evaluator.py` | `test_load_board_data_announcement_present_and_stripped`, `test_load_board_data_announcement_absent_null_or_whitespace` (5 cas), `test_load_board_data_rejects_invalid_announcement_type` (3 cas), `test_build_view_model_strips_announcement` |
| **AC2** | Rendu conditionnel HTML (`data-testid="announcement-banner"`) | `templates/index.html.j2` | `test_render_dashboard_html_announcement_banner_present`, `test_render_dashboard_html_announcement_banner_absent_when_empty` |
| **AC3** | Échappement XSS / HTML automatique via Jinja2 | `templates/index.html.j2` (`autoescape` dans `renderer.py`) | `test_render_dashboard_html_announcement_escapes_html` |
| **AC4** | Annonce de démo dans `data/metrics.yaml` | `data/metrics.yaml` | `test_cli_build_creates_index_html` |
| **AC5** | Couverture unitaire & rendu 100 % des AC | `tests/test_loader.py`, `tests/test_evaluator.py`, `tests/test_renderer.py` | 13 nouveaux cas de test (25 tests au total) |
| **AC6** | Traçabilité BMAD (`story-003`, `sprint-status`, `architecture`) | `docs/stories/story-003-announcement-banner.md`, `docs/sprint-status.yaml`, `docs/architecture.md` | Vérifié lors de la Phase 4 (QA Gate) |

## 4. Revue Adversariale & QA Gate (BMAD · Code Review)

> **Persona** : Code Review / QA (`bmad-code-review`)

### Constats de revue adversariale (Edge-Case Hunter & Verification Gap)
1. **Débordement CSS sur messages longs / mobiles (`templates/index.html.j2`)** : `.announcement-text` dans un conteneur flex manquait de `min-width: 0; overflow-wrap: anywhere;`, exposant les annonces longues ou sans espaces à un débordement horizontal sur mobile. **Corrigé**.
2. **Couverture des types invalides (`tests/test_loader.py`)** : la branche `isinstance(raw_announcement, (dict, list, bool))` dans `loader.py` ne testait initialement que `list`. **Corrigé** par paramétrisation sur `list`, `dict` et `bool`.
3. **Vérification directe du garde-fou `| trim` dans le template (`tests/test_renderer.py`)** : si `DashboardViewModel` est instancié directement sans `build_view_model`, le template doit tout de même masquer une annonce blanche. **Corrigé** par ajout d'un contrôle direct sur `DashboardViewModel(..., announcement=raw_value)`.
4. **Vérification de `STORY-003` dans `dist/index.html` (`tests/test_renderer.py`)** : ajout de l'assertion `STORY-003` dans `test_cli_build_creates_index_html` afin de valider l'apparition de la story dans la section *« Livré par AGY × BMAD »*.

### Contrôles qualité exécutés
- `pytest -v` : **25 passed** (100 % des AC couverts, zéro échec ni skip).
- `ruff check .` : **All checks passed!**
- `python -m pulseboard build` : **PulseBoard generated: dist/index.html (4 KPIs, 3 BMAD stories)** — présence confirmée de `data-testid="announcement-banner"`, du message d'annonce démo et de `STORY-003`.

**QA GATE: PASS**



