variable "prefixe" {
  description = "Préfixe de nommage des ressources"
  type        = string
}

variable "reseau" {
  description = "Nom du réseau Docker privé"
  type        = string
}

variable "mot_de_passe" {
  description = "Mot de passe PostgreSQL"
  type        = string
  sensitive   = true
}

variable "port_adminer" {
  description = "Port externe d'Adminer"
  type        = number
}
