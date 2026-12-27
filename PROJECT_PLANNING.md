# Planification et Gestion de Projet — FractureAI (Trello & GitHub)

Ce document décrit l'organisation Agile/Kanban du projet **FractureAI** dans **Trello**, sa répartition entre les deux développeuses (**Hanae** et **Salma**), le planning par phases et la correspondance directe avec **GitHub**.

- **Tableau Trello** : [FractureAI – Project Management](https://trello.com/b/RyjckyEs/fractureai-project-management)
- **Dépôt GitHub** : [hanaems/detection_radiographie_fractures](https://github.com/hanaems/detection_radiographie_fractures)
- **Espace de travail Trello** : `RoomBook – Équipe 2` (membres : **Salma elmakoul** `@salmaelmakoul` & **Hanae MS** `@hanaems`, toutes deux administratrices du workspace).

---

## 1. Pourquoi utilisons-nous Trello ?

Trello nous permet de :
- **Visualiser en temps réel** l'avancement de chaque fonctionnalité et tâche DevOps.
- **Éviter les doublons** et clarifier qui fait quoi entre les deux développeuses.
- **Prioriser le travail** (Haute, Moyenne, Basse) et identifier les blocages rapidement.
- **Relier la gestion de projet au code** (chaque carte mentionne sa branche Git, sa Pull Request ou ses commits).

---

## 2. Structure du tableau Kanban

Le tableau **FractureAI – Project Management** suit un flux **Kanban** en 5 colonnes :

| Liste | Rôle |
|---|---|
| **Backlog** | Toutes les tâches futures identifiées mais pas encore planifiées à court terme (Docker, CI/CD, Monitoring). |
| **To Do** | Tâches prêtes à être démarrées dans l'itération en cours. |
| **In Progress** | Tâches actuellement en cours de réalisation. |
| **In Review** | Tâches terminées en attente de relecture / Pull Request / validation par la binôme. |
| **Done** | Tâches réellement terminées, testées et vérifiées dans le dépôt. |

### Labels définis
| Label | Couleur | Usage |
|---|---|---|
| `Frontend` | Bleu | Interfaces Angular 17, composants, styles, i18n |
| `Backend` | Vert | API FastAPI, PostgreSQL, sécurité JWT/bcrypt, PDF |
| `IA` | Violet | EfficientNet B0, Grad-CAM, YOLOv8, RAG ChromaDB, Gemini |
| `Tests` | Orange | Scripts de test et vérifications bout en bout |
| `Documentation` | Jaune | Rapport PFA, `GIT_WORKFLOW.md`, `PROJECT_PLANNING.md` |
| `DevOps` | Bleu ciel | Git/GitHub, Docker, CI/CD, monitoring |

---

## 3. Organisation des cartes et répartition équitable

Les 18 cartes créées reflètent l'état réel du projet FractureAI (sans tâches inventées ni fausses validations) :

| # | Carte Trello | Phase | Statut | Priorité | Responsable | Branche / Lien GitHub |
|---|---|---|---|---|---|---|
| 1 | Organisation Git/GitHub & Workflow à deux | Phase 1 | **Done** | Haute | Hanae & Salma | `develop` (`fb99b07`) |
| 2 | PR finale `develop` → `main` & documentation planning | Phase 1 | **In Review** | Haute | Hanae & Salma | `develop` → `main` (`72e2acd`) |
| 3 | Authentification et gestion des utilisateurs | Phase 2 | **Done** | Haute | Hanae | `feature/authentication` (`6f66e75`, `714fdb6`) |
| 4 | Gestion des médecins (Espace Admin) | Phase 2 | **Done** | Moyenne | Hanae | `feature/authentication` (`714fdb6`, `88ef73b`) |
| 5 | Gestion des patients | Phase 2 | **Done** | Haute | Salma | `feature/patient-management` ([PR #1](https://github.com/hanaems/detection_radiographie_fractures/pull/1)) |
| 6 | Upload des radiographies et validation X-Ray | Phase 2 | **Done** | Haute | Hanae | `feature/radiography-analysis` (`5dca89d`, `a69212e`) |
| 7 | Affichage des résultats et validation médicale | Phase 2 | **Done** | Haute | Salma | `feature/radiography-analysis` (`88ef73b`) |
| 8 | Historique des analyses et rapports PDF | Phase 2 | **Done** | Moyenne | Salma | `feature/patients-analyses-historique` (`bf61584`, `c01ffb4`) |
| 9 | Tableau de bord et statistiques | Phase 2 | **Done** | Moyenne | Hanae | `feature/dashboard` (`e765240`, `88ef73b`) |
| 10 | Gestion du profil, paramètres et multilinguisme | Phase 2 | **Done** | Basse | Hanae | `feature/authentication` (`c01ffb4`) |
| 11 | Détection des fractures par IA (EfficientNet, YOLOv8, Grad-CAM) | Phase 3 | **Done** | Haute | Hanae | `feature/radiography-analysis` (`9991e24`, `5dca89d`) |
| 12 | Assistant conversationnel IA (Gemini Vision/LLM) | Phase 3 | **Done** | Haute | Salma | `feature/ai-assistant` (`64ad99d`, `2a674b8`) |
| 13 | Intégration RAG médicale (ChromaDB) | Phase 3 | **Done** | Haute | Salma | `feature/ai-assistant` (`a69212e`, `2a674b8`) |
| 14 | Finalisation du rapport PFA (captures & relecture) | Phase 4 | **In Progress** | Haute | Hanae | `develop` |
| 15 | Tests et vérification complète de bout en bout | Phase 4 | **To Do** | Haute | Salma | `feature/radiography-analysis` / `feature/ai-assistant` |
| 16 | Conteneurisation Docker (Frontend, Backend, BDD) | Phase 5 | **Backlog** | Moyenne | Hanae & Salma | `feature/docker` (à créer) |
| 17 | Pipeline CI/CD GitHub Actions | Phase 5 | **Backlog** | Moyenne | Hanae | `feature/ci-cd` (à créer) |
| 18 | Monitoring, logs et préparation Cloud | Phase 5 | **Backlog** | Basse | Salma | `feature/monitoring` (à créer) |

---

## 4. Planning par phases

1. **Phase 1 — Organisation et préparation** : Mise en place de GitFlow, clés SSH multi-comptes, protection de `main`, documentation (`GIT_WORKFLOW.md`, `CONTRIBUTING.md`, `PROJECT_PLANNING.md`).
2. **Phase 2 — Développement des fonctionnalités** : Authentification JWT, espace Admin, CRUD patients, upload radiographies (`is_xray_image`), affichage des résultats (zoom plein écran, 2 boutons de validation), historique et PDF ReportLab, tableaux de bord, profil/paramètres/i18n.
3. **Phase 3 — Intelligence artificielle et RAG** : Double pipeline EfficientNet B0 + Grad-CAM et YOLOv8, logique d'accord inter-modèles, assistant Gemini Vision/LLM et base vectorielle ChromaDB.
4. **Phase 4 — Tests et validation** : Exécution des scripts de test (`test_efficientnet.py`, `test_yolo_detection.py`, `test_rag.py`), validation bout en bout et finalisation du rapport PFA.
5. **Phase 5 — Préparation du déploiement (Backlog futur)** : Docker / Docker Compose, CI/CD GitHub Actions, monitoring et déploiement Cloud.

---

## 5. Relation entre Trello et GitHub

Le cycle de vie d'une carte suit exactement le cycle de vie d'une branche Git :
1. **Backlog → To Do** : la tâche est choisie et attribuée à une développeuse.
2. **To Do → In Progress** : création/bascule sur la branche `feature/<tache>`.
3. **In Progress → In Review** : `git push` et ouverture de la **Pull Request** vers `develop`.
4. **In Review → Done** : relecture par la binôme, merge de la PR dans `develop`.

---

## 6. Notions clés (pour la soutenance)

- **Backlog** : réservoir priorisé de toutes les tâches du projet à réaliser.
- **Kanban** : méthode visuelle de gestion de flux où les tâches avancent de colonne en colonne (limiter le travail en cours pour livrer plus vite).
- **Liste (colonne)** : étape du cycle de vie d'une tâche (`Backlog`, `To Do`, `In Progress`, `In Review`, `Done`).
- **Carte** : unité de travail concrète contenant titre, description, responsable, label, priorité et lien GitHub.
- **Priorité** : ordre d'importance (`Haute`, `Moyenne`, `Basse`) guidant ce qui doit être traité en premier.
