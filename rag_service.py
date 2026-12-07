"""
Service RAG pour recommandation de traitement
Utilise une base de données de protocoles médicaux réels
"""
from treatment_protocols import get_treatment_recommendation

class RAGService:
    def __init__(self):
        # Plus besoin de ChromaDB - on utilise la base de protocoles
        pass
    
    def get_treatment(self, partie_corps: str, fracture_detectee: bool) -> str:
        """
        Obtenir une recommandation de traitement
        
        Args:
            partie_corps: Partie du corps (ex: "radius", "tibia", "femur", "poignet")
            fracture_detectee: True si fracture détectée
            
        Returns:
            Protocole de traitement détaillé avec médicaments et doses
        """
        if not fracture_detectee:
            return "Aucune fracture détectée. Pas de traitement nécessaire."
        
        # Obtenir le protocole depuis la base de données
        recommendation = get_treatment_recommendation(partie_corps)
        
        return recommendation

# Instance globale
rag_service = RAGService()
