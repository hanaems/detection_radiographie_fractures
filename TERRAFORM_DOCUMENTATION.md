# Documentation Infrastructure as Code (Terraform) — FractureAI

Ce document explique l'infrastructure décrite avec **Terraform** dans le dossier `infra/` pour le projet **FractureAI**, suivant la structure du TP DevOps (*provider `kreuzwerker/docker`*, module `base_donnees`, variables, secrets et workspaces).

---

## 1. Pourquoi Terraform ?

Au lieu de créer manuellement le réseau Docker, les volumes, la base PostgreSQL, Adminer, le backend et le frontend, Terraform décrit toute l'infrastructure dans des fichiers `.tf` versionnés sur Git :
- **Reproductibilité** : déployer à l'identique les environnements `dev`, `recette` et `prod` grâce aux **workspaces** et au préfixe `${local.env}-fractureai`.
- **Détection de dérive (drift)** : `terraform plan` compare le code, le state et Docker pour ne recréer que ce qui manque.
- **Séparation des environnements et secrets** : aucun mot de passe en dur dans le code (le mot de passe PostgreSQL est injecté via `TF_VAR_db_password`).

---

## 2. Structure du dossier `infra/`

```text
infra/
├── .gitignore                      # Exclut .terraform/, *.tfstate*, crash.log, *.tfvars.secret
├── .terraform.lock.hcl             # Verrouillage des versions exactes des providers (versionné)
├── versions.tf                     # Version Terraform (>= 1.6) et provider kreuzwerker/docker (~> 3.0)
├── variables.tf                    # Variables (environnement, ports, version_app, db_password)
├── terraform.tfvars                # Valeurs non secrètes (environnement = "dev", version_app = "1.0.0")
├── main.tf                         # Réseau Docker, appel module base_donnees, Backend & Frontend
├── outputs.tf                      # URLs exposées (Adminer, Backend, Frontend, réseau, conteneur DB)
└── modules/
    └── base_donnees/
        ├── variables.tf
        ├── main.tf                 # Volume pgdata, images & conteneurs PostgreSQL 16 + Adminer
        └── outputs.tf
```

---

## 3. Répartition du travail en binôme

- **Salma (`salmael22` — branche `feature/terraform-infra-db`)** : `infra/.gitignore`, `versions.tf`, `variables.tf`, `terraform.tfvars` et le module `infra/modules/base_donnees/` (volume persistant, PostgreSQL 16 avec alias `db`, Adminer).
- **Hanae (`hanaems` — branche `feature/terraform-apps`)** : `infra/main.tf` (réseau privé, conteneurs `backend` et `frontend` construits depuis nos Dockerfiles), `infra/outputs.tf`, intégration de `terraform fmt` et `terraform validate` dans `.github/workflows/ci.yml`, et documentation.

---

## 4. Commandes Terraform essentielles (pour la soutenance)

| Commande | Rôle |
|---|---|
| `terraform init` | Télécharge le provider `kreuzwerker/docker` dans `.terraform/` et génère `.terraform.lock.hcl`. |
| `terraform fmt` | Formate proprement les fichiers `.tf`. |
| `terraform validate` | Vérifie la syntaxe et la cohérence des références sans toucher à Docker. |
| `terraform plan` | Affiche les ressources à créer (`+`), modifier (`~`) ou remplacer (`-/+`) sans rien exécuter. |
| `terraform apply` | Applique le plan après confirmation. |
| `terraform output` | Affiche les URLs exposées (`url_frontend`, `url_backend`, `url_adminer`). |
| `terraform state list` | Liste les ressources gérées dans le state local. |
| `terraform workspace new recette` | Crée un workspace isolé (`recette` ou `prod`) avec son propre state et ses propres ports. |
| `terraform destroy` | Supprime proprement les ressources gérées par Terraform (le volume reste isolé si conservé). |

---

## 5. Sécurité des secrets et du State

- La variable `db_password` est déclarée `sensitive = true` et n'est **jamais** écrite dans `terraform.tfvars`.
- Avant `terraform plan` ou `terraform apply`, elle se passe en variable d'environnement :
  ```powershell
  $env:TF_VAR_db_password = "VotreMotDePasseSolide"
  ```
- Comme le state (`terraform.tfstate`) stocke les attributs en clair, il est strictement exclu par `infra/.gitignore`. En revanche, `.terraform.lock.hcl` est versionné pour garantir les mêmes versions de providers dans la CI GitHub Actions.
