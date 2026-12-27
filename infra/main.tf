locals {
  env     = terraform.workspace == "default" ? var.environnement : terraform.workspace
  prefixe = "${local.env}-fractureai"
}

# ---------- Réseau privé Docker
resource "docker_network" "reseau" {
  name = "${local.prefixe}-net"
}

# ---------- Base de données PostgreSQL et Adminer (module)
module "base_donnees" {
  source = "./modules/base_donnees"

  prefixe      = local.prefixe
  reseau       = docker_network.reseau.name
  mot_de_passe = var.db_password
  port_adminer = lookup(var.ports_adminer, local.env, 8080)
}

# ---------- Backend FastAPI + IA (EfficientNet, YOLOv8, Grad-CAM, RAG)
resource "docker_image" "backend" {
  name         = "fractureai-backend:${var.version_app}"
  keep_locally = true

  build {
    context    = "${path.module}/.."
    dockerfile = "Dockerfile.backend"
  }
}

resource "docker_container" "backend" {
  name    = "${local.prefixe}-backend"
  image   = docker_image.backend.image_id
  restart = "unless-stopped"

  ports {
    internal = 8000
    external = lookup(var.ports_backend, local.env, 8000)
  }

  env = [
    "DB_HOST=db",
    "DB_PORT=5432",
    "DB_USER=postgres",
    "DB_PASSWORD=${var.db_password}",
    "DB_NAME=fracture_detection",
  ]

  networks_advanced {
    name    = docker_network.reseau.name
    aliases = ["backend"]
  }

  depends_on = [module.base_donnees]
}

# ---------- Frontend Angular + Nginx
resource "docker_image" "frontend" {
  name         = "fractureai-frontend:${var.version_app}"
  keep_locally = true

  build {
    context    = "${path.module}/../fracture-frontend"
    dockerfile = "Dockerfile"
  }
}

resource "docker_container" "frontend" {
  name    = "${local.prefixe}-frontend"
  image   = docker_image.frontend.image_id
  restart = "unless-stopped"

  ports {
    internal = 80
    external = lookup(var.ports_frontend, local.env, 4200)
  }

  networks_advanced {
    name = docker_network.reseau.name
  }

  depends_on = [docker_container.backend]
}
