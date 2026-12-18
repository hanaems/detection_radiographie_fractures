"""
Service RAG intelligent pour recommandations médicales
Utilise ChromaDB + Sentence Transformers + Gemini pour analyse contextuelle
"""
from sentence_transformers import SentenceTransformer
import chromadb
from typing import List, Dict
import os

class RAGService:
    def __init__(self):
        """Initialise le service RAG avec ChromaDB et le modèle d'embedding"""
        try:
            # Charger le modèle d'embedding multilingue
            print("🤖 Chargement du modèle d'embedding...")
            self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            
            # Connexion à ChromaDB
            chroma_path = "./chroma_db"
            if not os.path.exists(chroma_path):
                print("❌ ChromaDB non trouvé. Exécutez: python rag_setup.py")
                self.client = None
                self.collection = None
                return
            
            print(f"📂 Connexion à ChromaDB: {chroma_path}")
            self.client = chromadb.PersistentClient(path=chroma_path)
            
            try:
                self.collection = self.client.get_collection("traitements")
                count = self.collection.count()
                print(f"✅ RAG Service initialisé - {count} documents indexés")
            except:
                print("⚠️  Collection 'traitements' non trouvée. Exécutez: python rag_setup.py")
                self.collection = None
                
        except Exception as e:
            print(f"❌ Erreur initialisation RAG: {e}")
            self.client = None
            self.collection = None
    
    def search_medical_knowledge(self, query: str, n_results: int = 3) -> List[Dict]:
        """
        Recherche sémantique dans la base de connaissances médicales
        
        Args:
            query: Question ou contexte médical
            n_results: Nombre de résultats à retourner
            
        Returns:
            Liste de dictionnaires contenant les documents pertinents
        """
        if not self.collection:
            print("⚠️  RAG non disponible")
            return []
        
        try:
            # Créer l'embedding de la query
            query_embedding = self.model.encode([query])
            
            # Rechercher dans ChromaDB
            results = self.collection.query(
                query_embeddings=query_embedding.tolist(),
                n_results=n_results
            )
            
            # Formater les résultats
            documents = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'content': doc,
                        'distance': results['distances'][0][i] if 'distances' in results else None,
                        'metadata': results['metadatas'][0][i] if 'metadatas' in results else {}
                    })
            
            return documents
            
        except Exception as e:
            print(f"❌ Erreur recherche RAG: {e}")
            return []
    
    def get_treatment_recommendation(self, 
                                    partie_corps: str, 
                                    fracture_type: str = None,
                                    patient_context: str = None) -> str:
        """
        Obtenir une recommandation de traitement basée sur le RAG + Gemini
        
        Args:
            partie_corps: Partie du corps fracturée
            fracture_type: Type de fracture (optionnel)
            patient_context: Contexte patient (âge, antécédents, etc.)
            
        Returns:
            Recommandations de traitement formatées et clarifiées par Gemini
        """
        if not self.collection:
            return "⚠️ Système de recommandations non disponible."
        
        # Construire la query de recherche
        query_parts = [f"traitement fracture {partie_corps}"]
        if fracture_type:
            query_parts.append(fracture_type)
        if patient_context:
            query_parts.append(patient_context)
        
        query = " ".join(query_parts)
        
        # Rechercher les protocoles pertinents
        documents = self.search_medical_knowledge(query, n_results=3)
        
        if not documents:
            return "Aucun protocole spécifique trouvé dans la base médicale."
        
        # Extraire le contenu des documents
        docs_content = "\n\n".join([f"Source {i+1}:\n{doc['content']}" for i, doc in enumerate(documents)])
        
        # Utiliser Gemini pour générer une recommandation claire
        try:
            import google.genai as genai
            from config import settings
            
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            
            prompt = f"""Tu es un médecin orthopédiste. Génère une recommandation ULTRA-CONCISE.

**CAS :**
- Partie : {partie_corps}
- Fracture : {fracture_type or "Non spécifié"}

**PROTOCOLES :**
{docs_content}

**FORMAT (ULTRA-COURT) :**

**🏥 PRISE EN CHARGE**
• Immobilisation : [type]
• Contrôle radio : [quand]
• Antalgique : [palier]

**💊 TRAITEMENT**
• [Orthopédique/Chirurgical] - [durée immobilisation]

**📅 SUIVI**
• Contrôle : [dates]
• Reprise appui : [délai]

**⚠️ VIGILANCE**
• [1-2 complications principales]

**MAX 150 MOTS. Puces ultra-courtes.**
"""
            
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
            
            if response and response.text:
                return response.text.strip()
            else:
                return "Erreur lors de la génération des recommandations."
                
        except Exception as e:
            print(f"❌ Erreur Gemini pour recommandations: {e}")
            # Fallback : retourner un résumé des sources
            return f"**Protocoles identifiés :**\n\nLes documents médicaux recommandent une prise en charge adaptée pour fracture de {partie_corps}. Consulter les protocoles standards de votre établissement pour le traitement détaillé."
    
    def get_contextual_analysis(self, 
                               partie_corps: str,
                               efficientnet_result: dict,
                               yolo_result: dict,
                               patient_info: dict = None) -> str:
        """
        Génère une analyse contextuelle enrichie par le RAG
        
        Args:
            partie_corps: Partie du corps analysée
            efficientnet_result: Résultats EfficientNet
            yolo_result: Résultats YOLO
            patient_info: Informations patient
            
        Returns:
            Analyse contextuelle formatée avec recommandations RAG
        """
        # Construire le contexte de recherche
        is_fracture = efficientnet_result.get('prediction') == 'Fracture'
        
        if not is_fracture:
            return "✅ Aucune fracture détectée. Pas de protocole de traitement nécessaire."
        
        # Extraire le type de fracture des détections YOLO
        fracture_types = []
        for detection in yolo_result.get('detections', []):
            label = detection.get('label', '')
            if label:
                fracture_types.append(label)
        
        fracture_type = ", ".join(fracture_types) if fracture_types else "fracture"
        
        # Contexte patient
        patient_ctx = ""
        if patient_info:
            age = patient_info.get('age')
            sexe = patient_info.get('sexe', '')
            if age:
                patient_ctx = f"patient {sexe} {age} ans"
        
        # Obtenir les recommandations
        recommendations = self.get_treatment_recommendation(
            partie_corps=partie_corps,
            fracture_type=fracture_type,
            patient_context=patient_ctx
        )
        
        return recommendations

# Instance globale
rag_service = RAGService()
