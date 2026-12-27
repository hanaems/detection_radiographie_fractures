output "environnement" {
  value = local.env
}

output "reseau" {
  value = docker_network.reseau.name
}

output "nom_conteneur_db" {
  value = module.base_donnees.nom_conteneur_db
}

output "url_adminer" {
  value = module.base_donnees.url_adminer
}

output "url_backend" {
  value = "http://localhost:${lookup(var.ports_backend, local.env, 8000)}"
}

output "url_frontend" {
  value = "http://localhost:${lookup(var.ports_frontend, local.env, 4200)}"
}
