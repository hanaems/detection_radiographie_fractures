# Guide de Workflow Git & Collaboration — FractureAI

Ce document décrit l'organisation Git, la gestion des branches, la configuration des **deux comptes GitHub sur une même machine** et les bonnes pratiques de collaboration DevOps adoptées pour le projet **FractureAI**.

---

## 1. Dépôts Git du projet

| Rôle | Remote | URL |
|---|---|---|
| Ancien dépôt (archive / sauvegarde) | `origin` | `https://github.com/hanaems/detection_radiographie_fractures.git` |
| Nouveau dépôt DevOps — **Hanae** | `devops-hanae` | `git@github-hanae:hanaems/detection_radiographie_fractures_devops.git` |
| Nouveau dépôt DevOps — **Salma** | `devops-salma` | `git@github-salma:hanaems/detection_radiographie_fractures_devops.git` |

L'intégralité de l'historique Git (25 commits réels réalisés par Hanae et Salma) est conservée sans réécriture ni `force push`.

---

## 2. Stratégie de branches (GitFlow adapté)

```text
main (version stable et protégée)
  └── develop (intégration continue des fonctionnalités)
        ├── feature/authentication        (authentification, JWT, profil, admin)
        ├── feature/patient-management    (CRUD patients, dossiers, historique)
        ├── feature/radiography-analysis  (EfficientNet B0, YOLOv8, Grad-CAM, PDF)
        ├── feature/ai-assistant          (chatbot Gemini Vision/LLM & RAG ChromaDB)
        └── feature/dashboard             (tableaux de bord médecin & admin)
```

| Branche | Rôle | Règle d'intégration |
|---|---|---|
| `main` | Version stable prête pour la soutenance / production | Protégée — uniquement via **Pull Request** depuis `develop` |
| `develop` | Branche principale de développement et d'intégration | Reçoit les branches `feature/*` via **Pull Request** |
| `feature/*` | Développement isolé d'une fonctionnalité précise | Créée depuis `develop`, supprimable après merge |
| `feature/patients-analyses-historique` | Ancienne branche historique conservée intacte | Archive de référence |

---

## 3. Configuration des deux comptes GitHub sur un même PC (SSH)

### Pourquoi SSH plutôt que HTTPS ?
En HTTPS sous Windows, `credential.helper=manager` (Windows Credential Manager) mémorise un seul jeton pour `github.com`, ce qui provoque des conflits lors du basculement entre deux comptes.

Avec **SSH**, chaque développeuse dispose de sa **propre clé Ed25519** et d'un **alias distinct** dans `~/.ssh/config` :

| Développeuse | Compte GitHub | Email vérifié | Clé SSH | Alias SSH |
|---|---|---|---|---|
| **Hanae** | `hanaems` | `hanaemessaoudi0@gmail.com` | `~/.ssh/id_ed25519_hanaems` | `github-hanae` |
| **Salma** | `salmael22` | `salmaelmakoul6@gmail.com` | `~/.ssh/id_ed25519_salmael22` | `github-salma` |

### Fichier `~/.ssh/config`
```sshconfig
# Compte GitHub Hanae (hanaems)
Host github-hanae
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_hanaems
    IdentitiesOnly yes

# Compte GitHub Salma (salmael22)
Host github-salma
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_salmael22
    IdentitiesOnly yes
```

### Tester la connexion SSH des deux comptes
```powershell
ssh -T git@github-hanae
# Résultat attendu : Hi hanaems! You've successfully authenticated...

ssh -T git@github-salma
# Résultat attendu : Hi salmael22! You've successfully authenticated...
```

> **Note sécurité** : pour un environnement de production, il est recommandé de protéger chaque clé privée par une *passphrase* et d'utiliser `ssh-agent`.

---

## 4. Basculer d'identité Git avant chaque commit

Pour que chaque commit soit attribué à la **vraie développeuse** sur GitHub, on utilise le script local [git-switch-user.ps1](git-switch-user.ps1) :

```powershell
# Travailler en tant que Hanae
.\git-switch-user.ps1 hanae

# Travailler en tant que Salma
.\git-switch-user.ps1 salma

# Vérifier l'identité locale active
.\git-switch-user.ps1 status
```

---

## 5. Répartition des tâches entre les deux développeuses

| Branche | Responsable principale | Périmètre |
|---|---|---|
| `feature/authentication` | **Hanae** | Auth JWT, `bcrypt`, profil médecin, `adminGuard`, gestion comptes |
| `feature/patient-management` | **Salma** | CRUD patients, dossiers détaillés, historique, filtres |
| `feature/radiography-analysis` | **Hanae** | EfficientNet B0, Grad-CAM, YOLOv8, logique d'accord, rapports PDF |
| `feature/ai-assistant` | **Salma** | Chatbot Gemini Vision/LLM, RAG ChromaDB, protocoles médicaux |
| `feature/dashboard` | **Hanae & Salma** | Tableaux de bord médecin/admin, statistiques, logs, dark mode |

---

## 6. Cycle de travail quotidien (Commandes Git)

### A. Démarrer ou reprendre une fonctionnalité
```powershell
# 1. Choisir son identité (hanae ou salma)
.\git-switch-user.ps1 hanae

# 2. Se placer sur develop et récupérer les dernières modifications
git checkout develop
git pull devops-hanae develop

# 3. Se placer sur sa branche feature (ou la créer)
git checkout feature/authentication
# Si nouvelle branche :
# git checkout -b feature/nom-de-la-tache
```

### B. Enregistrer et pousser son travail (Convention de commits)
Nous utilisons des messages clairs au format **Conventional Commits** :
- `feat:` nouvelle fonctionnalité
- `fix:` correction de bug
- `docs:` documentation
- `refactor:` amélioration interne sans changement fonctionnel
- `chore:` maintenance, configuration

```powershell
git status
git add <fichiers_modifies>
git commit -m "feat(auth): ajout verification role administrateur"

# Pousser avec le bon remote SSH :
# Si Hanae :
git push -u devops-hanae feature/authentication
# Si Salma :
git push -u devops-salma feature/patient-management
```

### C. Pull Request et Merge
1. Sur GitHub (`detection_radiographie_fractures_devops`), ouvrir une **Pull Request** depuis `feature/<tache>` vers **`develop`**.
2. La collègue relit les changements (**Code Review**), commente si besoin et approuve.
3. Cliquer sur **Merge pull request** (sans supprimer `develop`).
4. Lorsque l'ensemble des fonctionnalités sur `develop` est testé et stable, ouvrir une **Pull Request** de `develop` vers **`main`**.

---

## 7. Protection de la branche `main` (sur GitHub)

Dans *Settings → Branches → Add branch protection rule* sur GitHub :
- **Branch name pattern** : `main`
- Cocher **Require a pull request before merging**
- Cocher **Require approvals** (1 approbation : l'autre développeuse)
- Cocher **Do not allow bypassing the above settings**
- Interdire les **force pushes** et les suppressions de branche.

---

## 8. Prévention des conflits Git

1. Toujours exécuter `git pull` sur `develop` avant de commencer une nouvelle tâche.
2. Travailler sur des branches `feature/*` courtes et ciblées.
3. Ne jamais modifier le même fichier en même temps sans prévenir sa binôme.
4. En cas de conflit lors d'un merge :
   ```powershell
   git status                  # identifier les fichiers en conflit
   # ouvrir les fichiers, garder le bon code entre <<<<<<<, =======, >>>>>>>
   git add <fichier_resolu>
   git commit
   ```
5. Ne **jamais** utiliser `git push --force` sur `main` ou `develop`.
