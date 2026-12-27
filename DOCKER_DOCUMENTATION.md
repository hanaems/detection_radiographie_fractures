# Documentation Docker — Conteneurisation de FractureAI

Ce document décrit l'architecture conteneurisée du projet **FractureAI**, le rôle de chaque fichier Docker, la configuration `docker-compose.yml` et les procédures de construction, d'exécution, de diagnostic et de test.

---

## 1. Rôle de Docker dans FractureAI

FractureAI repose sur plusieurs technologies hétérogènes :
- **Frontend** : Angular (`@angular/core ^21.2.0`), TypeScript, servi par **Nginx** en production.
- **Backend & Service IA** : Python 3.11 + **FastAPI** / Uvicorn intégrant **PyTorch** (EfficientNet B0 + Grad-CAM), **Ultralytics YOLOv8**, **ChromaDB** + **SentenceTransformer** (RAG) et **Google Gemini** (`google-genai`).
- **Base de données** : **PostgreSQL 16**.

Docker permet :
1. **Reproductibilité** : garantir exactement les mêmes versions de Python, Node.js, OpenCV, PyTorch et PostgreSQL sur toute machine (Hanae, Salma, serveur de soutenance).
2. **Isolation** : séparer la base de données, l'API/IA et le serveur web dans des conteneurs dédiés communiquant sur un réseau privé (`fractureai-net`).
3. **Lancement en une commande** : démarrer toute la plateforme avec `docker compose up --build`.
4. **Persistance** : conserver les données PostgreSQL, les radiographies uploadées, les corrections et l'index vectoriel ChromaDB même après `docker compose down`.

---

## 2. Architecture des conteneurs

```text
+-------------------------------------------------------------------+
|                   Navigateur du Médecin / Admin                   |
|          http://localhost:4200  --->  API http://localhost:8000   |
+---------------------+-------------------------------+-------------+
                      |                               |
                      v                               v
+-----------------------------------+   +-----------------------------------+
|  Conteneur: fractureai-frontend   |   |  Conteneur: fractureai-backend    |
|  Image: Nginx 1.27 Alpine         |   |  Image: Python 3.11-slim          |
|  Port: 4200 -> 80                 |   |  Port: 8000 -> 8000               |
|  Build multi-stage Angular        |   |  FastAPI + EfficientNet + YOLOv8  |
|  depends_on: backend (healthy)    |   |  + Grad-CAM + ChromaDB + Gemini   |
+-----------------------------------+   +-----------------+-----------------+
                                                          |
                                          Réseau Docker: fractureai-net
                                                          |
                                                          v
                                        +-----------------------------------+
                                        |  Conteneur: fractureai-db         |
                                        |  Image: postgres:16-alpine        |
                                        |  Port: 5432 -> 5432               |
                                        |  Volume: postgres_data            |
                                        +-----------------------------------+
```

> **Note d'architecture** : dans le code réel de FractureAI (`app.py`), les modèles de vision (`EfficientNet B0`, `Grad-CAM`, `YOLOv8`) et le moteur `RAG` sont chargés directement au démarrage de FastAPI afin d'éviter la latence de sérialisation d'images entre processus. Pour ne pas casser le fonctionnement existant ni modifier le code métier, ils sont conteneurisés ensemble dans `Dockerfile.backend` (avec montage des poids `./models` en lecture seule).

---

## 3. Rôle des fichiers Docker créés

| Fichier | Rôle |
|---|---|
| `fracture-frontend/Dockerfile` | **Build multi-stage** : compile l'application Angular (`node:22-alpine`) puis copie uniquement les fichiers statiques dans `nginx:1.27-alpine` (image finale très légère). |
| `fracture-frontend/nginx.conf` | Configure Nginx pour servir la SPA Angular (`try_files $uri $uri/ /index.html;`) afin que le rafraîchissement de routes (`/dashboard`, `/analyses`, etc.) fonctionne. |
| `fracture-frontend/.dockerignore` | Exclut `node_modules/`, `dist/`, `.angular/` et `.git/` du contexte de build frontend. |
| `Dockerfile.backend` | Construit l'environnement Python 3.11-slim avec les librairies système requises (`libgl1`, `libglib2.0-0`, `libgomp1`, `libpq-dev`, `curl`), installe `requirements.txt`, initialise les tables (`create_tables.py`) et lance `uvicorn`. |
| `.dockerignore` | Exclut `.env`, `.git/`, `fracture-frontend/`, `__pycache__/`, `models/`, `chroma_db/`, `uploads/` et `*.docx` du contexte de build backend. |
| `docker-compose.yml` | Orchestre les 3 services (`db`, `backend`, `frontend`), le réseau bridge `fractureai-net`, les volumes persistants et les `healthcheck`. |
| `.env.example` | Modèle des variables d'environnement (`DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `SECRET_KEY`, `GEMINI_API_KEY`) sans aucun secret en dur. |

---

## 4. Explication de `docker-compose.yml`

- **Service `db` (`postgres:16-alpine`)** :
  - Variables injectées depuis `.env` (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`).
  - Volume nommé `postgres_data` pour persister la base entre les redémarrages.
  - `healthcheck` via `pg_isready` toutes les 10 s.
- **Service `backend` (`Dockerfile.backend`)** :
  - Lit les secrets depuis `.env` (`env_file: .env`) et surcharge `DB_HOST=db` pour joindre le conteneur PostgreSQL sur le réseau Docker.
  - Monte `./models:/app/models:ro` (poids `.pth` et `.pt` sans alourdir l'image), `./chroma_db:/app/chroma_db` (index RAG), `./correction_dataset:/app/correction_dataset` et `uploads_data:/app/uploads`.
  - Attend que `db` soit `healthy` (`depends_on: condition: service_healthy`).
  - `healthcheck` sur `http://localhost:8000/openapi.json`.
- **Service `frontend` (`fracture-frontend/Dockerfile`)** :
  - Expose `4200:80` pour correspondre exactement à la règle CORS `http://localhost:4200` configurée dans `app.py`.
  - Attend que `backend` soit `healthy`.

---

## 5. Procédures et commandes Docker

### Prérequis
1. **Docker Desktop** démarré.
2. Fichier `.env` présent à la racine (copié depuis `.env.example` avec vos vraies valeurs `DB_PASSWORD`, `SECRET_KEY`, `GEMINI_API_KEY`).

### Construire et démarrer toute la plateforme
```powershell
docker compose up --build
```
*(Ou en arrière-plan : `docker compose up --build -d`)*

### Vérifier l'état des conteneurs et des healthchecks
```powershell
docker compose ps
```

### Consulter les logs
```powershell
# Tous les services
docker compose logs -f

# Un service spécifique
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f db
```

### Arrêter les conteneurs (en conservant les données)
```powershell
docker compose down
```

> ⚠️ **Ne pas utiliser** `docker compose down -v` sauf pour réinitialiser complètement la base PostgreSQL (l'option `-v` supprime les volumes persistants).

---

## 6. Problèmes rencontrés lors de la conteneurisation et corrections

| Problème observé | Origine | Correction appliquée |
|---|---|---|
| Échec du build Angular (`ng build`) sur les budgets CSS | Les fichiers `analyses.scss` (26,71 kB), `dashboard.scss` (11,01 kB), `settings.scss` (9,14 kB) et `historique.scss` (8,45 kB) dépassaient le seuil par défaut de 8 kB dans `angular.json`. | Augmentation du budget `anyComponentStyle` (`maximumWarning: 30kB`, `maximumError: 50kB`) dans `fracture-frontend/angular.json`. |
| `ModuleNotFoundError: No module named 'psycopg'` au démarrage du backend | SQLAlchemy 2.1 utilisait le dialecte `psycopg` (v3) alors que `requirements.txt` ne contenait que `psycopg2-binary`. | Ajout de `psycopg[binary]>=3.1.0` dans `Dockerfile.backend`. |
| `ImportError: cannot import name 'genai' from 'google'` | `gemini_service.py` utilise le nouveau SDK `google-genai` alors que `requirements.txt` mentionnait l'ancien paquet `google-generativeai`. | Ajout de `google-genai>=1.0.0` dans `Dockerfile.backend`. |
| `NameError: name 'List' is not defined` dans `app.py` | La classe `MessageCreate` utilisait `Optional[List[str]]` sans importer `List` depuis `typing`. | Ajout de `List` dans `from typing import Optional, List` dans `app.py`. |
| Statut `unhealthy` sur `fractureai-frontend` malgré HTTP 200 | `wget` sur Alpine résolvait `localhost` en IPv6 (`::1`) alors que Nginx écoute sur IPv4 (`listen 80`). | Remplacement de `http://localhost:80/` par `http://127.0.0.1:80/` dans le `healthcheck` de `docker-compose.yml`. |

---

## 7. Vérification et résultats des tests

### État des services (`docker compose ps`)
- `fractureai-db` (`postgres:16-alpine`) : **Up (healthy)** sur le port `5432`.
- `fractureai-backend` (`detection-fractures-backend`) : **Up (healthy)** sur le port `8000` (tables créées, EfficientNet B0, YOLOv8 et 214 documents ChromaDB chargés).
- `fractureai-frontend` (`detection-fractures-frontend`) : **Up (healthy)** sur le port `4200`.

### Résultats des tests fonctionnels et endpoints
- **Frontend Angular (`http://localhost:4200`)** : HTTP **200** ✅
- **Backend FastAPI (`http://localhost:8000/openapi.json`)** : HTTP **200** ✅
- **Système RAG ChromaDB (`GET /api/chat/rag/search?query=fracture+radius&n_results=1`)** : retourne les protocoles médicaux indexés (`results_count: 1`) ✅
- **Base de données PostgreSQL** : création automatique des tables et vérification de l'utilisateur admin au démarrage (`create_tables.py`) ✅

