# BMAD_DEMO.md — Guide de démonstration Step-by-Step

Ce document est le **conducteur complet** pour présenter en direct la démo **PulseBoard** : une application Python pilotée par le framework **BMAD-METHOD** et développée de manière autonome par **Antigravity (`agy`)** exécuté toutes les heures sur **Gemini Cloud**, connecté à **GitHub**.

---

## 1. Vue d'ensemble & Timing (Durée : 15 à 20 min)

| Étape | Titre | Durée | Ce que le public retient |
| :--- | :--- | :---: | :--- |
| **Acte 1** | Le point de départ (App live + Repo BMAD) | 3 min | Un projet Python simple, structuré avec BMAD (PRD, Archi, Stories), publié sur GitHub Pages. |
| **Acte 2** | L'exécution autonome sur Gemini Cloud | 3 min | `agy` tourne dans le cloud toutes les heures (sans PC local) et interroge GitHub. |
| **Acte 3** | La demande en direct sur GitHub | 2 min | On crée une simple Issue GitHub avec le label `agy-ready` (zéro code local). |
| **Acte 4** | Le cycle BMAD exécuté par AGY | 4–5 min | L'agent analyse le PRD, écrit la Story BMAD, code en Python, lance `pytest` et ouvre une PR. |
| **Acte 5** | Revue, Merge & Preuve Live | 3 min | CI verte sur la PR → Merge → GitHub Pages se met à jour → le public voit la nouveauté en live ! |

> **Astuce clé pour gérer le cron horaire (`0 * * * *`) pendant une démo live :**
> Ne faites jamais attendre le public 45 minutes ! Combinez ces deux techniques :
> 1. **Preuve asynchrone** : 1 à 2 heures avant la démo, déposez une Issue `agy-ready` et laissez le **vrai cron horaire** créer la PR tout seul. En Acte 2, vous montrez l'horodatage réel du run cloud automatique.
> 2. **Exécution live** : pour l'Issue créée devant le public (Acte 3), soit vous calez l'Acte 3 à **H-3 minutes** avant l'heure pile (ex. 14h57 pour le run de 15h00), soit vous montrez la règle cron `0 * * * *` puis cliquez sur **Run now** dans la console Antigravity Cloud pour ne pas bloquer la salle.

---

## 2. Checklist de préparation (Avant la démo)

### J-1 (Validation complète)
- [ ] Le dépôt GitHub est à jour sur `main` et **GitHub Pages** affiche bien PulseBoard v0.1.
- [ ] L'Automation horaire `PulseBoard Hourly BMAD Worker` (`0 * * * *`) est **Active** sur Antigravity Cloud.
- [ ] Un run à vide (sans Issue `agy-ready`) apparaît dans l'historique des exécutions (prouve le comportement propre sans bruit).
- [ ] La protection de branche `main` (`enforce_admins: true` + CI `test-and-build`) et le **relecteur requis** sur l'environnement `github-pages` sont actifs et testés (HITL 4 portes).

### H-2 (Préparation de la preuve horaire)
- [ ] Créer une **Issue pré-démo** (ex. *Scénario B — Carte KPI Couverture de tests*) avec le label `agy-ready`.
- [ ] Laisser le cron horaire d'`agy` passer tout seul : vérifier qu'à l'heure pile suivante, l'agent a bien ouvert la PR, passé les tests et basculé le label en `agy-pr-opened`. **Ne pas encore la merger** (ou garder son historique ouvert pour la montrer).

### H-10 min (Mise en scène des 4 onglets navigateur)
Ouvrez **4 onglets dans cet ordre exact** (en mode zoom 110–125 % pour la lisibilité en projection) :
1. **Onglet 1 — Le site live (GitHub Pages)** : `https://tonyriyanto.github.io/pulseboard-agy-bmad-demo/`
2. **Onglet 2 — Le dépôt GitHub (Code & BMAD)** : `https://github.com/tonyriyanto/pulseboard-agy-bmad-demo`
3. **Onglet 3 — Les Issues & Pull Requests GitHub** : `https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/issues`
4. **Onglet 4 — Antigravity Cloud (Automations)** : page de l'Automation `PulseBoard Hourly BMAD Worker`

### Gestes de vérification de l'état de PulseBoard (AVANT / APRÈS traitement GitHub)

Avant de déclencher (ou laisser passer) le cycle `agy`, vérifiez ces **4 points de contrôle** pour matérialiser l'état initial devant vous ou le public :

1. **Tableau de bord en ligne (GitHub Pages)** — `https://tonyriyanto.github.io/pulseboard-agy-bmad-demo/` :
   - En-tête : badge **« Statut global : Dégradé »** *(sans badge « Score de santé : XX/100 » ni bouton Mode sombre avant évolution)*.
   - KPI : **4 cartes** (`Disponibilité plateforme`, `Déploiements / semaine`, `Temps moyen de résolution`, `Bugs critiques ouverts`).
   - Bas de page : section **« Livré par AGY × BMAD (1) »** contenant uniquement **`STORY-001`**.
2. **GitHub Issues & Pull Requests** :
   - Issues (`https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/issues`) : l'Issue cible est ouverte avec le label vert **`agy-ready`** et aucun commentaire d'AGY.
   - Pull Requests (`https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/pulls`) : aucune PR ouverte pour cette Issue.
3. **Artefacts BMAD sur `main`** :
   - Dossier `docs/stories/` (`https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/tree/main/docs/stories`) : seule la story socle `story-001-mvp.md` est présente (ou les stories déjà mergées).
4. **Optionnel — Vérification en local** :
   - Ouvrir `dist/index.html` dans le navigateur et/ou lancer la suite de tests (`9 passed` sur le socle initial) :
     ```powershell
     .venv\Scripts\pytest.exe -v
     ```

**Tableau de contrôle rapide AVANT vs APRÈS (exemple avec l'Issue #1 — Score de santé global) :**

| Point de contrôle | AVANT (état initial) | APRÈS (run AGY + merge de la PR) |
| :--- | :--- | :--- |
| **Issue #1** | Label `agy-ready`, 0 commentaire | Label `agy-pr-opened` + commentaire avec lien PR (puis fermée au merge) |
| **Pull Request** | 0 PR | 1 PR `feat(story-002): ...` avec check CI `test-and-build` vert ✅ |
| **Stories BMAD** | `STORY-001` uniquement | `STORY-002` ajoutée (`docs/stories/story-002-health-score.md`) |
| **Tests `pytest`** | 9 tests passants | Tests existants + nouveaux tests unitaires & rendu passants |
| **Site live (GitHub Pages)** | Pas de score global, 1 story listée | Badge **« Score de santé : 90/100 »** (vert) dans l'en-tête + **2 stories** en bas de page |

---

## 3. Déroulé détaillé Step-by-Step

### Acte 1 — Découverte du projet & du cadre BMAD (3 min)

**Objectif :** Montrer que le projet est volontairement simple, lisible et régi par une vraie méthodologie d'ingénierie (BMAD), pas par des prompts jetables.

1. **Afficher l'Onglet 1 (GitHub Pages — PulseBoard live)** :
   - Montrer le tableau de bord actuel : titre, statut global, 4 cartes KPI de base, et en bas la section *« Livré par AGY × BMAD »* listant uniquement `STORY-001`.
   - Faire remarquer l'absence volontaire du **Mode Sombre** (ou du widget que vous allez demander en Acte 3).
2. **Passer sur l'Onglet 2 (Dépôt GitHub)** :
   - Ouvrir brièvement `docs/prd.md` (vision produit) et `docs/architecture.md` (conventions Python, Jinja2, pytest).
   - Ouvrir `docs/stories/story-001-mvp.md` : montrer la structure BMAD (User Story, Critères d'Acceptation, Statut `Done`).
   - Ouvrir rapidement `src/pulseboard/` : rappeler qu'il s'agit de quelques dizaines de lignes de Python standard, faciles à auditer.

**Message clé à dire :**
> *« Avec BMAD-METHOD, la connaissance produit et technique vit dans le dépôt Git, pas dans l'historique éphémère d'un chat. Quand notre agent cloud se réveille dans un environnement vierge, il lit ce référentiel exactement comme un développeur de l'équipe. »*

---

### Acte 2 — L'exécution horaire sur Gemini Cloud (3 min)

**Objectif :** Prouver qu'`agy` s'exécute réellement dans le cloud Google selon une cadence horaire, en totale autonomie.

1. **Passer sur l'Onglet 4 (Antigravity Cloud — Automations)** :
   - Montrer la fiche de l'Automation `PulseBoard Hourly BMAD Worker` :
     - Dépôt GitHub connecté.
     - Planification : **Toutes les heures (`0 * * * *`)**.
     - Prompt autonome (qui impose le flux BMAD + `pytest` + Pull Request).
   - Montrer l'**historique des exécutions** :
     - Pointer un **run à vide** (*« Aucune Issue `agy-ready`, l'agent s'arrête proprement en quelques secondes »*).
     - Pointer le **run horaire précédent (H-1)** qui a traité automatiquement votre Issue pré-démo sans aucune action de votre part.
2. **Montrer rapidement la PR créée par le run H-1 (Onglet 3 → Pull Requests)** :
   - Montrer l'horodatage de création (pile sur l'heure) et le check CI vert.

**Message clé à dire :**
> *« Mon ordinateur peut être éteint : l'agent vit sur l'infrastructure cloud Gemini, se réveille dans un sandbox isolé à chaque heure, vérifie le backlog GitHub et livre son travail en Pull Request. »*

---

### Acte 3 — Modification en direct depuis GitHub (2 min)

**Objectif :** Démontrer qu'une simple action sur GitHub (même depuis un navigateur ou un téléphone) suffit à piloter le développement.

1. **Passer sur l'Onglet 3 (GitHub → Issues → New Issue)** :
   - Cliquer sur **New Issue** et sélectionner le template **BMAD Story** (si configuré).
   - Saisir le **Scénario A** (le plus visuel en live — voir section 4 pour les variantes) :
     - **Titre** : `Ajouter un mode sombre (Dark Mode) avec bouton de bascule`
     - **Description** :
       ```markdown
       ## Besoin utilisateur
       En tant qu'utilisateur de PulseBoard, je veux pouvoir basculer entre un thème clair et un thème sombre afin de consulter le tableau de bord confortablement sur écran projeté ou en environnement peu lumineux.

       ## Critères souhaités
       - Ajouter un bouton "Mode sombre / Mode clair" visible dans l'en-tête du dashboard.
       - Le thème choisi doit être mémorisé dans `localStorage` du navigateur.
       - Par défaut, le thème reste le thème clair existant.
       - Ajouter des tests `pytest` vérifiant que le HTML généré contient le bouton de bascule et les variables CSS du thème sombre.
       ```
   - Ajouter les labels : **`agy-ready`** et **`bmad-story`**.
   - Cliquer sur **Submit new issue**.

**Message clé à dire :**
> *« Je n'ai touché ni à mon IDE, ni à Python, ni à Git en local. J'ai simplement exprimé un besoin métier dans une Issue GitHub et posé le label `agy-ready`. »*

---

### Acte 4 — Observation du cycle AGY × BMAD sur Gemini Cloud (4–5 min)

**Objectif :** Montrer la rigueur du travail autonome (spécification → code → tests → PR) pendant l'exécution.

1. **Déclenchement :**
   - Si vous êtes à 1–2 min de l'heure pile : attendez le déclenchement naturel du cron horaire.
   - Sinon : allez sur l'**Onglet 4 (Antigravity Cloud)**, rappelez que le prochain passage automatique aura lieu à l'heure pile, puis cliquez sur **Run now** pour lancer le cycle immédiatement devant le public.
2. **Commenter en direct les 4 phases BMAD-METHOD v7.2.1 visibles dans les logs du run cloud :**
   - **Découverte GitHub** : `agy` détecte la nouvelle Issue `agy-ready` et charge `AGENTS.md`, `_bmad/config.toml` et `docs/sprint-status.yaml`.
   - **Phase 1/4 — `[BMAD · John (PM) & Sofia (PO)]`** : lecture de `.agents/skills/bmad-agent-pm` + `docs/prd.md`, création de `docs/stories/story-00X-dark-mode.md` (critères d'acceptation AC1..ACn) et inscription dans `docs/sprint-status.yaml`.
   - **Phase 2/4 — `[BMAD · Winston (Architect)]`** : lecture de `.agents/skills/bmad-agent-architect` + `docs/architecture.md`, rédaction de la section Conception Technique & risques.
   - **Phase 3/4 — `[BMAD · Amelia (Dev)]`** : création de la branche `feat/issue-X-dark-mode`, modification du template `templates/index.html.j2` / code Python, écriture des tests `pytest` reliés 1-à-1 aux AC.
   - **Phase 4/4 — `[BMAD · Adversarial Code Review & QA Gate]`** : revue critique du diff, exécution de `pytest`, `ruff check .` et `python -m pulseboard build` dans le sandbox cloud, verdict **`QA GATE: PASS`**, passage du statut à `Done` dans la story et `docs/sprint-status.yaml`.
   - **Livraison GitHub** : push de la branche, ouverture de la Pull Request avec le tableau des **4 Quality Gates BMAD**, commentaire sur l'Issue et bascule du label `agy-ready` → `agy-pr-opened`.

> **Astuce d'animation pendant les ~60–90 s d'exécution de l'agent :**
> Ne restez pas silencieux devant un spinner ! Profitez de ce moment pour revenir sur l'**Onglet 3** et montrer le dossier `.agents/skills/` (les 26 skills officiels BMAD v7.2.1 installés pour Antigravity), `docs/sprint-status.yaml`, ainsi que l'historique de la **PR #2** (`https://github.com/tonyriyanto/pulseboard-agy-bmad-demo/pull/2`).

---

### Acte 5 — Revue de la PR, Merge & Résultat Live sur GitHub Pages (3 min)

**Objectif :** Boucler la boucle avec une preuve visuelle indiscutable.

1. **Passer sur l'Onglet 3 (GitHub → Issues)** :
   - Rafraîchir l'Issue fraîchement créée : montrer que le label est passé de `agy-ready` (vert) à **`agy-pr-opened` (bleu)** et que l'agent a posté un commentaire avec le lien de la PR.
2. **Cliquer sur le lien de la Pull Request :**
   - Montrer la **description structurée** (référence `Closes #X`, lien vers la story BMAD, critères d'acceptation cochés).
   - Ouvrir l'onglet **Files changed** : montrer en 30 secondes les 3 blocs propres :
     1. `docs/stories/story-00X-dark-mode.md` (l'artefact BMAD)
     2. `templates/index.html.j2` / `src/pulseboard/...` (l'implémentation)
     3. `tests/test_renderer.py` (les nouveaux tests `pytest`)
   - Vérifier que le check **GitHub Actions CI (`test-and-build`)** est **vert ✅**.
3. **Cliquer sur `Merge pull request` → `Confirm merge` (HITL #3), puis approuver le déploiement (HITL #4)** :
   - Aller dans l'onglet **Actions** → ouvrir le run `Deploy PulseBoard to GitHub Pages` en attente → cliquer sur **Review deployments → `github-pages` → Approve and deploy** (~20 à 40 secondes).
4. **Revenir sur l'Onglet 1 (GitHub Pages — PulseBoard live)** :
   - Faire un rechargement forcé (`Ctrl+F5` / `Cmd+Shift+R`).
   - **Effet « Waouh » :**
     1. Le bouton **Mode sombre** apparaît en haut à droite → cliquer dessus pour basculer le dashboard en thème sombre en direct !
     2. Faire défiler en bas de page : la nouvelle **Story BMAD** apparaît automatiquement dans la section *« Livré par AGY × BMAD »*.

**Phrase de conclusion :**
> *« En quelques minutes, sans écrire une ligne de code localement, une simple demande sur GitHub a été prise en charge par Antigravity sur Gemini Cloud, formalisée selon BMAD, codée en Python, testée automatiquement, livrée en Pull Request gouvernée par notre CI, et déployée en production. »*

---

## 4. Catalogue de 3 Scénarios d'Issues prêts à l'emploi

Choisissez le scénario le mieux adapté à votre public (ou enchaînez-en deux : un en pré-démo horaire, un en live).

### Scénario A — Mode Sombre *(Recommandé pour le live — impact visuel maximal)*
- **Titre** : `Ajouter un mode sombre (Dark Mode) avec bouton de bascule`
- **Impact** : modification de `templates/index.html.j2`, `tests/test_renderer.py`, nouvelle story BMAD.
- **Preuve live** : clic sur le bouton dans le navigateur, passage instantané en Dark Mode.

### Scénario B — Nouvelle carte KPI avec règle métier Python *(Idéal pour la pré-démo horaire ou public technique)*
- **Titre** : `Ajouter une règle de calcul automatique du score de santé global (0 à 100)`
- **Description** :
  ```markdown
  ## Besoin utilisateur
  Afficher un score global de santé sur 100 calculé automatiquement à partir du statut des KPI dans `data/metrics.yaml` (`ok` = 100 pts, `warning` = 60 pts, `critical` = 20 pts, moyenne arrondie).

  ## Critères souhaités
  - Calcul dans `src/pulseboard/evaluator.py` avec gestion du cas liste vide (score = 0).
  - Affichage d'un badge de score visible dans l'en-tête du dashboard (Vert >= 80, Orange 50-79, Rouge < 50).
  - Tests unitaires `pytest` couvrant tous les seuils et le cas limite (liste vide).
  ```
- **Preuve live** : montre la logique pure Python + couverture de tests sur les cas limites + nouveau badge chiffré sur le site.

### Scénario C — Bandeau d'annonce participatif *(Idéal pour faire participer la salle)*
- **Titre** : `Ajouter un bandeau d'annonce configurable dans data/metrics.yaml`
- **Description** :
  ```markdown
  ## Besoin utilisateur
  Permettre d'afficher un bandeau d'information en haut du tableau de bord lorsqu'un champ optionnel `announcement` est défini dans `data/metrics.yaml`.

  ## Critères souhaités
  - Ajouter le support du champ optionnel `announcement` (texte) dans `loader.py` et `index.html.j2`.
  - Si `announcement` est absent ou vide, aucun bandeau n'est rendu.
  - Mettre comme texte initial dans `data/metrics.yaml` : "<Texte choisi en direct par le public !>".
  - Ajouter les tests `pytest` (avec et sans bandeau).
  ```
- **Preuve live** : le public voit sa propre phrase s'afficher en haut du site déployé !

---

## 5. Plan B — Gestion des imprévus en direct

| Imprévu possible | Parade immédiate |
| :--- | :--- |
| **Le run live met plus de 2–3 minutes** | Ne bloquez pas la présentation : basculez sur la **PR pré-démo (H-1)**, mergez-la devant le public et montrez la mise à jour GitHub Pages. Revenez ensuite constater la fin du run live. |
| **GitHub Pages affiche encore l'ancienne version après merge** | Attendez la coche verte dans l'onglet *GitHub Actions*, puis faites un hard-refresh (`Ctrl+F5`) ou ouvrez l'URL avec `?v=2` à la fin pour contourner le cache navigateur/CDN. |
| **L'agent marque l'Issue `agy-blocked`** | Transformez-le en **atout de démo** ! Montrez que l'agent applique BMAD intelligemment au lieu d'halluciner : répondez à sa question en commentaire, remettez `agy-ready` et relancez. |
| **Problème réseau / Wi-Fi de la salle** | Gardez 3 captures d'écran de secours (Console Automations, PR avec CI verte, Avant/Après du site) dans un dossier local. |

---

## 6. Questions fréquentes du public (FAQ express)

- **« Quelle est la différence entre BMAD et un simple prompt donné à une IA ? »**
  > Un prompt unique perd le contexte d'une exécution à l'autre et génère souvent du code incohérent. BMAD impose une mémoire structurée dans Git (PRD, Architecture, Stories avec critères d'acceptation) et sépare les responsabilités (analyse, conception, implémentation, QA), ce qui rend l'exécution autonome fiable sur la durée.
- **« Est-ce que l'agent peut casser la production ? »**
  > Non : notre architecture applique un **HITL (Human-in-the-Loop) en 4 portes** : déclenchement explicite par label `agy-ready` (#1), escalade `agy-blocked` si ambigu (#2), protection de `main` (`enforce_admins: true` + CI obligatoire + interdiction d'auto-merge, #3) et **approbation humaine du déploiement** sur l'environnement `github-pages` (#4). En démo solo, l'agent partage l'identité OAuth du mainteneur ; en entreprise, un second compte relecteur verrouille strictement la séparation des rôles.
- **« Que se passe-t-il si aucune Issue n'est prête pendant plusieurs heures ? »**
  > L'agent vérifie les Issues `agy-ready`, constate que le backlog est vide et s'arrête immédiatement sans créer ni branche ni commit.
- **« Peut-on transposer ce modèle en entreprise ? »**
  > Oui : le même mécanisme fonctionne avec des microservices, des dépôts privés, des tickets Jira/Linear connectés via MCP, ou des déploiements Cloud Run / GKE soumis à validation humaine.
