# Guide de Test RAG

## ✅ Vérification complète

Le système RAG est maintenant intégré et prêt pour le test.

## 🚀 Démarrage

### 1. Backend (Terminal 1)
```bash
cd C:\Users\Hanae\Downloads\-detection-fractures
python app.py
```
Attendre: `✅ YOLOv8 chargé!` et `Uvicorn running on http://127.0.0.1:8000`

### 2. Frontend (Terminal 2)
```bash
cd C:\Users\Hanae\Downloads\-detection-fractures\fracture-frontend
ng serve
```
Attendre: `✔ Compiled successfully.` et ouvrir `http://localhost:4200`

## 📋 Scénario de test

### Étape 1: Connexion
- Ouvrir `http://localhost:4200/login`
- Se connecter avec ton compte médecin

### Étape 2: Créer une analyse
- Aller dans **Analyses**
- Sélectionner un patient
- **Important**: Choisir partie du corps = **"Poignet"** ou **"Avant-bras"** (correspond au radius)
- Uploader une radiographie avec fracture
- Cliquer **"Lancer l'analyse IA"**

### Étape 3: Vérifier le RAG
Après analyse, dans la page **Validation**:
- ✅ Tu dois voir une **box verte** avec:
  - Titre: **"💊 Traitement suggéré (RAG)"**
  - Contenu: Recommandation de traitement automatique
  - Sections: IMMOBILISATION, IMAGERIE, MÉDICAMENTS, RÉÉDUCATION

### Étape 4: Validation
- Choisir **Confirmer** / **Corriger** / **Rejeter**
- Ajouter observations si nécessaire
- Cliquer **"✓ Valider et générer le rapport"**

### Étape 5: Télécharger PDF
- Sur la page finale, cliquer **"📄 Télécharger le rapport PDF"**
- Vérifier que le PDF s'ouvre correctement

## 🔍 Ce qui a été modifié

### Backend (`app.py`)
- ✅ Import du `rag_service`
- ✅ Génération traitement après analyse IA
- ✅ Ajout champ `traitement_recommande` dans réponse JSON

### Frontend
- ✅ `analyses.ts`: Variable `traitementRecommande`
- ✅ `analyses.ts`: Récupération depuis réponse API
- ✅ `analyses.html`: Box affichage traitement
- ✅ `analyses.scss`: Styles de la box verte

### RAG
- ✅ PDF: 214 chunks indexés
- ✅ ChromaDB: Base vectorielle fonctionnelle
- ✅ Service: `rag_service.py` génère recommandations

## 🎯 Résultat attendu

Quand tu analyses une fracture du **radius/poignet**:
```
💊 Traitement suggéré (RAG)

RECOMMANDATION DE TRAITEMENT - Fracture radius (avant-bras)

⚠️ AVERTISSEMENT: Cette recommandation est générée automatiquement 
et doit être validée par un médecin.

📋 PROTOCOLE SUGGÉRÉ:

1. IMMOBILISATION
   - Attelle ou plâtre selon gravité
   - Durée estimée: 4-8 semaines

2. IMAGERIE DE CONTRÔLE
   - Radio à J7, J15, J30
   - Vérification consolidation

3. TRAITEMENT MÉDICAMENTEUX
   - Antalgiques selon douleur
   - Anti-inflammatoires si nécessaire

4. RÉÉDUCATION
   - Kinésithérapie post-immobilisation
   - Reprise progressive activités

📄 Source: Guidelines orthopédiques (JTS CPG)

✅ VALIDATION MÉDICALE REQUISE
```

## ⚠️ Notes importantes

- Si **aucune fracture** détectée → Pas de traitement affiché
- Le RAG s'active **uniquement pour les fractures**
- Parties du corps supportées: poignet, avant-bras, cheville, genou, fémur, etc.
- Le traitement est **indicatif** - le médecin doit valider

## 🐛 Debug

Si le traitement ne s'affiche pas:
1. Vérifier console backend: chercher `⚠️ Erreur RAG:`
2. Vérifier console frontend (F12): chercher `traitement_recommande`
3. Relancer: `python verify_rag.py`
