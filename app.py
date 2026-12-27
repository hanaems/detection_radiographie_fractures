"""
FractureAI — API Backend Complète
Auth · Patients · Examens · Analyse IA · Validation · PDF · Dashboard
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from datetime import datetime, date
from typing import Optional, List
import torch, torch.nn as nn
from torchvision import models, transforms
from PIL import Image, ImageDraw
from ultralytics import YOLO
import io, base64, json, uvicorn

from database import get_db, User, Patient, Examen, AIResult, Validation, ActivityLog, init_db
from auth import hash_password, verify_password, create_access_token
from rag_service import rag_service

# ══════════════════════════════════════════════════════════════════════════════
# MODÈLE IA — EfficientNet
# ══════════════════════════════════════════════════════════════════════════════
class BoneFractureClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        backbone = models.efficientnet_b0(weights=None)
        self.features   = backbone.features
        self.avgpool    = nn.AdaptiveAvgPool2d(1)
        self.classifier = nn.Sequential(
            nn.Dropout(0.4), nn.Linear(1280, 256),
            nn.ReLU(),       nn.Dropout(0.2),
            nn.Linear(256, 2),
        )
    def forward(self, x):
        x = self.features(x); x = self.avgpool(x)
        return self.classifier(torch.flatten(x, 1))

# ══════════════════════════════════════════════════════════════════════════════
# APP
# ══════════════════════════════════════════════════════════════════════════════
app = FastAPI(title="FractureAI API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"]
)

# ══════════════════════════════════════════════════════════════════════════════
# CHARGEMENT MODÈLES IA
# ══════════════════════════════════════════════════════════════════════════════
print("📂 Chargement des modèles IA...")
eff_model = BoneFractureClassifier()
ck = torch.load("models/best_model.pth", map_location="cpu")
eff_model.load_state_dict(ck["model_state_dict"])
eff_model.eval()
print("✅ EfficientNet chargé!")

yolo_model = YOLO("models/best.pt")
print("✅ YOLOv8 chargé!")

tf = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])
YOLO_COLORS = [
    (255,80,80),(80,200,120),(80,150,255),
    (255,180,50),(200,80,255),(50,220,220),(255,100,180),
]

# ══════════════════════════════════════════════════════════════════════════════
# FONCTIONS IA
# ══════════════════════════════════════════════════════════════════════════════
def run_efficientnet(image: Image.Image):
    img_t = tf(image).unsqueeze(0)
    with torch.no_grad():
        out   = eff_model(img_t)
        probs = torch.nn.functional.softmax(out, dim=1).squeeze()
    pred_idx = int(torch.argmax(probs))
    # Classe 0 = Fracture, Classe 1 = Normal (logique originale)
    fractured = pred_idx == 0
    return fractured, float(probs[pred_idx])*100, float(probs[0])*100, float(probs[1])*100

# ══════════════════════════════════════════════════════════════════════════════
# GRAD-CAM
# ══════════════════════════════════════════════════════════════════════════════
def is_xray_image(image: Image.Image) -> bool:
    """Vérifie si l'image ressemble à une radiographie osseuse."""
    import numpy as np
    img_array = np.array(image.convert("L"))
    mean_brightness = img_array.mean()
    std_brightness  = img_array.std()
    is_grayscale_like = std_brightness > 20
    is_medical_range  = 20 < mean_brightness < 230
    img_rgb = np.array(image.convert("RGB"))
    r, g, b = img_rgb[:,:,0], img_rgb[:,:,1], img_rgb[:,:,2]
    color_diff = (abs(r.astype(int) - g.astype(int)).mean() +
                  abs(g.astype(int) - b.astype(int)).mean())
    is_not_colorful = color_diff < 25
    return is_grayscale_like and is_medical_range and is_not_colorful

def run_gradcam(image: Image.Image) -> str:
    """Génère une carte de chaleur Grad-CAM sur la dernière couche de convolution d'EfficientNet B0."""
    import numpy as np
    import cv2

    activations = []
    gradients   = []

    def forward_hook(module, input, output):
        activations.append(output)

    def backward_hook(module, grad_input, grad_output):
        gradients.append(grad_output[0])

    target_layer = eff_model.features[-1]
    fh = target_layer.register_forward_hook(forward_hook)
    bh = target_layer.register_full_backward_hook(backward_hook)

    eff_model.zero_grad()
    img_t_grad = tf(image).unsqueeze(0)
    img_t_grad.requires_grad_(True)

    feats  = eff_model.features(img_t_grad)
    pooled = eff_model.avgpool(feats)
    flat   = torch.flatten(pooled, 1)
    logits = eff_model.classifier(flat)

    pred_class = int(torch.argmax(logits))
    logits[0, pred_class].backward()

    act = feats.detach().squeeze(0)
    with torch.no_grad():
        weights = torch.mean(act, dim=[1, 2])
        cam = torch.zeros(act.shape[1], act.shape[2])
        for i, w in enumerate(weights):
            cam += w * act[i]
        cam = torch.clamp(cam, min=0)

    cam = cam.numpy()
    if cam.max() > 0:
        cam = cam / cam.max()

    orig_w, orig_h = image.size
    cam_resized = cv2.resize(cam, (orig_w, orig_h))
    cam_uint8   = np.uint8(255 * cam_resized)
    heatmap     = cv2.applyColorMap(cam_uint8, cv2.COLORMAP_JET)
    heatmap_rgb = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)

    orig_np      = np.array(image.convert("RGB"))
    superimposed = cv2.addWeighted(orig_np, 0.55, heatmap_rgb, 0.45, 0)

    result_img = Image.fromarray(superimposed)
    buf = io.BytesIO()
    result_img.save(buf, format="JPEG", quality=90)
    gradcam_b64 = base64.b64encode(buf.getvalue()).decode()

    fh.remove()
    bh.remove()

    return f"data:image/jpeg;base64,{gradcam_b64}"
    """
    Génère une carte de chaleur Grad-CAM sur la dernière couche
    de convolution d'EfficientNet B0.
    Retourne l'image superposée encodée en base64.
    """
    import numpy as np
    import cv2

    img_t = tf(image).unsqueeze(0)
    img_t.requires_grad_(True)

    # Stocker les activations et gradients
    activations = []
    gradients   = []

    def forward_hook(module, input, output):
        activations.append(output.detach())

    def backward_hook(module, grad_input, grad_output):
        gradients.append(grad_output[0].detach())

    # Hook sur la dernière couche de convolution (features[-1])
    target_layer = eff_model.features[-1]
    fh = target_layer.register_forward_hook(forward_hook)
    bh = target_layer.register_full_backward_hook(backward_hook)

    # Forward pass
    eff_model.zero_grad()
    logits = eff_model(img_t)
    
    # Backprop sur la classe prédite
    pred_class = int(torch.argmax(logits))
    logits[0, pred_class].backward()

    # Récupérer activations et gradients
    act = activations[0].squeeze(0)   # (C, H, W)
    grad = gradients[0].squeeze(0)    # (C, H, W)
    
    # Calculer les poids : moyenne globale des gradients par canal
    weights = torch.mean(grad, dim=[1, 2])  # (C,)
    
    # Calculer Grad-CAM
    cam = torch.zeros(act.shape[1], act.shape[2])
    for i, w in enumerate(weights):
        cam += w * act[i]
    cam = torch.clamp(cam, min=0)

    # Normaliser
    cam = cam.numpy()
    if cam.max() > 0:
        cam = cam / cam.max()

    # Redimensionner à la taille de l'image originale
    orig_w, orig_h = image.size
    cam_resized = cv2.resize(cam, (orig_w, orig_h))

    # Appliquer colormap jet
    cam_uint8  = np.uint8(255 * cam_resized)
    heatmap    = cv2.applyColorMap(cam_uint8, cv2.COLORMAP_JET)
    heatmap_rgb = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)

    # Superposer sur l'image originale
    orig_np = np.array(image.convert("RGB"))
    superimposed = cv2.addWeighted(orig_np, 0.55, heatmap_rgb, 0.45, 0)

    # Encoder en base64
    result_img = Image.fromarray(superimposed)
    buf = io.BytesIO()
    result_img.save(buf, format="JPEG", quality=90)
    gradcam_b64 = base64.b64encode(buf.getvalue()).decode()

    fh.remove()
    bh.remove()

    return f"data:image/jpeg;base64,{gradcam_b64}"

    # Encoder en base64
    result_img = Image.fromarray(superimposed)
    buf = io.BytesIO()
    result_img.save(buf, format="JPEG", quality=90)
    gradcam_b64 = base64.b64encode(buf.getvalue()).decode()

    fh.remove()
    bh.remove()

    return f"data:image/jpeg;base64,{gradcam_b64}"

def run_yolo(image: Image.Image):
    results  = yolo_model(image, verbose=False)[0]
    boxes    = results.boxes
    img_draw = image.copy()
    draw     = ImageDraw.Draw(img_draw)
    detections = []
    if boxes is not None and len(boxes) > 0:
        for box in boxes:
            cls_id = int(box.cls[0])
            conf   = float(box.conf[0]) * 100
            label  = yolo_model.names[cls_id]
            x1,y1,x2,y2 = [int(v) for v in box.xyxy[0]]
            color  = YOLO_COLORS[cls_id % len(YOLO_COLORS)]
            draw.rectangle([x1,y1,x2,y2], outline=color, width=3)
            text = f"{label} {conf:.0f}%"
            draw.rectangle([x1,y1-22, x1+len(text)*8+6, y1], fill=color)
            draw.text((x1+3, y1-20), text, fill="white")
            detections.append({"label": label, "conf": round(conf,1),
                                "color": f"rgb({color[0]},{color[1]},{color[2]})"})
    buf = io.BytesIO()
    img_draw.save(buf, format="JPEG", quality=90)
    img_b64      = base64.b64encode(buf.getvalue()).decode()
    # YOLO localise les zones anatomiques (pas les fractures directement)
    has_detections = len(detections) > 0
    return detections, has_detections, img_b64

# ══════════════════════════════════════════════════════════════════════════════
# SCHÉMAS PYDANTIC
# ══════════════════════════════════════════════════════════════════════════════
class RegisterRequest(BaseModel):
    full_name:  str
    email:      EmailStr
    password:   str
    phone:      Optional[str] = None
    speciality: Optional[str] = None
    address:    Optional[str] = None
    rpps:       Optional[str] = None

class LoginRequest(BaseModel):
    email:    EmailStr
    password: str

class ProfileUpdate(BaseModel):
    full_name:  Optional[str] = None
    phone:      Optional[str] = None
    speciality: Optional[str] = None
    address:    Optional[str] = None
    rpps:       Optional[str] = None
    photo:      Optional[str] = None

class PasswordChange(BaseModel):
    current_password: str
    new_password:     str

class PatientCreate(BaseModel):
    first_name:     str
    last_name:      str
    date_naissance: Optional[str] = None   # "YYYY-MM-DD"
    sexe:           Optional[str] = None
    telephone:      Optional[str] = None
    adresse:        Optional[str] = None
    antecedents:    Optional[str] = None

class PatientUpdate(BaseModel):
    first_name:     Optional[str] = None
    last_name:      Optional[str] = None
    date_naissance: Optional[str] = None
    sexe:           Optional[str] = None
    telephone:      Optional[str] = None
    adresse:        Optional[str] = None
    antecedents:    Optional[str] = None

class ExamenCreate(BaseModel):
    patient_id:   int
    partie_corps: Optional[str] = None
    date_examen:  Optional[str] = None     # "YYYY-MM-DD"
    urgent:       Optional[bool] = False

class ValidationCreate(BaseModel):
    decision:        str                   # confirme | corrige | rejete
    fracture_finale: Optional[bool] = None
    type_fracture:   Optional[str]  = None
    localisation:    Optional[str]  = None
    observations:    Optional[str]  = None
    include_recommendations: Optional[bool] = False

# ══════════════════════════════════════════════════════════════════════════════
# AUTH
# ══════════════════════════════════════════════════════════════════════════════
@app.post("/api/auth/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email déjà utilisé")
    names      = data.full_name.split(" ", 1)
    first_name = names[0]
    last_name  = names[1] if len(names) > 1 else ""
    user = User(
        username=data.email.split("@")[0],
        email=data.email,
        password_hash=hash_password(data.password),
        first_name=first_name, last_name=last_name,
        phone=data.phone, speciality=data.speciality,
        address=data.address, rpps=data.rpps,
    )
    db.add(user); db.commit(); db.refresh(user)
    token = create_access_token({"sub": str(user.id), "email": user.email})
    return {"token": token, "user": _user_dict(user)}

@app.post("/api/auth/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Email ou mot de passe incorrect")
    user.last_login = datetime.utcnow(); db.commit()
    token = create_access_token({"sub": str(user.id), "email": user.email})
    log_action(db, user.id, "login", {"email": user.email})
    return {"token": token, "user": _user_dict(user)}

def _user_dict(u: User):
    return {"id": u.id, "email": u.email,
            "first_name": u.first_name, "last_name": u.last_name,
            "phone": u.phone, "speciality": u.speciality,
            "address": u.address, "rpps": u.rpps, "photo": u.photo,
            "role": u.role}

# ── Get User Info ─────────────────────────────────────────────────────────────
@app.get("/api/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u: raise HTTPException(404, "Utilisateur non trouvé")
    return _user_dict(u)

# ── Profil ────────────────────────────────────────────────────────────────────
@app.get("/api/profile/{user_id}")
def get_profile(user_id: int, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u: raise HTTPException(404, "Utilisateur non trouvé")
    return {"id": u.id, "full_name": f"{u.first_name} {u.last_name}".strip(),
            "email": u.email, "phone": u.phone, "speciality": u.speciality,
            "address": u.address, "rpps": u.rpps, "photo": u.photo}

@app.put("/api/profile/{user_id}")
def update_profile(user_id: int, data: ProfileUpdate, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u: raise HTTPException(404, "Utilisateur non trouvé")
    
    print(f"🔄 Mise à jour profil user {user_id}")
    
    if data.full_name:
        n = data.full_name.strip().split(" ", 1)
        u.first_name = n[0]; u.last_name = n[1] if len(n) > 1 else ""
        print(f"  ✅ Nom: {u.first_name} {u.last_name}")
    
    for field in ("phone","speciality","address","rpps","photo"):
        v = getattr(data, field)
        if v is not None: 
            setattr(u, field, v)
            if field == "photo":
                print(f"  ✅ Photo: {len(v) if v else 0} caractères")
            else:
                print(f"  ✅ {field}: {v}")
    
    db.commit(); db.refresh(u)
    
    print(f"  ✅ Profil sauvegardé dans la DB")
    
    return {"message": "Profil mis à jour", "user": _user_dict(u)}

@app.put("/api/profile/{user_id}/password")
def change_password(user_id: int, data: PasswordChange, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u: raise HTTPException(404, "Utilisateur non trouvé")
    if not verify_password(data.current_password, u.password_hash):
        raise HTTPException(401, "Mot de passe actuel incorrect")
    u.password_hash = hash_password(data.new_password); db.commit()
    return {"message": "Mot de passe changé"}

# ══════════════════════════════════════════════════════════════════════════════
# ROUTE ANALYSE DIRECTE (dashboard existant)
# ══════════════════════════════════════════════════════════════════════════════
@app.post("/api/analyze")
async def api_analyze(file: UploadFile = File(...)):
    contents = await file.read()
    image    = Image.open(io.BytesIO(contents)).convert("RGB")

    fractured_eff, conf_eff, p_frac, p_norm = run_efficientnet(image)
    detections, has_fracture_yolo, img_yolo_b64 = run_yolo(image)
    img_orig_b64 = base64.b64encode(contents).decode()

    return {
        "diagnosis":  "Fracture détectée" if fractured_eff else "Aucune fracture",
        "confidence": round(conf_eff, 1),
        "fractured":  fractured_eff,
        "efficientnet": {
            "prediction":    "Fracture" if fractured_eff else "Normal",
            "confidence":    round(conf_eff, 1),
            "prob_fracture": round(p_frac, 1),
            "prob_normal":   round(p_norm, 1),
        },
        "yolo": {
            "detections":  len(detections),
            "has_fracture": has_fracture_yolo,
            "zones": [{"label": d["label"], "confidence": round(d["conf"], 1),
                       "color": d["color"]} for d in detections],
        },
        "images": {
            "original":  f"data:image/jpeg;base64,{img_orig_b64}",
            "annotated": f"data:image/jpeg;base64,{img_yolo_b64}",
        },
        "agreement": fractured_eff == has_fracture_yolo,
    }

# ══════════════════════════════════════════════════════════════════════════════
# PATIENTS
# ══════════════════════════════════════════════════════════════════════════════
@app.post("/api/patients")
def create_patient(data: PatientCreate, doctor_id: int, db: Session = Depends(get_db)):
    dob = date.fromisoformat(data.date_naissance) if data.date_naissance else None
    p = Patient(doctor_id=doctor_id, first_name=data.first_name,
                last_name=data.last_name, date_naissance=dob,
                sexe=data.sexe, telephone=data.telephone,
                adresse=data.adresse, antecedents=data.antecedents)
    db.add(p); db.commit(); db.refresh(p)
    return _patient_dict(p)

@app.get("/api/patients")
def list_patients(doctor_id: int, db: Session = Depends(get_db)):
    patients = db.query(Patient).filter(Patient.doctor_id == doctor_id).all()
    result = []
    for p in patients:
        d = _patient_dict(p)
        d["nb_examens"] = len(p.examens)
        result.append(d)
    return result

@app.get("/api/patients/{patient_id}")
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise HTTPException(404, "Patient non trouvé")
    d = _patient_dict(p)
    d["examens"] = [_examen_summary(e) for e in p.examens]
    return d

@app.put("/api/patients/{patient_id}")
def update_patient(patient_id: int, data: PatientUpdate, db: Session = Depends(get_db)):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise HTTPException(404, "Patient non trouvé")
    for field in ("first_name","last_name","sexe","telephone","adresse","antecedents"):
        v = getattr(data, field)
        if v is not None: setattr(p, field, v)
    if data.date_naissance:
        p.date_naissance = date.fromisoformat(data.date_naissance)
    db.commit(); db.refresh(p)
    return _patient_dict(p)

@app.delete("/api/patients/{patient_id}")
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise HTTPException(404, "Patient non trouvé")
    db.delete(p); db.commit()
    return {"message": "Patient supprimé"}

def _patient_dict(p: Patient):
    return {
        "id": p.id, "doctor_id": p.doctor_id,
        "first_name": p.first_name, "last_name": p.last_name,
        "full_name": f"{p.first_name} {p.last_name}",
        "date_naissance": str(p.date_naissance) if p.date_naissance else None,
        "sexe": p.sexe, "telephone": p.telephone,
        "adresse": p.adresse, "antecedents": p.antecedents,
        "created_at": str(p.created_at),
    }

# ══════════════════════════════════════════════════════════════════════════════
# EXAMENS
# ══════════════════════════════════════════════════════════════════════════════
@app.post("/api/examens")
def create_examen(data: ExamenCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == data.patient_id).first()
    if not patient: raise HTTPException(404, "Patient non trouvé")
    d = date.fromisoformat(data.date_examen) if data.date_examen else date.today()
    e = Examen(patient_id=data.patient_id, doctor_id=patient.doctor_id,
               partie_corps=data.partie_corps, date_examen=d,
               urgent=data.urgent, statut="en_attente")
    db.add(e); db.commit(); db.refresh(e)
    return _examen_dict(e)

@app.get("/api/examens")
def list_examens(doctor_id: int, db: Session = Depends(get_db)):
    examens = db.query(Examen).filter(Examen.doctor_id == doctor_id)\
                .order_by(Examen.created_at.desc()).all()
    return [_examen_summary(e) for e in examens]

@app.get("/api/examens/{examen_id}")
def get_examen(examen_id: int, db: Session = Depends(get_db)):
    e = db.query(Examen).filter(Examen.id == examen_id).first()
    if not e: raise HTTPException(404, "Examen non trouvé")
    return _examen_dict(e)

@app.delete("/api/examens/{examen_id}")
def delete_examen(examen_id: int, db: Session = Depends(get_db)):
    e = db.query(Examen).filter(Examen.id == examen_id).first()
    if not e: raise HTTPException(404, "Examen non trouvé")
    db.delete(e); db.commit()
    return {"message": "Examen supprimé"}

def _examen_summary(e: Examen):
    return {
        "id": e.id, "patient_id": e.patient_id,
        "patient_name": f"{e.patient.first_name} {e.patient.last_name}" if e.patient else "",
        "partie_corps": e.partie_corps, "date_examen": str(e.date_examen),
        "urgent": e.urgent, "statut": e.statut,
        "has_ai_result": e.ai_result is not None,
        "has_validation": e.validation is not None,
        "created_at": str(e.created_at),
    }

def _examen_dict(e: Examen):
    d = _examen_summary(e)
    d["image_originale"] = e.image_originale
    d["image_annotee"]   = e.image_annotee
    d["image_gradcam"]   = e.image_gradcam
    if e.ai_result:
        d["ai_result"] = _ai_dict(e.ai_result)
    if e.validation:
        d["validation"] = _val_dict(e.validation)
    return d

# ══════════════════════════════════════════════════════════════════════════════
# ANALYSE IA
# ══════════════════════════════════════════════════════════════════════════════
@app.post("/api/examens/{examen_id}/analyze")
async def analyze_examen(examen_id: int, file: UploadFile = File(...),
                         db: Session = Depends(get_db)):
    e = db.query(Examen).filter(Examen.id == examen_id).first()
    if not e: raise HTTPException(404, "Examen non trouvé")

    # Lire image
    contents = await file.read()
    image    = Image.open(io.BytesIO(contents)).convert("RGB")

    # Stocker image originale
    img_orig_b64  = base64.b64encode(contents).decode()
    e.image_originale = f"data:image/jpeg;base64,{img_orig_b64}"
    e.statut          = "en_analyse"
    db.commit()

    # ── Vérification : est-ce bien une radiographie ? ─────────────────────
    if not is_xray_image(image):
        e.statut = "en_attente"
        db.commit()
        raise HTTPException(400, "Image non valide : veuillez importer une radiographie osseuse (image en niveaux de gris). Les photos en couleur ne sont pas acceptées.")

    # EfficientNet
    fractured_eff, conf_eff, p_frac, p_norm = run_efficientnet(image)

    # Grad-CAM
    try:
        gradcam_b64 = run_gradcam(image)
    except Exception as ex:
        print(f"⚠️ Grad-CAM erreur: {ex}")
        gradcam_b64 = e.image_originale  # fallback image originale

    # YOLO
    detections, has_yolo_detections, img_yolo_b64 = run_yolo(image)
    e.image_annotee  = f"data:image/jpeg;base64,{img_yolo_b64}"
    e.image_gradcam  = gradcam_b64

    # Accord simplifié : EfficientNet et YOLO travaillent ensemble
    # - Si fracture + zones détectées = Accord
    # - Si normal + aucune zone = Accord
    # - Sinon = Perturbation
    accord = (fractured_eff and has_yolo_detections) or (not fractured_eff and not has_yolo_detections)

    # Supprimer ancien résultat si re-analyse
    if e.ai_result:
        db.delete(e.ai_result); db.commit()

    ai = AIResult(
        examen_id=examen_id,
        eff_prediction="Fracture" if fractured_eff else "Normal",
        eff_confidence=round(conf_eff, 1),
        eff_prob_fracture=round(p_frac, 1),
        eff_prob_normal=round(p_norm, 1),
        yolo_nb_detections=len(detections),
        yolo_has_fracture=has_yolo_detections,
        yolo_detections_json=json.dumps(detections),
        accord=accord,
    )
    db.add(ai)
    e.statut = "en_validation"
    db.commit(); db.refresh(ai)

    # ── RAG : Obtenir recommandations médicales ───────────────────────────
    rag_recommendations = None
    if fractured_eff:  # Seulement si fracture détectée
        try:
            # Extraire le type de fracture des détections YOLO
            fracture_types = [d.get('label', '') for d in detections if d.get('label')]
            fracture_type = ", ".join(fracture_types) if fracture_types else None
            
            # Obtenir les recommandations RAG
            rag_recommendations = rag_service.get_treatment_recommendation(
                partie_corps=e.partie_corps or "membre",
                fracture_type=fracture_type
            )
        except Exception as ex:
            print(f"⚠️ Erreur RAG: {ex}")
            rag_recommendations = None

    return {
        "examen_id": examen_id,
        "accord": accord,
        "efficientnet": {
            "prediction": ai.eff_prediction,
            "confidence": ai.eff_confidence,
            "prob_fracture": ai.eff_prob_fracture,
            "prob_normal": ai.eff_prob_normal,
        },
        "yolo": {
            "nb_detections": ai.yolo_nb_detections,
            "has_fracture": ai.yolo_has_fracture,
            "detections": detections,
        },
        "images": {
            "originale": e.image_originale,
            "annotee":   e.image_annotee,
            "gradcam":   gradcam_b64,
        },
        "rag": {
            "recommendations": rag_recommendations
        },
        "statut": e.statut,
    }

def _ai_dict(ai: AIResult):
    return {
        "eff_prediction": ai.eff_prediction,
        "eff_confidence": ai.eff_confidence,
        "eff_prob_fracture": ai.eff_prob_fracture,
        "eff_prob_normal": ai.eff_prob_normal,
        "yolo_nb_detections": ai.yolo_nb_detections,
        "yolo_has_fracture": ai.yolo_has_fracture,
        "yolo_detections": json.loads(ai.yolo_detections_json) if ai.yolo_detections_json else [],
        "accord": ai.accord,
        "created_at": str(ai.created_at),
    }

# ══════════════════════════════════════════════════════════════════════════════
# VALIDATION MÉDECIN
# ══════════════════════════════════════════════════════════════════════════════
@app.post("/api/examens/{examen_id}/validate")
def validate_examen(examen_id: int, data: ValidationCreate, db: Session = Depends(get_db)):
    e = db.query(Examen).filter(Examen.id == examen_id).first()
    if not e: raise HTTPException(404, "Examen non trouvé")
    if not e.ai_result: raise HTTPException(400, "Aucune analyse IA disponible")

    # Supprimer ancienne validation si re-validation
    if e.validation:
        db.delete(e.validation); db.commit()

    v = Validation(
        examen_id=examen_id,
        decision=data.decision,
        fracture_finale=data.fracture_finale,
        type_fracture=data.type_fracture,
        localisation=data.localisation,
        observations=data.observations,
    )
    db.add(v)
    e.statut = "valide" if data.decision != "rejete" else "rejete"
    
    # Stocker les recommandations RAG si demandé
    if data.include_recommendations:
        # Récupérer les recommandations depuis le RAG
        try:
            fracture_types = []
            if e.ai_result.yolo_detections_json:
                yolo_dets = json.loads(e.ai_result.yolo_detections_json)
                fracture_types = [d.get('label', '') for d in yolo_dets if d.get('label')]
            
            fracture_type = ", ".join(fracture_types) if fracture_types else None
            recommendations = rag_service.get_treatment_recommendation(
                partie_corps=e.partie_corps or "membre",
                fracture_type=fracture_type
            )
            # Sauvegarder dans les observations si pas déjà présent
            if recommendations and "RECOMMANDATIONS BASÉES SUR LA LITTÉRATURE MÉDICALE" not in (data.observations or ""):
                separator = "\n\n" if data.observations else ""
                v.observations = (data.observations or "") + separator + "=== RECOMMANDATIONS ===" + "\n" + recommendations
        except Exception as ex:
            print(f"⚠️ Erreur récupération RAG pour validation: {ex}")
    
    db.commit(); db.refresh(v)
    return {"message": "Validation enregistrée", "validation": _val_dict(v), "statut": e.statut}

def _val_dict(v: Validation):
    return {
        "decision": v.decision,
        "fracture_finale": v.fracture_finale,
        "type_fracture": v.type_fracture,
        "localisation": v.localisation,
        "observations": v.observations,
        "validated_at": str(v.validated_at),
    }

# ══════════════════════════════════════════════════════════════════════════════
# RAPPORT PDF
# ══════════════════════════════════════════════════════════════════════════════
@app.get("/api/examens/{examen_id}/rapport")
def generate_rapport(examen_id: int, db: Session = Depends(get_db)):
    try:
        e = db.query(Examen).filter(Examen.id == examen_id).first()
        if not e:        
            raise HTTPException(404, "Examen non trouvé")
        if not e.ai_result:   
            raise HTTPException(400, "Aucune analyse IA pour cet examen")
        if not e.validation:  
            raise HTTPException(400, "Examen non encore validé par le médecin")

        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        import base64 as b64mod
        from reportlab.platypus import Image as RLImage

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                leftMargin=1.5*cm, rightMargin=1.5*cm,
                                topMargin=1.5*cm, bottomMargin=1.5*cm)

        # Couleurs professionnelles
        BLUE_DARK  = colors.HexColor("#0f172a")  # Bleu très foncé pour titres
        BLUE  = colors.HexColor("#3b82f6")        # Bleu principal
        BLUE_LIGHT = colors.HexColor("#eff6ff")   # Bleu très clair pour fond
        GRAY_BG  = colors.HexColor("#f8fafc")     # Gris très clair pour fond
        GRAY_BORDER = colors.HexColor("#e2e8f0")  # Gris pour bordures
        GREEN = colors.HexColor("#10b981")
        RED   = colors.HexColor("#ef4444")
        ORANGE= colors.HexColor("#f59e0b")
        TEXT_DARK = colors.HexColor("#1e293b")    # Texte foncé
        TEXT_LIGHT = colors.HexColor("#64748b")   # Texte clair
        W     = A4[0]

        styles = getSampleStyleSheet()
        def st(name, **kw):
            return ParagraphStyle(name, **kw)

        # Styles modernes et lisibles
        S_TITLE  = st("T",  fontSize=20, fontName="Helvetica-Bold", textColor=BLUE_DARK, alignment=TA_CENTER, spaceAfter=8)
        S_SUBTITLE = st("ST", fontSize=10, fontName="Helvetica", textColor=TEXT_LIGHT, alignment=TA_CENTER)
        S_H2     = st("H2", fontSize=13, fontName="Helvetica-Bold", textColor=BLUE, spaceAfter=8, spaceBefore=12, borderPadding=4)
        S_BODY   = st("B",  fontSize=10, fontName="Helvetica", spaceAfter=4, leading=15, textColor=TEXT_DARK)
        S_SMALL  = st("S",  fontSize=9,  fontName="Helvetica", textColor=TEXT_LIGHT)
        S_CENTER = st("C",  fontSize=10, fontName="Helvetica", alignment=TA_CENTER)
        S_LABEL  = st("L",  fontSize=9, fontName="Helvetica-Bold", textColor=BLUE_DARK)

        story = []

        # ── En-tête moderne ────────────────────────────────────────────────────
        story.append(Paragraph("RAPPORT D'ANALYSE RADIOLOGIQUE", S_TITLE))
        story.append(Paragraph("FractureAI - Système d'Aide au Diagnostic", S_SUBTITLE))
        story.append(HRFlowable(width="100%", thickness=2, color=BLUE, spaceAfter=20))

        # ── Section infos (style simple et lisible) ──────────────────────────────
        story.append(Paragraph("INFORMATIONS GÉNÉRALES", S_H2))
        
        patient = e.patient
        doctor  = e.doctor
        
        info_data = [
            ["PATIENT", f"{patient.first_name} {patient.last_name}", 
             "MÉDECIN", f"Dr. {doctor.first_name} {doctor.last_name}"],
            ["Date naissance", str(patient.date_naissance) if patient.date_naissance else "—",
             "Spécialité", doctor.speciality or "—"],
            ["Sexe", patient.sexe or "—",
             "RPPS", doctor.rpps or "—"],
            ["", "", "", ""],
            ["EXAMEN", e.partie_corps or "—",
             "Date", str(e.date_examen)],
            ["Urgence", "Oui ⚠️" if e.urgent else "Non", "", ""],
        ]
        
        tbl = Table(info_data, colWidths=[3.5*cm, 5*cm, 3.5*cm, 5*cm])
        tbl.setStyle(TableStyle([
            # En-têtes
            ("BACKGROUND", (0,0), (0,0), BLUE_LIGHT),
            ("BACKGROUND", (2,0), (2,0), BLUE_LIGHT),
            ("BACKGROUND", (0,4), (0,4), BLUE_LIGHT),
            ("FONTNAME", (0,0), (0,0), "Helvetica-Bold"),
            ("FONTNAME", (2,0), (2,0), "Helvetica-Bold"),
            ("FONTNAME", (0,4), (0,4), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 9),
            ("TEXTCOLOR", (0,0), (-1,-1), TEXT_DARK),
            ("ALIGN", (0,0), (0,-1), "LEFT"),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("LEFTPADDING", (0,0), (-1,-1), 10),
            ("RIGHTPADDING", (0,0), (-1,-1), 10),
            ("TOPPADDING", (0,0), (-1,-1), 7),
            ("BOTTOMPADDING", (0,0), (-1,-1), 7),
            ("LINEBELOW", (0,0), (-1,-2), 0.5, GRAY_BORDER),
            ("BOX", (0,0), (-1,-1), 1, GRAY_BORDER),
        ]))
        story += [tbl, Spacer(1, 0.5*cm)]

        # ── Résultat du diagnostic (langage médical simple) ───────────────────────
        story.append(Paragraph("RÉSULTAT DU DIAGNOSTIC", S_H2))
        ai = e.ai_result
        yolo_dets = json.loads(ai.yolo_detections_json) if ai.yolo_detections_json else []
        
        # Diagnostic simple et clair
        diagnostic = "FRACTURE DÉTECTÉE" if ai.eff_prediction == "Fracture" else "AUCUNE FRACTURE DÉTECTÉE"
        diagnostic_color = RED if ai.eff_prediction == "Fracture" else GREEN
        
        # Zones anatomiques (sans jargon technique)
        zones_txt = ", ".join(d["label"] for d in yolo_dets) if yolo_dets else "Non localisée"
        
        diag_data = [
            ["Diagnostic radiologique", diagnostic],
            ["Niveau de certitude", f"{ai.eff_confidence}%"],
        ]
        
        if ai.eff_prediction == "Fracture" and zones_txt != "Non localisée":
            diag_data.append(["Zone(s) concernée(s)", zones_txt])
        
        diag_tbl = Table(diag_data, colWidths=[5*cm, 13*cm])
        diag_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (0,-1), BLUE_LIGHT),
            ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 10),
            ("TEXTCOLOR", (0,0), (-1,-1), TEXT_DARK),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("LEFTPADDING", (0,0), (-1,-1), 12),
            ("RIGHTPADDING", (0,0), (-1,-1), 12),
            ("TOPPADDING", (0,0), (-1,-1), 10),
            ("BOTTOMPADDING", (0,0), (-1,-1), 10),
            ("LINEBELOW", (0,0), (-1,-2), 0.5, GRAY_BORDER),
            ("BOX", (0,0), (-1,-1), 1, GRAY_BORDER),
        ]))
        story += [diag_tbl, Spacer(1, 0.5*cm)]

        # ── Validation et décision médicale ───────────────────────────────────────
        story.append(Paragraph("AVIS MÉDICAL", S_H2))
        val = e.validation
        dec_labels = {
            "confirme": "Diagnostic confirmé par le radiologue", 
            "corrige": "Diagnostic corrigé par le radiologue", 
            "rejete": "Diagnostic infirmé par le radiologue"
        }
        dec_label = dec_labels.get(val.decision, val.decision)

        val_data = [
            ["Avis du radiologue", dec_label],
            ["Conclusion", "Fracture confirmée" if val.fracture_finale else "Pas de fracture"],
        ]
        
        if val.fracture_finale:
            if val.type_fracture:
                val_data.append(["Type de fracture", val.type_fracture])
            if val.localisation:
                val_data.append(["Localisation précise", val.localisation])
        
        val_data.append(["Date du rapport", str(val.validated_at)[:16]])
        
        val_tbl = Table(val_data, colWidths=[5*cm, 13*cm])
        val_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (0,-1), BLUE_LIGHT),
            ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 10),
            ("TEXTCOLOR", (0,0), (-1,-1), TEXT_DARK),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("LEFTPADDING", (0,0), (-1,-1), 12),
            ("RIGHTPADDING", (0,0), (-1,-1), 12),
            ("TOPPADDING", (0,0), (-1,-1), 10),
            ("BOTTOMPADDING", (0,0), (-1,-1), 10),
            ("LINEBELOW", (0,0), (-1,-2), 0.5, GRAY_BORDER),
            ("BOX", (0,0), (-1,-1), 1, GRAY_BORDER),
        ]))
        story += [val_tbl, Spacer(1, 0.4*cm)]

        # Observations médicales (nettoyage du formatage)
        if val.observations:
            story.append(Paragraph("OBSERVATIONS MÉDICALES", S_H2))
            
            # Nettoyer le formatage markdown et symboles
            obs_clean = val.observations
            obs_clean = obs_clean.replace("**", "")  # Enlever le gras markdown
            obs_clean = obs_clean.replace("■", "•")  # Remplacer carrés par puces
            obs_clean = obs_clean.replace("===", "")  # Enlever séparateurs
            obs_clean = obs_clean.replace("🏥", "")   # Enlever emojis
            obs_clean = obs_clean.replace("💊", "")
            obs_clean = obs_clean.replace("📅", "")
            obs_clean = obs_clean.replace("⚠️", "")
            obs_clean = obs_clean.replace("**•", "•")
            obs_clean = obs_clean.strip()
            
            obs_tbl = Table([[Paragraph(obs_clean, S_BODY)]],
                            colWidths=[18*cm])
            obs_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,-1), BLUE_LIGHT),
                ("LEFTPADDING", (0,0), (-1,-1), 12),
                ("RIGHTPADDING", (0,0), (-1,-1), 12),
                ("TOPPADDING", (0,0), (-1,-1), 12),
                ("BOTTOMPADDING", (0,0), (-1,-1), 12),
                ("BOX", (0,0), (-1,-1), 1, BLUE),
            ]))
            story += [obs_tbl, Spacer(1, 0.4*cm)]

        # ── Images radiologiques (noms simples) ───────────────────────────────────
        try:
            images_to_show = [
                ("Radiographie", e.image_originale),
                ("Analyse de la fracture", e.image_gradcam),
                ("Localisation des zones", e.image_annotee),
            ]
            available = [(lbl, b64) for lbl, b64 in images_to_show if b64]
            if available:
                story.append(Paragraph("IMAGES RADIOLOGIQUES", S_H2))
                for i in range(0, len(available), 2):
                    pair = available[i:i+2]
                    col_w = [9*cm, 9*cm] if len(pair) == 2 else [18*cm]
                    lbl_row = []
                    img_row = []
                    for label, b64str in pair:
                        raw = b64str.split(",")[1] if "," in b64str else b64str
                        img_data = b64mod.b64decode(raw)
                        img_buf = io.BytesIO(img_data)
                        w_img = 7.5*cm if len(pair) == 2 else 12*cm
                        rl_img = RLImage(img_buf, width=w_img, height=w_img, kind="proportional")
                        lbl_row.append(Paragraph(f"<b>{label}</b>", S_CENTER))
                        img_row.append(rl_img)
                    
                    tbl_lbl = Table([lbl_row], colWidths=col_w)
                    tbl_lbl.setStyle(TableStyle([
                        ("BACKGROUND", (0,0), (-1,-1), BLUE_LIGHT),
                        ("ALIGN", (0,0), (-1,-1), "CENTER"),
                        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                        ("TOPPADDING", (0,0), (-1,-1), 8),
                        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
                    ]))
                    
                    tbl_img = Table([img_row], colWidths=col_w)
                    tbl_img.setStyle(TableStyle([
                        ("ALIGN", (0,0), (-1,-1), "CENTER"),
                        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                        ("BOX", (0,0), (-1,-1), 1, GRAY_BORDER),
                        ("TOPPADDING", (0,0), (-1,-1), 10),
                        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
                    ]))
                    
                    story.append(tbl_lbl)
                    story.append(tbl_img)
                    story.append(Spacer(1, 0.4*cm))
        except Exception as img_err:
            print(f"Erreur images PDF: {img_err}")

        # ── Pied de page professionnel ─────────────────────────────────────────────
        story.append(HRFlowable(width="100%", thickness=1, color=GRAY_BORDER, spaceAfter=10))
        story.append(Paragraph(
            "Ce rapport médical a été établi par un système d'aide au diagnostic assisté par intelligence artificielle<br/>"
            "et validé par le Dr. " + f"{doctor.first_name} {doctor.last_name}, {doctor.speciality or 'Radiologue'}.<br/>"
            "Pour toute question concernant ce rapport, veuillez contacter votre médecin traitant.",
            st("foot", fontSize=8, textColor=TEXT_LIGHT, alignment=TA_CENTER, leading=12)
        ))

        doc.build(story)
        buf.seek(0)

        filename = f"rapport_examen_{examen_id}_{patient.last_name}.pdf"
        return StreamingResponse(
            buf,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "Content-Type": "application/pdf"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Erreur génération PDF: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(500, f"Erreur lors de la génération du rapport: {str(e)}")

# ── Certificat médical ─────────────────────────────────────────────────────────
@app.get("/api/examens/{examen_id}/certificat")
def generate_certificat(examen_id: int, nb_jours: int = 7, db: Session = Depends(get_db)):
    """Générer un certificat médical d'arrêt de travail"""
    try:
        e = db.query(Examen).filter(Examen.id == examen_id).first()
        if not e: raise HTTPException(404, "Examen non trouvé")
        if not e.validation: raise HTTPException(400, "Examen non validé")
        
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
        from datetime import datetime, timedelta
        
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)
        
        BLUE = colors.HexColor("#3b82f6")
        BLUE_LIGHT = colors.HexColor("#eff6ff")
        TEXT_DARK = colors.HexColor("#1e293b")
        GRAY_BORDER = colors.HexColor("#e2e8f0")
        
        def st(name, **kw):
            return ParagraphStyle(name, **kw)
        
        S_TITLE = st("T", fontSize=18, fontName="Helvetica-Bold", textColor=BLUE, alignment=TA_CENTER, spaceAfter=20)
        S_BODY = st("B", fontSize=11, fontName="Helvetica", spaceAfter=8, leading=16, textColor=TEXT_DARK, alignment=TA_JUSTIFY)
        S_BOLD = st("BLD", fontSize=11, fontName="Helvetica-Bold", textColor=TEXT_DARK, spaceAfter=4)
        S_FOOTER = st("F", fontSize=9, fontName="Helvetica", textColor=colors.HexColor("#64748b"), alignment=TA_CENTER)
        
        story = []
        patient = e.patient
        doctor = e.doctor
        date_today = datetime.now().strftime("%d/%m/%Y")
        date_fin = (datetime.now() + timedelta(days=nb_jours)).strftime("%d/%m/%Y")
        
        # En-tête
        story.append(Paragraph("CERTIFICAT MÉDICAL", S_TITLE))
        story.append(HRFlowable(width="100%", thickness=2, color=BLUE, spaceAfter=20))
        
        # Infos médecin
        story.append(Paragraph(f"<b>Dr. {doctor.first_name} {doctor.last_name}</b>", S_BOLD))
        story.append(Paragraph(f"{doctor.speciality or 'Médecin radiologue'}", S_BODY))
        if doctor.rpps:
            story.append(Paragraph(f"RPPS : {doctor.rpps}", S_BODY))
        if doctor.address:
            story.append(Paragraph(f"{doctor.address}", S_BODY))
        story.append(Spacer(1, 0.6*cm))
        
        # Date et lieu
        story.append(Paragraph(f"Fait le {date_today}", S_BODY))
        story.append(Spacer(1, 0.6*cm))
        
        # Corps du certificat
        story.append(Paragraph("Je soussigné(e), certifie avoir examiné :", S_BODY))
        story.append(Spacer(1, 0.3*cm))
        
        # Info patient
        patient_info = [
            ["Nom et Prénom", f"{patient.first_name} {patient.last_name}"],
            ["Date de naissance", str(patient.date_naissance) if patient.date_naissance else "—"],
        ]
        tbl = Table(patient_info, colWidths=[5*cm, 12*cm])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (0,-1), BLUE_LIGHT),
            ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 10),
            ("LEFTPADDING", (0,0), (-1,-1), 10),
            ("RIGHTPADDING", (0,0), (-1,-1), 10),
            ("TOPPADDING", (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
            ("BOX", (0,0), (-1,-1), 1, GRAY_BORDER),
            ("LINEBELOW", (0,0), (-1,-2), 0.5, GRAY_BORDER),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 0.6*cm))
        
        # Conclusion médicale
        story.append(Paragraph(
            f"À la suite de l'examen radiologique du <b>{e.date_examen}</b> concernant <b>{e.partie_corps or 'une zone anatomique'}</b>, "
            f"je certifie que le patient nécessite un suivi médical et un arrêt de travail.",
            S_BODY
        ))
        story.append(Spacer(1, 0.4*cm))
        
        # Période d'arrêt
        story.append(Paragraph(
            f"<b>Durée d'arrêt recommandée : {nb_jours} jour(s)</b><br/>"
            f"Du {date_today} au {date_fin}",
            S_BOLD
        ))
        story.append(Spacer(1, 0.6*cm))
        
        # Recommandations
        story.append(Paragraph(
            "Le patient doit suivre les recommandations médicales et se présenter aux consultations de contrôle prévues.",
            S_BODY
        ))
        story.append(Spacer(1, 1*cm))
        
        # Signature
        story.append(Paragraph("Signature du médecin :", S_BODY))
        story.append(Spacer(1, 1.5*cm))
        story.append(Paragraph(f"Dr. {doctor.first_name} {doctor.last_name}", S_BOLD))
        
        # Pied de page
        story.append(Spacer(1, 2*cm))
        story.append(HRFlowable(width="100%", thickness=0.5, color=GRAY_BORDER))
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph(
            "Ce certificat est établi à la demande du patient et ne peut être utilisé qu'à des fins médicales et administratives.",
            S_FOOTER
        ))
        
        doc.build(story)
        buf.seek(0)
        
        filename = f"certificat_medical_{patient.last_name}_{date_today.replace('/', '-')}.pdf"
        return StreamingResponse(
            buf,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "Content-Type": "application/pdf"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Erreur génération certificat: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(500, f"Erreur génération certificat: {str(e)}")

# ══════════════════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
# IMPORTANT: /stats doit être AVANT /{doctor_id} pour éviter le conflit de routes
@app.get("/api/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    try:
        from sqlalchemy import func
        from datetime import datetime, timedelta
        
        # Statistiques
        total_patients = db.query(func.count(Patient.id)).scalar() or 0
        total_examens = db.query(func.count(Examen.id)).scalar() or 0
        
        # Fractures traitées = examens validés avec fracture
        fractures_traitees = db.query(func.count(Validation.id))\
            .filter(Validation.fracture_finale == True).scalar() or 0
        
        # Rendez-vous = examens urgents en attente
        rendez_vous = db.query(func.count(Examen.id))\
            .filter(Examen.urgent == True, Examen.statut.in_(["en_attente", "en_analyse"])).scalar() or 0
        
        # Suivis = examens validés récents (30 derniers jours)
        date_30j = datetime.now() - timedelta(days=30)
        suivis = db.query(func.count(Examen.id))\
            .filter(Examen.statut == "valide", Examen.created_at >= date_30j).scalar() or 0
        
        # Patients récents (tous les patients)
        recent_patients_data = db.query(Patient)\
            .order_by(Patient.created_at.desc()).limit(10).all()
        
        recent_patients = []
        for p in recent_patients_data:
            last_exam = db.query(Examen).filter(Examen.patient_id == p.id)\
                .order_by(Examen.created_at.desc()).first()
            
            age = None
            if p.date_naissance:
                today_date = datetime.now().date()
                age = today_date.year - p.date_naissance.year - \
                      ((today_date.month, today_date.day) < (p.date_naissance.month, p.date_naissance.day))
            
            recent_patients.append({
                "id": p.id,
                "name": f"{p.first_name} {p.last_name}",
                "age": age if age else "—",
                "lastVisit": str(last_exam.date_examen) if last_exam else str(p.created_at.date()),
                "status": "En traitement" if last_exam and last_exam.statut == "valide" else "Consultation"
            })
        
        # Rendez-vous à venir (examens récents)
        upcoming_exams = db.query(Examen)\
            .order_by(Examen.date_examen.desc()).limit(5).all()
        
        upcoming_appointments = []
        for e in upcoming_exams:
            upcoming_appointments.append({
                "patient": f"{e.patient.first_name} {e.patient.last_name}" if e.patient else "—",
                "date": str(e.date_examen),
                "time": "09:00",
                "type": "Urgent" if e.urgent else "Consultation"
            })
        
        return {
            "stats": {
                "patientsInscrits":  total_patients,
                "fracturesTraitees": fractures_traitees,
                "rendezVous":        rendez_vous,
                "suivis":            suivis,
                "totalExamens":      total_examens,
                "enAttente":         db.query(func.count(Examen.id)).filter(Examen.statut.in_(["en_attente","en_validation"])).scalar() or 0,
                "valides":           db.query(func.count(Examen.id)).filter(Examen.statut == "valide").scalar() or 0,
                "anomaliesDetectees": db.query(func.count(AIResult.id)).filter(AIResult.eff_prediction == 'Fracture').scalar() or 0,
                "confirmes":         db.query(func.count(Validation.id)).filter(Validation.decision == "confirme").scalar() or 0,
                "corriges":          db.query(func.count(Validation.id)).filter(Validation.decision == "corrige").scalar() or 0,
                "rejetes":           db.query(func.count(Validation.id)).filter(Validation.decision == "rejete").scalar() or 0,
                "femmes":            db.query(func.count(Patient.id)).filter(Patient.sexe == "F").scalar() or 0,
                "hommes":            db.query(func.count(Patient.id)).filter(Patient.sexe == "M").scalar() or 0,
            },
            "recentPatients":       recent_patients,
            "upcomingAppointments": upcoming_appointments
        }
    except Exception as e:
        print(f"Erreur dashboard stats: {e}")
        import traceback
        traceback.print_exc()
        # Retourner des valeurs par défaut au lieu de crasher
        return {
            "stats": {
                "patientsInscrits": 0,
                "fracturesTraitees": 0,
                "rendezVous": 0,
                "suivis": 0
            },
            "recentPatients": [],
            "upcomingAppointments": []
        }

@app.get("/api/dashboard/{doctor_id}")
def dashboard(doctor_id: int, db: Session = Depends(get_db)):
    total_patients  = db.query(Patient).filter(Patient.doctor_id == doctor_id).count()
    total_examens   = db.query(Examen).filter(Examen.doctor_id == doctor_id).count()
    en_attente      = db.query(Examen).filter(Examen.doctor_id == doctor_id,
                                               Examen.statut == "en_attente").count()
    en_validation   = db.query(Examen).filter(Examen.doctor_id == doctor_id,
                                               Examen.statut == "en_validation").count()
    valides         = db.query(Examen).filter(Examen.doctor_id == doctor_id,
                                               Examen.statut == "valide").count()
    urgents         = db.query(Examen).filter(Examen.doctor_id == doctor_id,
                                               Examen.urgent == True,
                                               Examen.statut != "valide").count()

    # Fractures confirmées
    fractures = db.query(Validation).join(Examen)\
                   .filter(Examen.doctor_id == doctor_id,
                           Validation.fracture_finale == True).count()

    # 5 derniers examens
    derniers = db.query(Examen).filter(Examen.doctor_id == doctor_id)\
                 .order_by(Examen.created_at.desc()).limit(5).all()

    return {
        "stats": {
            "total_patients":  total_patients,
            "total_examens":   total_examens,
            "en_attente":      en_attente,
            "en_validation":   en_validation,
            "valides":         valides,
            "urgents":         urgents,
            "fractures_confirmees": fractures,
        },
        "derniers_examens": [_examen_summary(e) for e in derniers],
    }

# ══════════════════════════════════════════════════════════════════════════════
# HELPER LOG
# ══════════════════════════════════════════════════════════════════════════════
def log_action(db: Session, user_id: int, action: str, details: dict = None):
    try:
        log = ActivityLog(
            user_id=user_id,
            action=action,
            details=json.dumps(details or {})
        )
        db.add(log)
        db.commit()
    except Exception:
        pass  # Ne jamais bloquer sur un log

# ══════════════════════════════════════════════════════════════════════════════
# ROUTES ADMIN
# ══════════════════════════════════════════════════════════════════════════════

def _check_admin(user_id: int, db: Session):
    u = db.query(User).filter(User.id == user_id).first()
    if not u or u.role != "admin":
        raise HTTPException(403, "Accès refusé — réservé à l'administrateur")
    return u

# ── Dashboard admin ───────────────────────────────────────────────────────────
@app.get("/api/admin/dashboard")
def admin_dashboard(admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)

    total_medecins  = db.query(User).filter(User.role == "doctor").count()
    actifs          = db.query(User).filter(User.role == "doctor", User.is_active == True).count()
    inactifs        = total_medecins - actifs
    total_patients  = db.query(Patient).count()
    total_examens   = db.query(Examen).count()
    examens_valides = db.query(Examen).filter(Examen.statut == "valide").count()
    examens_attente = db.query(Examen).filter(Examen.statut.in_(["en_attente","en_validation"])).count()

    # Fractures confirmées
    fractures = db.query(AIResult).filter(AIResult.eff_prediction == 'Fracture').count()

    # Taux confirmation IA
    total_valid   = db.query(Validation).count()
    confirmations = db.query(Validation).filter(Validation.decision == "confirme").count()
    corrections   = db.query(Validation).filter(Validation.decision == "corrige").count()
    rejets        = db.query(Validation).filter(Validation.decision == "rejete").count()

    # 5 derniers logs
    derniers_logs = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(10).all()

    return {
        "stats": {
            "total_medecins":   total_medecins,
            "medecins_actifs":  actifs,
            "medecins_inactifs":inactifs,
            "total_patients":   total_patients,
            "total_examens":    total_examens,
            "examens_valides":  examens_valides,
            "examens_attente":  examens_attente,
            "fractures_detectees": fractures,
            "taux_confirmation": round((confirmations/total_valid*100) if total_valid > 0 else 0, 1),
            "taux_correction":   round((corrections/total_valid*100)   if total_valid > 0 else 0, 1),
            "taux_rejet":        round((rejets/total_valid*100)         if total_valid > 0 else 0, 1),
        },
        "derniers_logs": [_log_dict(l) for l in derniers_logs]
    }

# ── Liste des médecins ────────────────────────────────────────────────────────
@app.get("/api/admin/medecins")
def admin_list_medecins(admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)
    medecins = db.query(User).filter(User.role == "doctor")\
                 .order_by(User.created_at.desc()).all()
    return [_medecin_dict(m, db) for m in medecins]

@app.get("/api/admin/medecins/{medecin_id}")
def admin_get_medecin(medecin_id: int, admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)
    m = db.query(User).filter(User.id == medecin_id).first()
    if not m: raise HTTPException(404, "Médecin non trouvé")
    d = _medecin_dict(m, db)
    # Derniers examens du médecin
    d["derniers_examens"] = [_examen_summary(e) for e in
                             db.query(Examen).filter(Examen.doctor_id == medecin_id)
                             .order_by(Examen.created_at.desc()).limit(5).all()]
    return d

# ── Activer / Désactiver ──────────────────────────────────────────────────────
@app.put("/api/admin/medecins/{medecin_id}/toggle")
def admin_toggle_medecin(medecin_id: int, admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)
    m = db.query(User).filter(User.id == medecin_id).first()
    if not m: raise HTTPException(404, "Médecin non trouvé")
    m.is_active = not m.is_active
    db.commit()
    action = "activate_doctor" if m.is_active else "deactivate_doctor"
    log_action(db, admin_id, action, {"doctor_id": medecin_id, "email": m.email})
    return {"message": f"Compte {'activé' if m.is_active else 'désactivé'}", "is_active": m.is_active}

# ── Supprimer médecin ─────────────────────────────────────────────────────────
@app.delete("/api/admin/medecins/{medecin_id}")
def admin_delete_medecin(medecin_id: int, admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)
    m = db.query(User).filter(User.id == medecin_id).first()
    if not m: raise HTTPException(404, "Médecin non trouvé")
    log_action(db, admin_id, "delete_doctor", {"doctor_id": medecin_id, "email": m.email})
    db.delete(m); db.commit()
    return {"message": "Médecin supprimé"}

# ── Statistiques globales ─────────────────────────────────────────────────────
@app.get("/api/admin/stats")
def admin_stats(admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)

    # Types de fractures les plus fréquents (depuis yolo_detections_json)
    all_results = db.query(AIResult).all()
    fracture_counts = {}
    partie_counts   = {}

    for r in all_results:
        if r.yolo_detections_json:
            dets = json.loads(r.yolo_detections_json)
            for d in dets:
                label = d.get("label", "unknown")
                fracture_counts[label] = fracture_counts.get(label, 0) + 1

    # Parties du corps les plus analysées
    examens_all = db.query(Examen).all()
    for e in examens_all:
        partie = e.partie_corps or "Non précisé"
        partie_counts[partie] = partie_counts.get(partie, 0) + 1

    # Trier
    top_fractures = sorted(fracture_counts.items(), key=lambda x: x[1], reverse=True)[:7]
    top_parties   = sorted(partie_counts.items(),   key=lambda x: x[1], reverse=True)[:8]

    # Stats validations
    total_v   = db.query(Validation).count()
    confirmes = db.query(Validation).filter(Validation.decision == "confirme").count()
    corriges  = db.query(Validation).filter(Validation.decision == "corrige").count()
    rejetes   = db.query(Validation).filter(Validation.decision == "rejete").count()

    return {
        "top_fractures": [{"label": k, "count": v} for k, v in top_fractures],
        "top_parties":   [{"partie": k, "count": v} for k, v in top_parties],
        "validations": {
            "total":     total_v,
            "confirmes": confirmes,
            "corriges":  corriges,
            "rejetes":   rejetes,
        }
    }

# ── Journal d'activité ────────────────────────────────────────────────────────
@app.get("/api/admin/logs")
def admin_logs(admin_id: int, db: Session = Depends(get_db), limit: int = 50):
    _check_admin(admin_id, db)
    logs = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(limit).all()
    return [_log_dict(l) for l in logs]

@app.delete("/api/admin/logs/{log_id}")
def admin_delete_log(log_id: int, admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)
    log = db.query(ActivityLog).filter(ActivityLog.id == log_id).first()
    if not log: raise HTTPException(404, "Log non trouvé")
    db.delete(log); db.commit()
    return {"message": "Log supprimé"}

@app.delete("/api/admin/logs")
def admin_clear_logs(admin_id: int, db: Session = Depends(get_db)):
    _check_admin(admin_id, db)
    db.query(ActivityLog).delete(); db.commit()
    return {"message": "Journal vidé"}

# ── Helpers ───────────────────────────────────────────────────────────────────
def _medecin_dict(m: User, db: Session):
    nb_patients = db.query(Patient).filter(Patient.doctor_id == m.id).count()
    nb_examens  = db.query(Examen).filter(Examen.doctor_id == m.id).count()
    return {
        "id": m.id, "email": m.email,
        "first_name": m.first_name, "last_name": m.last_name,
        "full_name": f"{m.first_name} {m.last_name}".strip(),
        "phone": m.phone, "speciality": m.speciality,
        "rpps": m.rpps, "is_active": m.is_active,
        "role": m.role,
        "created_at": str(m.created_at),
        "last_login": str(m.last_login) if m.last_login else None,
        "nb_patients": nb_patients,
        "nb_examens":  nb_examens,
    }

def _log_dict(l: ActivityLog):
    return {
        "id": l.id,
        "user_id": l.user_id,
        "action": l.action,
        "details": json.loads(l.details) if l.details else {},
        "created_at": str(l.created_at),
    }

# ══════════════════════════════════════════════════════════════════════════════
# CHAT LLM — Inclure le router
# ══════════════════════════════════════════════════════════════════════════════
import app_chat
app.include_router(app_chat.router)

# ══════════════════════════════════════════════════════════════════════════════
# LANCEMENT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    init_db()
    print("\n" + "="*60)
    print("  🦴  FractureAI — API Complète")
    print("="*60)
    print("📍 http://localhost:8000")
    print("📖 Docs : http://localhost:8000/docs\n")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)

# ══════════════════════════════════════════════════════════════════════════════
# CHAT LLM — GEMINI
# ══════════════════════════════════════════════════════════════════════════════
from database import Conversation, Message
import gemini_service

# ── Schémas Pydantic ──────────────────────────────────────────────────────────
class ConversationCreate(BaseModel):
    patient_id: Optional[int] = None
    examen_id:  Optional[int] = None
    title:      Optional[str] = "Nouvelle conversation"

class MessageCreate(BaseModel):
    content: str
    images:  Optional[List[str]] = None  # Liste d'images base64

class ChatAnalyzeRequest(BaseModel):
    examen_id: int
    question:  Optional[str] = None

# ── CONVERSATIONS ─────────────────────────────────────────────────────────────
@app.post("/api/chat/conversations")
def create_conversation(data: ConversationCreate, user_id: int, db: Session = Depends(get_db)):
    """Créer une nouvelle conversation"""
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

@app.get("/api/chat/conversations")
def list_conversations(user_id: int, db: Session = Depends(get_db)):
    """Liste toutes les conversations d'un utilisateur"""
    convs = db.query(Conversation).filter(Conversation.user_id == user_id)\
              .order_by(Conversation.updated_at.desc()).all()
    return [_conversation_dict(c) for c in convs]

@app.get("/api/chat/conversations/{conversation_id}")
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Récupère une conversation avec tous ses messages"""
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(404, "Conversation non trouvée")
    
    result = _conversation_dict(conv)
    result["messages"] = [_message_dict(m) for m in conv.messages]
    return result

@app.delete("/api/chat/conversations/{conversation_id}")
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Supprimer une conversation"""
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(404, "Conversation non trouvée")
    db.delete(conv)
    db.commit()
    return {"message": "Conversation supprimée"}

# ── MESSAGES ──────────────────────────────────────────────────────────────────
@app.post("/api/chat/conversations/{conversation_id}/messages")
def send_message_to_conversation(
    conversation_id: int,
    data: MessageCreate,
    db: Session = Depends(get_db)
):
    """Envoyer un message dans une conversation et obtenir la réponse du LLM"""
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
    
    # Construire l'historique pour Gemini
    history = []
    for msg in conv.messages[:-1]:  # Exclure le dernier message qu'on vient d'ajouter
        images = json.loads(msg.images_json) if msg.images_json else []
        parts = []
        if images:
            parts.extend(images)
        parts.append(msg.content)
        
        history.append({
            "role": msg.role,
            "parts": parts
        })
    
    # Créer session chat avec historique
    chat = gemini_service.create_chat_session(history)
    
    # Envoyer le message
    try:
        response_text = gemini_service.send_message(chat, data.content, data.images)
    except Exception as e:
        db.rollback()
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
    
    # Mettre à jour le titre si c'est le premier message
    if len(conv.messages) == 2:  # user + assistant
        conv.title = data.content[:50] + ("..." if len(data.content) > 50 else "")
    
    db.commit()
    db.refresh(assistant_msg)
    
    return {
        "user_message": _message_dict(user_msg),
        "assistant_message": _message_dict(assistant_msg)
    }

# ── CHAT POST-ANALYSE ─────────────────────────────────────────────────────────
@app.post("/api/chat/analyze-context")
def chat_analyze_context(data: ChatAnalyzeRequest, user_id: int, db: Session = Depends(get_db)):
    """
    Démarrer une conversation avec le contexte d'une analyse existante
    Utilisé pour le bouton "Discuter avec l'assistant IA" après l'analyse
    """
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
    patient_info = None
    if examen.patient:
        patient_info = {
            "age": (datetime.now().year - examen.patient.date_naissance.year) if examen.patient.date_naissance else None,
            "sexe": examen.patient.sexe,
            "antecedents": examen.patient.antecedents
        }
    
    # Analyser avec Gemini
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
    
    # Créer une nouvelle conversation liée à l'examen
    conv = Conversation(
        user_id=user_id,
        patient_id=examen.patient_id,
        examen_id=examen.id,
        title=f"Analyse examen #{examen.id}"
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

# ── Helpers ───────────────────────────────────────────────────────────────────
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

def log_action(db: Session, user_id: int, action: str, details: dict):
    """Log une action utilisateur"""
    log = ActivityLog(user_id=user_id, action=action, details=json.dumps(details))
    db.add(log)
    db.commit()
