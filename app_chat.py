"""
Routes API Chat LLM
"""
from fastapi import APIRouter, HTTPException, Depends, Query, File, UploadFile
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import json

from database import get_db, Conversation, Message
from gemini_service import gemini_service

router = APIRouter(prefix="/api/chat", tags=["Chat LLM"])

# ══════════════════════════════════════════════════════════════════════════════
# SCHÉMAS PYDANTIC
# ══════════════════════════════════════════════════════════════════════════════
class ConversationCreate(BaseModel):
    patient_id: Optional[int] = None
    examen_id:  Optional[int] = None
    title:      Optional[str] = "Nouvelle conversation"

class MessageCreate(BaseModel):
    content: str
    images:  Optional[List[str]] = None

class ChatAnalyzeRequest(BaseModel):
    examen_id: int
    question:  Optional[str] = None

# ══════════════════════════════════════════════════════════════════════════════
# ROUTES
# ══════════════════════════════════════════════════════════════════════════════
@router.post("/conversations")
def create_conversation(data: ConversationCreate, user_id: int = Query(...), db: Session = Depends(get_db)):
    conv = Conversation(
        user_id=user_id,
        patient_id=data.patient_id,
        examen_id=data.examen_id,
        title=data.title
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return _conversation_dict(conv)

@router.get("/conversations")
def list_conversations(user_id: int = Query(...), db: Session = Depends(get_db)):
    convs = db.query(Conversation).filter(Conversation.user_id == user_id)\
              .order_by(Conversation.updated_at.desc()).all()
    return [_conversation_dict(c) for c in convs]

@router.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(404, "Conversation non trouvée")
    
    result = _conversation_dict(conv)
    result["messages"] = [_message_dict(m) for m in conv.messages]
    return result

@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(404, "Conversation non trouvée")
    db.delete(conv)
    db.commit()
    return {"message": "Conversation supprimée"}

@router.post("/conversations/{conversation_id}/messages")
def send_message_to_conversation(
    conversation_id: int,
    data: MessageCreate,
    db: Session = Depends(get_db)
):
    print(f"\n🔵 Réception message pour conversation {conversation_id}")
    print(f"📝 Contenu: {data.content[:100]}...")
    print(f"🖼️ Images: {len(data.images) if data.images else 0}")
    
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(404, "Conversation non trouvée")
    
    # Sauvegarder le message utilisateur
    user_msg = Message(
        conversation_id=conversation_id,
        role="user",
        content=data.content,
        images_json=json.dumps(data.images) if data.images else None
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)
    print(f"✅ Message utilisateur sauvegardé (ID: {user_msg.id})")
    
    # Construire l'historique pour Gemini (exclure le message qu'on vient d'ajouter)
    history = []
    all_messages = db.query(Message).filter(
        Message.conversation_id == conversation_id,
        Message.id != user_msg.id
    ).order_by(Message.created_at).all()
    
    for msg in all_messages:
        if msg.role == "system":
            continue  # Ignorer les messages système
        
        images = json.loads(msg.images_json) if msg.images_json else []
        parts = []
        if images:
            parts.extend(images)
        parts.append(msg.content)
        
        history.append({
            "role": msg.role,
            "parts": parts
        })
    
    print(f"📚 Historique: {len(history)} messages")
    
    # Créer session chat avec historique
    try:
        print("🤖 Appel Gemini...")
        # Extraire les images base64 du message actuel
        msg_images = data.images if data.images else []
        response_text = gemini_service.send_message_simple(data.content, history, images=msg_images)
        print(f"✅ Réponse Gemini reçue ({len(response_text)} caractères)")
    except Exception as e:
        # Supprimer le message utilisateur si erreur
        print(f"❌ ERREUR GEMINI: {str(e)}")
        import traceback
        traceback.print_exc()
        db.delete(user_msg)
        db.commit()
        raise HTTPException(500, f"Erreur Gemini API : {str(e)}")
    
    # Sauvegarder la réponse
    assistant_msg = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=response_text
    )
    db.add(assistant_msg)
    
    # Mettre à jour le timestamp de la conversation
    conv.updated_at = datetime.utcnow()
    
    # Mettre à jour le titre si c'est le premier échange
    message_count = db.query(Message).filter(Message.conversation_id == conversation_id).count()
    if message_count == 2:  # user + assistant
        conv.title = data.content[:50] + ("..." if len(data.content) > 50 else "")
    
    db.commit()
    db.refresh(assistant_msg)
    
    return {
        "user_message": _message_dict(user_msg),
        "assistant_message": _message_dict(assistant_msg)
    }

@router.post("/analyze-context")
def chat_analyze_context(data: ChatAnalyzeRequest, user_id: int = Query(...), db: Session = Depends(get_db)):
    from database import Examen
    
    # Récupérer l'examen
    examen = db.query(Examen).filter(Examen.id == data.examen_id).first()
    if not examen:
        raise HTTPException(404, "Examen non trouvé")
    
    if not examen.ai_result:
        raise HTTPException(400, "Aucune analyse IA disponible pour cet examen")
    
    # Préparer les données du contexte
    ai = examen.ai_result
    efficientnet_result = {
        "prediction": ai.eff_prediction,
        "confidence": ai.eff_confidence,
        "prob_fracture": ai.eff_prob_fracture,
        "prob_normal": ai.eff_prob_normal
    }
    
    yolo_detections = json.loads(ai.yolo_detections_json) if ai.yolo_detections_json else []
    yolo_result = {
        "nb_detections": ai.yolo_nb_detections,
        "has_fracture": ai.yolo_has_fracture,
        "detections": yolo_detections
    }
    
    # Infos patient
    patient_info = {}
    if examen.patient:
        patient_info = {
            "age": (datetime.now().year - examen.patient.date_naissance.year) if examen.patient.date_naissance else None,
            "sexe": examen.patient.sexe,
            "antecedents": examen.patient.antecedents,
            "partie_corps": examen.partie_corps
        }
    
    # Analyser avec Gemini + RAG
    try:
        response_text = gemini_service.analyze_xray_with_context(
            image_base64=examen.image_originale,
            efficientnet_result=efficientnet_result,
            yolo_result=yolo_result,
            patient_info=patient_info,
            question=data.question
        )
    except Exception as e:
        raise HTTPException(500, f"Erreur Gemini API : {str(e)}")
    
    # Créer une nouvelle conversation liée à l'examen — titre avec nom patient
    patient_name = f"{examen.patient.first_name} {examen.patient.last_name}" if examen.patient else "Patient"
    partie = examen.partie_corps or "Radiographie"
    conv = Conversation(
        user_id=user_id,
        patient_id=examen.patient_id,
        examen_id=examen.id,
        title=f"{patient_name} — {partie}"
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    
    # Sauvegarder le message initial système avec contexte
    system_msg = Message(
        conversation_id=conv.id,
        role="system",
        content=f"Contexte : Analyse de l'examen #{examen.id} - {examen.partie_corps or 'radiographie'}"
    )
    db.add(system_msg)
    
    # Si question posée, sauvegarder
    if data.question:
        user_msg = Message(
            conversation_id=conv.id,
            role="user",
            content=data.question
        )
        db.add(user_msg)
    
    # Sauvegarder la réponse
    assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=response_text
    )
    db.add(assistant_msg)
    db.commit()
    
    return {
        "conversation_id": conv.id,
        "analysis": response_text,
        "examen_id": examen.id
    }

@router.get("/rag/search")
def rag_search(query: str = Query(...), n_results: int = Query(default=3, le=10), db: Session = Depends(get_db)):
    """Recherche dans la base de connaissances médicales RAG"""
    try:
        from rag_service import rag_service
        
        documents = rag_service.search_medical_knowledge(query, n_results=n_results)
        
        return {
            "query": query,
            "results_count": len(documents),
            "documents": documents
        }
    except Exception as e:
        raise HTTPException(500, f"Erreur RAG : {str(e)}")

# ══════════════════════════════════════════════════════════════════════════════
# UPLOAD PDF ET ANALYSE
# ══════════════════════════════════════════════════════════════════════════════
@router.post("/upload-pdf")
async def upload_and_analyze_pdf(
    file: UploadFile = File(...),
    user_id: int = Query(...),
    question: str = Query(default="Résume ce document et donne les informations médicales importantes."),
    db: Session = Depends(get_db)
):
    """Upload un PDF, extrait le texte et l'analyse avec Gemini."""
    import pdfplumber
    import io as _io

    # Vérifier que c'est bien un PDF
    if not file.filename.endswith('.pdf'):
        raise HTTPException(400, "Seuls les fichiers PDF sont acceptés")

    contents = await file.read()

    # Extraire le texte du PDF
    try:
        pdf_text = ""
        with pdfplumber.open(_io.BytesIO(contents)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pdf_text += text + "\n"
    except Exception as e:
        raise HTTPException(400, f"Impossible de lire le PDF : {str(e)}")

    if not pdf_text.strip():
        raise HTTPException(400, "Le PDF ne contient pas de texte extractible (PDF scanné non supporté)")

    # Limiter le texte à 3000 caractères pour Gemini
    pdf_text_limited = pdf_text[:3000]
    if len(pdf_text) > 3000:
        pdf_text_limited += "\n[... document tronqué ...]"

    # Construire le prompt
    prompt = f"""Voici le contenu d'un document PDF médical :

---
{pdf_text_limited}
---

Question : {question}"""

    # Appeler Gemini
    try:
        response_text = gemini_service.send_message_simple(prompt)
    except Exception as e:
        raise HTTPException(500, f"Erreur Gemini : {str(e)}")

    # Créer une conversation avec ce contexte
    conv = Conversation(
        user_id=user_id,
        title=f"PDF : {file.filename[:40]}"
    )
    db.add(conv); db.commit(); db.refresh(conv)

    # Sauvegarder le message utilisateur (nom du fichier)
    user_msg = Message(
        conversation_id=conv.id,
        role="user",
        content=f"[PDF uploadé : {file.filename}]\n{question}"
    )
    db.add(user_msg)

    # Sauvegarder la réponse
    assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=response_text
    )
    db.add(assistant_msg)
    db.commit()

    return {
        "conversation_id": conv.id,
        "filename": file.filename,
        "pages_text_length": len(pdf_text),
        "analysis": response_text
    }

# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def _conversation_dict(c: Conversation):
    return {
        "id": c.id,
        "user_id": c.user_id,
        "patient_id": c.patient_id,
        "examen_id": c.examen_id,
        "title": c.title,
        "created_at": str(c.created_at),
        "updated_at": str(c.updated_at),
        "message_count": len(c.messages)
    }

def _message_dict(m: Message):
    images = json.loads(m.images_json) if m.images_json else []
    return {
        "id": m.id,
        "role": m.role,
        "content": m.content,
        "images": images,
        "created_at": str(m.created_at)
    }
