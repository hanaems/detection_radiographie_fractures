"""Gestion base de données PostgreSQL"""
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Float, Text, ForeignKey, Date, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import settings

Base = declarative_base()

# ══════════════════════════════════════════════════════════════════════════════
# TABLE USERS (médecins)
# ══════════════════════════════════════════════════════════════════════════════
class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(50), unique=True, nullable=False, index=True)
    email         = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name    = Column(String(50))
    last_name     = Column(String(50))
    phone         = Column(String(20))
    speciality    = Column(String(100))
    address       = Column(Text)
    rpps          = Column(String(50))
    photo         = Column(Text)
    role          = Column(String(20), default="doctor")
    is_active     = Column(Boolean, default=True)
    created_at    = Column(DateTime, default=datetime.utcnow)
    last_login    = Column(DateTime)

    patients  = relationship("Patient",  back_populates="doctor")
    examens   = relationship("Examen",   back_populates="doctor")
    logs      = relationship("ActivityLog", back_populates="user")

# ══════════════════════════════════════════════════════════════════════════════
# TABLE PATIENTS
# ══════════════════════════════════════════════════════════════════════════════
class Patient(Base):
    __tablename__ = "patients"

    id                = Column(Integer, primary_key=True, index=True)
    doctor_id         = Column(Integer, ForeignKey("users.id"), nullable=False)
    first_name        = Column(String(100), nullable=False)
    last_name         = Column(String(100), nullable=False)
    date_naissance    = Column(Date)
    sexe              = Column(String(10))   # M / F
    telephone         = Column(String(20))
    adresse           = Column(Text)
    antecedents       = Column(Text)
    created_at        = Column(DateTime, default=datetime.utcnow)

    doctor  = relationship("User",   back_populates="patients")
    examens = relationship("Examen", back_populates="patient", cascade="all, delete-orphan")

# ══════════════════════════════════════════════════════════════════════════════
# TABLE EXAMENS
# ══════════════════════════════════════════════════════════════════════════════
class Examen(Base):
    __tablename__ = "examens"

    id               = Column(Integer, primary_key=True, index=True)
    patient_id       = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id        = Column(Integer, ForeignKey("users.id"),    nullable=False)
    partie_corps     = Column(String(100))
    date_examen      = Column(Date, default=datetime.utcnow)
    urgent           = Column(Boolean, default=False)
    # statut : en_attente | en_analyse | analyse_terminee | en_validation | valide | rejete
    statut           = Column(String(30), default="en_attente")
    image_path       = Column(Text)       # chemin fichier
    image_originale  = Column(Text)       # base64
    image_annotee    = Column(Text)       # base64 avec bounding boxes YOLO
    image_gradcam    = Column(Text)       # base64 carte de chaleur Grad-CAM
    created_at       = Column(DateTime, default=datetime.utcnow)

    patient    = relationship("Patient",    back_populates="examens")
    doctor     = relationship("User",       back_populates="examens")
    ai_result  = relationship("AIResult",   back_populates="examen", uselist=False, cascade="all, delete-orphan")
    validation = relationship("Validation", back_populates="examen", uselist=False, cascade="all, delete-orphan")

# ══════════════════════════════════════════════════════════════════════════════
# TABLE RÉSULTATS IA
# ══════════════════════════════════════════════════════════════════════════════
class AIResult(Base):
    __tablename__ = "ai_results"

    id                   = Column(Integer, primary_key=True, index=True)
    examen_id            = Column(Integer, ForeignKey("examens.id"), nullable=False, unique=True)
    # EfficientNet
    eff_prediction       = Column(String(20))   # Fracture / Normal
    eff_confidence       = Column(Float)
    eff_prob_fracture    = Column(Float)
    eff_prob_normal      = Column(Float)
    # YOLO
    yolo_nb_detections   = Column(Integer, default=0)
    yolo_has_fracture    = Column(Boolean, default=False)
    yolo_detections_json = Column(Text)         # JSON liste détections
    # Accord
    accord               = Column(Boolean)      # True si les deux s'accordent
    created_at           = Column(DateTime, default=datetime.utcnow)

    examen = relationship("Examen", back_populates="ai_result")

# ══════════════════════════════════════════════════════════════════════════════
# TABLE VALIDATION MÉDECIN
# ══════════════════════════════════════════════════════════════════════════════
class Validation(Base):
    __tablename__ = "validations"

    id               = Column(Integer, primary_key=True, index=True)
    examen_id        = Column(Integer, ForeignKey("examens.id"), nullable=False, unique=True)
    # Décision : confirme | corrige | rejete
    decision         = Column(String(20), nullable=False)
    fracture_finale  = Column(Boolean)          # verdict final du médecin
    type_fracture    = Column(String(100))      # type corrigé/confirmé
    localisation     = Column(String(100))      # localisation corrigée
    observations     = Column(Text)             # notes du médecin
    validated_at     = Column(DateTime, default=datetime.utcnow)

    examen = relationship("Examen", back_populates="validation")

# ══════════════════════════════════════════════════════════════════════════════
# TABLE ACTIVITY LOGS
# ══════════════════════════════════════════════════════════════════════════════
class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    action     = Column(String(100), nullable=False)  # login, create_patient, analyze, validate...
    details    = Column(Text)                          # JSON details
    ip_address = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="logs")

# ══════════════════════════════════════════════════════════════════════════════
# CONNEXION
# ══════════════════════════════════════════════════════════════════════════════
engine = create_engine(settings.DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ Tables créées!")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ══════════════════════════════════════════════════════════════════════════════
# TABLE CONVERSATIONS (Chat LLM)
# ══════════════════════════════════════════════════════════════════════════════
class Conversation(Base):
    __tablename__ = "conversations"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False)
    patient_id  = Column(Integer, ForeignKey("patients.id"), nullable=True)  # Optionnel
    examen_id   = Column(Integer, ForeignKey("examens.id"), nullable=True)   # Optionnel (si contexte analyse)
    title       = Column(String(200), default="Nouvelle conversation")
    created_at  = Column(DateTime, default=datetime.utcnow)
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user     = relationship("User", backref="conversations")
    patient  = relationship("Patient", backref="conversations")
    examen   = relationship("Examen", backref="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")

# ══════════════════════════════════════════════════════════════════════════════
# TABLE MESSAGES (Messages du chat)
# ══════════════════════════════════════════════════════════════════════════════
class Message(Base):
    __tablename__ = "messages"

    id               = Column(Integer, primary_key=True, index=True)
    conversation_id  = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role             = Column(String(20), nullable=False)  # "user" | "assistant" | "system"
    content          = Column(Text, nullable=False)
    images_json      = Column(Text)  # JSON array des images base64 envoyées
    created_at       = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")
