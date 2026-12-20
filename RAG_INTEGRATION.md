# Système RAG (Retrieval-Augmented Generation) Intégré

## 🎯 Vue d'ensemble

Le système RAG enrichit l'assistant IA avec des connaissances médicales provenant de la littérature scientifique. Il utilise :

- **ChromaDB** : Base de données vectorielle pour recherche sémantique rapide
- **Sentence Transformers** : Modèle d'embedding multilingue `paraphrase-multilingual-MiniLM-L12-v2`
- **Document source** : `docs/orthopaedic_trauma_extremity_fractures_id56_22_jun_2026.pdf`
- **Indexation** : 214 chunks de texte médical indexés

## ✅ Fonctionnalités implémentées

### 1. Service RAG (`rag_service.py`)
- ✅ Chargement automatique du modèle d'embedding
- ✅ Connexion à ChromaDB
- ✅ Recherche sémantique dans la base médicale
- ✅ Extraction de protocoles de traitement contextuels

### 2. Intégration Gemini (`gemini_service.py`)
- ✅ Enrichissement automatique des analyses avec protocoles RAG
- ✅ Contexte médical enrichi dans les conversations
- ✅ Recommandations basées sur la littérature scientifique

### 3. API Backend (`app_chat.py`)
- ✅ Route `/api/chat/analyze-context` enrichie avec RAG
- ✅ Nouvelle route `/api/chat/rag/search` pour recherche directe
- ✅ Intégration transparente dans les conversations

## 🔧 Configuration

### Dépendances installées
```
chromadb==1.5.9
sentence-transformers==6.3.0
```

### Base de données
- Localisation : `./chroma_db/`
- Collection : `traitements`
- Documents indexés : 214 chunks

## 📊 Workflow

### Analyse d'une radiographie avec RAG :

1. **Détection IA** : EfficientNet + YOLOv8 analysent l'image
2. **Recherche RAG** : Si fracture détectée → recherche protocoles pertinents
3. **Enrichissement** : Protocoles médicaux ajoutés au contexte Gemini
4. **Réponse intelligente** : Gemini génère une réponse enrichie avec références médicales

### Exemple de recherche RAG :

```python
from rag_service import rag_service

# Recherche de protocoles
docs = rag_service.search_medical_knowledge(
    "traitement fracture radius poignet",
    n_results=3
)

# Résultat : Liste de documents pertinents avec scores de similarité
```

## 🌐 API Endpoints

### GET `/api/chat/rag/search`
Recherche directe dans la base de connaissances

**Paramètres** :
- `query` (string, required) : Question ou contexte médical
- `n_results` (int, optional, max 10) : Nombre de résultats

**Exemple** :
```
GET /api/chat/rag/search?query=fracture+radius&n_results=2
```

**Réponse** :
```json
{
  "query": "fracture radius",
  "results_count": 2,
  "documents": [
    {
      "content": "Protocole de traitement...",
      "distance": 0.234,
      "metadata": {}
    }
  ]
}
```

## 🎨 Interface Frontend

Le frontend utilise déjà l'API enrichie par RAG via :
- Bouton "Discuter avec l'assistant IA" sur page Analyses
- Création automatique de conversation avec contexte enrichi
- Réponses incluant protocoles médicaux pertinents

## 🔄 Mise à jour de la base RAG

Pour réindexer ou ajouter des documents :

```bash
# Réindexer le PDF existant
python rag_setup.py

# Vérifier le système
python verify_rag.py

# Tester la recherche
python test_rag.py
```

## 📈 Performance

- **Temps de chargement initial** : ~5-10 secondes (modèle + ChromaDB)
- **Temps de recherche** : <100ms par requête
- **Précision** : Recherche sémantique multilingue (FR/EN)

## 🔐 Sécurité

- Base de données locale uniquement
- Pas d'envoi de données médicales à des services externes (sauf Gemini API)
- Protocoles anonymisés dans la base vectorielle

## 🚀 Prochaines améliorations possibles

1. ✨ Ajout de plus de documents médicaux
2. ✨ Cache des résultats RAG fréquents
3. ✨ Interface frontend pour explorer la base RAG
4. ✨ Métriques de pertinence des réponses
5. ✨ Support multi-langues (EN/FR/AR)

## 🧪 Tests

Le système a été testé avec succès :
- ✅ Chargement du modèle et ChromaDB
- ✅ Recherche de protocoles pour différentes fractures
- ✅ Intégration dans Gemini
- ✅ API endpoints fonctionnels

---

**Status** : ✅ Système RAG opérationnel et intégré
**Version** : 1.0
**Date** : Décembre 2026
