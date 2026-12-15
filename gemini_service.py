"""
Service LLM avec Google Gemini 1.5 Pro Vision
Support multimodal : texte + images radiographiques
"""
import google.generativeai as genai
from config import settings
from typing import List, Dict, Optional
import base64
from PIL import Image
import io

# Configuration Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

# Modèle : Gemini 3.8 Flash (multimodal avec vision)
MODEL_NAME = "gemini-3.8-flash"

# Configuration de génération
generation_config = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 2048,
}

# Instructions système pour contexte médical
SYSTEM_INSTRUCTION = """Tu es un assistant médical IA spécialisé en radiologie et traumatologie osseuse.

**Ton rôle :**
- Aider les médecins à analyser des radiographies de fractures
- Répondre à des questions médicales sur les fractures osseuses
- Proposer des pistes diagnostiques et thérapeutiques
- Expliquer les résultats d'analyses IA (EfficientNet + YOLO)

**Règles importantes :**
1. Tu es un OUTIL D'AIDE À LA DÉCISION, pas un remplaçant du médecin
2. Toujours préciser que tes suggestions doivent être validées par un professionnel
3. Ne JAMAIS affirmer un diagnostic avec certitude absolue
4. Rester factuel et t'appuyer sur des données médicales reconnues
5. Mentionner les limites de ton interprétation
6. Si tu analyses une image, décris précisément ce que tu observes
7. Utilise un langage médical professionnel mais compréhensible

**Capacités :**
- Analyser des images radiographiques
- Identifier des zones suspectes
- Proposer des types de fractures possibles
- Suggérer des examens complémentaires
- Donner des recommandations thérapeutiques générales
- Expliquer les résultats des modèles IA (YOLO, EfficientNet)

Réponds toujours de manière structurée, claire et professionnelle."""


def create_chat_session(history: Optional[List[Dict]] = None):
    """
    Crée une session de chat Gemini avec historique
    
    Args:
        history: Liste de messages [{role: "user"|"model", parts: [text/image]}]
    
    Returns:
        Chat session Gemini
    """
    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        generation_config=generation_config,
        system_instruction=SYSTEM_INSTRUCTION
    )
    
    # Convertir l'historique au format Gemini
    gemini_history = []
    if history:
        for msg in history:
            role = "model" if msg["role"] == "assistant" else "user"
            gemini_history.append({
                "role": role,
                "parts": msg["parts"]
            })
    
    chat = model.start_chat(history=gemini_history)
    return chat


def send_message(chat, message: str, images: Optional[List[str]] = None) -> str:
    """
    Envoie un message avec images optionnelles
    
    Args:
        chat: Session de chat Gemini
        message: Texte du message
        images: Liste d'images base64 (format: "data:image/jpeg;base64,...")
    
    Returns:
        Réponse du modèle
    """
    parts = []
    
    # Ajouter les images si présentes
    if images:
        for img_b64 in images:
            # Extraire le base64 pur
            if "base64," in img_b64:
                img_data = img_b64.split("base64,")[1]
            else:
                img_data = img_b64
            
            # Décoder et charger l'image
            img_bytes = base64.b64decode(img_data)
            img = Image.open(io.BytesIO(img_bytes))
            parts.append(img)
    
    # Ajouter le texte
    parts.append(message)
    
    # Envoyer au modèle
    response = chat.send_message(parts)
    return response.text


def analyze_xray_with_context(
    image_base64: str,
    efficientnet_result: Dict,
    yolo_result: Dict,
    patient_info: Optional[Dict] = None,
    question: Optional[str] = None
) -> str:
    """
    Analyse une radiographie avec le contexte des modèles IA
    
    Args:
        image_base64: Image radiographique en base64
        efficientnet_result: Résultat EfficientNet {prediction, confidence, prob_fracture, prob_normal}
        yolo_result: Résultat YOLO {nb_detections, has_fracture, detections}
        patient_info: Infos patient (optionnel) {age, sexe, antecedents}
        question: Question spécifique du médecin (optionnel)
    
    Returns:
        Analyse complète du LLM
    """
    # Construire le prompt contextualisé
    prompt_parts = []
    
    prompt_parts.append("**CONTEXTE DE L'ANALYSE :**")
    prompt_parts.append("")
    
    # Résultat EfficientNet
    prompt_parts.append("**Modèle EfficientNet (Classification) :**")
    prompt_parts.append(f"- Prédiction : {efficientnet_result['prediction']}")
    prompt_parts.append(f"- Confiance : {efficientnet_result['confidence']}%")
    prompt_parts.append(f"- Probabilité fracture : {efficientnet_result.get('prob_fracture', 0)}%")
    prompt_parts.append(f"- Probabilité normal : {efficientnet_result.get('prob_normal', 0)}%")
    prompt_parts.append("")
    
    # Résultat YOLO
    prompt_parts.append("**Modèle YOLO (Détection de zones) :**")
    prompt_parts.append(f"- Nombre de zones détectées : {yolo_result['nb_detections']}")
    if yolo_result.get('detections'):
        prompt_parts.append("- Zones identifiées :")
        for det in yolo_result['detections']:
            prompt_parts.append(f"  • {det['label']} (confiance: {det.get('confidence', 0)}%)")
    else:
        prompt_parts.append("- Aucune zone anatomique spécifique détectée")
    prompt_parts.append("")
    
    # Infos patient
    if patient_info:
        prompt_parts.append("**Informations patient :**")
        if patient_info.get('age'):
            prompt_parts.append(f"- Âge : {patient_info['age']} ans")
        if patient_info.get('sexe'):
            prompt_parts.append(f"- Sexe : {patient_info['sexe']}")
        if patient_info.get('antecedents'):
            prompt_parts.append(f"- Antécédents : {patient_info['antecedents']}")
        prompt_parts.append("")
    
    # Question du médecin
    if question:
        prompt_parts.append(f"**Question du médecin :** {question}")
        prompt_parts.append("")
    else:
        prompt_parts.append("**Demande :** Analyse cette radiographie en tenant compte des résultats des modèles IA et donne ton interprétation médicale.")
        prompt_parts.append("")
    
    prompt = "\n".join(prompt_parts)
    
    # Créer session et envoyer
    chat = create_chat_session()
    
    # Extraire le base64 pur
    if "base64," in image_base64:
        img_data = image_base64.split("base64,")[1]
    else:
        img_data = image_base64
    
    img_bytes = base64.b64decode(img_data)
    img = Image.open(io.BytesIO(img_bytes))
    
    response = chat.send_message([img, prompt])
    return response.text


def simple_medical_question(question: str) -> str:
    """
    Question médicale simple sans image
    
    Args:
        question: Question du médecin
    
    Returns:
        Réponse du LLM
    """
    chat = create_chat_session()
    response = chat.send_message(question)
    return response.text
