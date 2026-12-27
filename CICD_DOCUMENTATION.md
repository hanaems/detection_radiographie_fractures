# Documentation CI/CD — GitHub Actions & GHCR (FractureAI)

Ce document explique les pipelines d'intégration continue (**CI**) et de déploiement continu (**CD**) mis en place avec **GitHub Actions** pour **FractureAI**.

---

## 1. Qu'est-ce que le CI/CD ? (Pour la soutenance)

- **CI (Continuous Integration — Intégration Continue)** : à chaque `git push` ou `Pull Request`, GitHub lance automatiquement une machine virtuelle qui vérifie que le code compile, que les tests passent et que les images Docker se construisent sans erreur. Cela évite de casser `develop` ou `main`.
- **CD (Continuous Deployment — Déploiement Continu)** : une fois le code validé sur `develop` ou `main`, GitHub construit les images Docker finales, les publie dans un registre (**GHCR — GitHub Container Registry**) et prépare la mise à jour du serveur Cloud.

---

## 2. Fichiers créés

| Fichier | Rôle |
|---|---|
| `.github/workflows/ci.yml` | Pipeline d'Intégration Continue (tests Backend, build Frontend, build Docker). |
| `.github/workflows/cd.yml` | Pipeline de Déploiement Continu (publication sur GHCR + hook Azure OIDC). |
| `tests/test_unit_backend.py` | Tests unitaires `pytest` légers (authentification `bcrypt`/JWT et mémoire de correction MD5). |

---

## 3. Fonctionnement du pipeline CI (`.github/workflows/ci.yml`)

Déclenché automatiquement sur `push` et `pull_request` vers **`develop`** et **`main`** :

1. **Job `backend-ci` (Python 3.11)** :
   - Récupère le code (`actions/checkout@v4`).
   - Génère un `config.py` de test à partir de variables d'environnement (car `config.py` est exclu par `.gitignore`).
   - Vérifie la syntaxe de tous les fichiers Python avec `python -m py_compile`.
   - Exécute `pytest tests/ -v`.
2. **Job `frontend-ci` (Node.js 22)** :
   - Installe les dépendances (`npm ci --legacy-peer-deps`).
   - Exécute `npm run build` pour vérifier la compilation TypeScript/Angular en mode production.
   - *Note* : `fracture-frontend/src/app/app.spec.ts` contient uniquement le test par défaut du CLI Angular (`Hello, fracture-frontend`) et n'a pas encore de tests unitaires métier.
3. **Job `docker-build-ci` (`needs: [backend-ci, frontend-ci]`)** :
   - Valide `docker compose config -q`.
   - Construit `fractureai-frontend:ci-test` et `fractureai-backend:ci-test` sans les pousser (`push: false`).

---

## 4. Fonctionnement du pipeline CD (`.github/workflows/cd.yml`)

Déclenché automatiquement sur `push` vers **`develop`** et **`main`** (ou manuellement via `workflow_dispatch`) :

1. **Job `build-and-push-ghcr`** :
   - Se connecte à **GitHub Container Registry (`ghcr.io`)** via le jeton automatique `secrets.GITHUB_TOKEN` (aucun mot de passe stocké dans le YAML).
   - Construit et publie deux images :
     - `ghcr.io/hanaems/fractureai-backend:<branche>`
     - `ghcr.io/hanaems/fractureai-frontend:<branche>`
   - Utilise le cache GitHub Actions (`type=gha`) pour accélérer les builds suivants.
2. **Job `deploy-cloud` (Azure Container Apps)** :
   - Ciblé sur l'environnement **`staging`** (pour `develop`) ou **`production`** (pour `main`).
   - Désactivé par défaut (`if: vars.AZURE_DEPLOY_ENABLED == 'true'`) tant qu'aucun serveur Cloud n'est raccordé, afin de ne jamais simuler un faux déploiement.
   - Utilise l'authentification **OIDC** (`azure/login@v2` avec `id-token: write`) et les GitHub Secrets suivants :
     - `AZURE_CLIENT_ID`
     - `AZURE_TENANT_ID`
     - `AZURE_SUBSCRIPTION_ID`
     - Variable `AZURE_RESOURCE_GROUP`

---

## 5. Sécurité des pipelines

- Permissions minimales (`contents: read` en CI ; `packages: write` et `id-token: write` uniquement en CD).
- Aucun secret, mot de passe ou clé API en clair dans les fichiers YAML.
- Utilisation de **GHCR** via `GITHUB_TOKEN` éphémère et d'**OIDC** (sans clés Cloud permanentes) pour le déploiement Cloud.

---

## 6. Résultats des vérifications locales

- **Syntaxe Python (`py_compile`)** : validée sur les 10 fichiers backend ✅
- **Syntaxe YAML (`ci.yml` & `cd.yml`)** : validée ✅
- **Tests unitaires (`pytest tests/ -v`)** : **4/4 tests passés** (`test_password_hashing_and_verification`, `test_jwt_create_and_decode`, `test_jwt_invalid_token_returns_none`, `test_correction_service_roundtrip`) ✅
- **Build Docker & Compose** : validé localement lors de la Mission 3 (`docker compose up --build`) ✅
- **Exécution réelle sur GitHub Actions & push GHCR** : sera déclenchée automatiquement dès le `git push` de `develop` et la création de la Pull Request sur GitHub.
