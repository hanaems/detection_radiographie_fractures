<#
.SYNOPSIS
    Bascule l'identite Git locale entre Hanae (hanaems) et Salma (salmael22)
    sans modifier la configuration globale ni les cles SSH.

.EXAMPLE
    .\git-switch-user.ps1 hanae
    .\git-switch-user.ps1 salma
    .\git-switch-user.ps1 status
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("hanae", "salma", "status")]
    [string]$User
)

switch ($User) {
    "hanae" {
        git config --local user.name "Hanae"
        git config --local user.email "hanaemessaoudi0@gmail.com"
        Write-Host "[OK] Identite locale active : Hanae <hanaemessaoudi0@gmail.com>" -ForegroundColor Green
        Write-Host "     Compte GitHub associe   : hanaems" -ForegroundColor Cyan
        Write-Host "     Remote SSH recommande   : devops-hanae" -ForegroundColor Cyan
    }
    "salma" {
        git config --local user.name "Salma"
        git config --local user.email "salmaelmakoul6@gmail.com"
        Write-Host "[OK] Identite locale active : Salma <salmaelmakoul6@gmail.com>" -ForegroundColor Green
        Write-Host "     Compte GitHub associe   : salmael22" -ForegroundColor Cyan
        Write-Host "     Remote SSH recommande   : devops-salma" -ForegroundColor Cyan
    }
    "status" {
        $name = git config --local user.name
        $email = git config --local user.email
        Write-Host "Identite locale actuelle :" -ForegroundColor Yellow
        Write-Host "  user.name  = $name"
        Write-Host "  user.email = $email"
    }
}
