variable "environnement" {
  description = "Nom de l'environnement (dev, recette, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "recette", "prod"], var.environnement)
    error_message = "L'environnement doit être dev, recette ou prod."
  }
}

variable "ports_adminer" {
  description = "Port de l'hôte publié pour Adminer, selon l'environnement"
  type        = map(number)
  default = {
    dev     = 8080
    recette = 8081
    prod    = 8082
  }
}

variable "ports_backend" {
  description = "Port de l'hôte publié pour le Backend FastAPI, selon l'environnement"
  type        = map(number)
  default = {
    dev     = 8000
    recette = 8001
    prod    = 8002
  }
}

variable "ports_frontend" {
  description = "Port de l'hôte publié pour le Frontend Angular, selon l'environnement"
  type        = map(number)
  default = {
    dev     = 4200
    recette = 4201
    prod    = 4202
  }
}

variable "version_app" {
  description = "Tag des images Docker FractureAI"
  type        = string
  default     = "1.0.0"
}

variable "db_password" {
  description = "Mot de passe PostgreSQL (fourni via TF_VAR_db_password)"
  type        = string
  sensitive   = true
}
