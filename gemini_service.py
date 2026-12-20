"""
Service LLM avec Google Gemini - nouvelle API google-genai
"""
from google import genai
from google.genai import types
from config import settings
from typing import List, Optional
import base64, io
from PIL import Image

# Client Gemini
client = genai.Client(api_key=settings.GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = """Tu es un assistant médical spécialisé en radiologie et fractures osseuses. Réponds en français, de façon concise et professionnelle. Tu analyses les résultats IA (EfficientNet + YOLOv8) et aides les médecins. Tes réponses sont une aide à la décision."""

class GeminiService:

    def send_message_simple(self, message: str, history: list = None, images: list = None) -> str:
        """Envoie un message à Gemini avec support image Vision."""
        import base64 as b64mod
        try:
            contents = []

            # Ajouter l'historique
            if history:
                for h in history:
                    contents.append(types.Content(
                        role=h["role"],
                        parts=[types.Part(text=p) if isinstance(p, str) else p
                               for p in h["parts"]]
                    ))

            # Construire les parts du message actuel
            current_parts = []

            # Ajouter les images si présentes
            if images:
                for img_b64 in images:
                    try:
                        raw = img_b64.split(",")[1] if "," in img_b64 else img_b64
                        img_bytes = b64mod.b64decode(raw)
                        buf_in = io.BytesIO(img_bytes)
                        pil_img = Image.open(buf_in).convert("RGB")
                        buf_out = io.BytesIO()
                        pil_img.save(buf_out, format="JPEG", quality=80)
                        current_parts.append(types.Part(
                            inline_data=types.Blob(
                                mime_type="image/jpeg",
                                data=buf_out.getvalue()
                            )
                        ))
                    except Exception as ie:
                        print(f"⚠️ Image skip: {ie}")

            current_parts.append(types.Part(text=message))

            contents.append(types.Content(role="user", parts=current_parts))

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.7,
                    max_output_tokens=512,
                )
            )
            return response.text

        except Exception as e:
            print(f"❌ Erreur Gemini: {e}")
            raise e

    def send_message(self, chat_session, message: str, images: list = None) -> str:
        """Compatibilité — utilise send_message_simple."""
        return self.send_message_simple(message, images=images)

    def create_chat_session(self, history: list = None):
        """Retourne l'historique pour compatibilité."""
        return history or []

    def analyze_xray_with_context(self, image_base64: str, efficientnet_result: dict,
                                   yolo_result: dict, patient_info: dict = None,
                                   question: str = None) -> str:
        """Analyse le contexte complet d'un examen et génère une introduction médicale enrichie par RAG."""
        
        # Importer le service RAG
        try:
            from rag_service import rag_service
            rag_available = True
        except:
            rag_available = False

        # Construire le contexte
        yolo_zones = ", ".join([d.get("label","") for d in yolo_result.get("detections",[])])
        patient_ctx = ""
        if patient_info:
            age = patient_info.get("age")
            sexe = patient_info.get("sexe","")
            ant  = patient_info.get("antecedents","")
            if age: patient_ctx += f"Patient : {sexe} {age} ans."
            if ant: patient_ctx += f" Antécédents : {ant}."

        # Obtenir les recommandations RAG si fracture détectée
        rag_recommendations = ""
        is_fracture = efficientnet_result.get('prediction') == 'Fracture'
        
        if is_fracture and rag_available:
            try:
                # Chercher dans la base de connaissances médicales
                partie_corps = patient_info.get('partie_corps', 'os') if patient_info else 'os'
                fracture_types = [d.get('label', '') for d in yolo_result.get('detections', [])]
                fracture_type = fracture_types[0] if fracture_types else None
                
                rag_docs = rag_service.search_medical_knowledge(
                    f"traitement fracture {partie_corps} {fracture_type or ''}",
                    n_results=2
                )
                
                if rag_docs:
                    rag_recommendations = "\n\n📚 PROTOCOLES MÉDICAUX PERTINENTS (issus de la littérature):\n\n"
                    for i, doc in enumerate(rag_docs, 1):
                        # Limiter la longueur pour ne pas surcharger le prompt
                        content = doc['content'][:500] + "..." if len(doc['content']) > 500 else doc['content']
                        rag_recommendations += f"[Source {i}]\n{content}\n\n"
            except Exception as e:
                print(f"⚠️ Erreur RAG: {e}")

        prompt = f"""Contexte d'une analyse radiologique :

{patient_ctx}

Résultat EfficientNet B0 :
- Verdict : {efficientnet_result.get('prediction','?')}
- Confiance : {efficientnet_result.get('confidence','?')}%
- Probabilité fracture : {efficientnet_result.get('prob_fracture','?')}%

Résultat YOLOv8 :
- Détections : {yolo_result.get('nb_detections', 0)} zone(s)
- Zones identifiées : {yolo_zones or 'Aucune'}
- Accord des modèles : {'Oui' if efficientnet_result.get('prediction') == 'Fracture' and yolo_result.get('has_fracture') else 'Non'}
{rag_recommendations}
Question du médecin : {question or "Présente-toi et résume ce que tu as analysé. Mentionne les protocoles pertinents si fracture détectée."}

Réponds en français de façon concise et professionnelle. Si fracture détectée et protocoles fournis ci-dessus, intègre-les naturellement dans ta réponse."""

        # Envoyer avec l'image � Gemini Vision
        try:
            import base64 as b64mod
            if image_base64:
                raw = image_base64.split(",")[1] if "," in image_base64 else image_base64
                img_bytes = b64mod.b64decode(raw)
                buf_in = io.BytesIO(img_bytes)
                pil_img = Image.open(buf_in).convert("RGB")
                buf_out = io.BytesIO()
                pil_img.save(buf_out, format="JPEG", quality=80)
                jpeg_bytes = buf_out.getvalue()
                contents = [
                    types.Content(role="user", parts=[
                        types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=jpeg_bytes)),
                        types.Part(text=prompt)
                    ])
                ]
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.4,
                        max_output_tokens=512,
                    )
                )
                return response.text
        except Exception as img_e:
            print(f"?? Vision failed, fallback text: {img_e}")
        return self.send_message_simple(prompt)


        """Analyse une radiographie avec Gemini Vision."""
        try:
            # Décoder l'image
            if "," in image_base64:
                image_base64 = image_base64.split(",")[1]
            image_bytes = base64.b64decode(image_base64)
            img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            buf = io.BytesIO()
            img.save(buf, format="JPEG")
            buf.seek(0)

            q = question or "Analyse cette radiographie. Y a-t-il des signes de fracture ? Si oui, précise la localisation et le type."

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    types.Content(role="user", parts=[
                        types.Part(inline_data=types.Blob(
                            mime_type="image/jpeg",
                            data=buf.getvalue()
                        )),
                        types.Part(text=q)
                    ])
                ],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.4,
                    max_output_tokens=1024,
                )
            )
            return response.text

        except Exception as e:
            print(f"❌ Erreur Gemini Vision: {e}")
            raise e

# Instance globale
gemini_service = GeminiService()

