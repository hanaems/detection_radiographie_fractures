"""
Service de correction d'images - Système de mémoire pour l'IA
"""
import os
import hashlib
from pathlib import Path
from PIL import Image
import io

CORRECTION_DIR = Path("correction_dataset")
FRACTURED_DIR = CORRECTION_DIR / "fractured"
NORMAL_DIR = CORRECTION_DIR / "normal"

# Créer dossiers si nécessaire
FRACTURED_DIR.mkdir(parents=True, exist_ok=True)
NORMAL_DIR.mkdir(parents=True, exist_ok=True)


def get_image_hash(image_bytes: bytes) -> str:
    """Calculer hash unique de l'image"""
    return hashlib.md5(image_bytes).hexdigest()


def check_correction_exists(image_bytes: bytes) -> dict:
    """
    Vérifier si image a déjà été corrigée
    
    Returns:
        {"found": True/False, "correction": "fractured"/"normal", "path": "..."}
    """
    img_hash = get_image_hash(image_bytes)
    
    # Chercher dans fractured/
    fractured_path = FRACTURED_DIR / f"{img_hash}.jpg"
    if fractured_path.exists():
        return {
            "found": True,
            "correction": "fractured",
            "path": str(fractured_path)
        }
    
    # Chercher dans normal/
    normal_path = NORMAL_DIR / f"{img_hash}.jpg"
    if normal_path.exists():
        return {
            "found": True,
            "correction": "normal",
            "path": str(normal_path)
        }
    
    return {"found": False, "correction": None, "path": None}


def save_correction(image_bytes: bytes, correction: str) -> str:
    """
    Sauvegarder image corrigée dans le dataset
    
    Args:
        image_bytes: Données de l'image
        correction: "fractured" ou "normal"
        
    Returns:
        Chemin du fichier sauvegardé
    """
    img_hash = get_image_hash(image_bytes)
    
    # Choisir le bon dossier
    if correction == "fractured":
        target_dir = FRACTURED_DIR
    elif correction == "normal":
        target_dir = NORMAL_DIR
    else:
        raise ValueError(f"Correction invalide: {correction}. Doit être 'fractured' ou 'normal'")
    
    # Sauvegarder l'image
    target_path = target_dir / f"{img_hash}.jpg"
    
    # Convertir bytes en image et sauvegarder
    image = Image.open(io.BytesIO(image_bytes))
    image.save(target_path, "JPEG", quality=95)
    
    return str(target_path)


def get_correction_stats() -> dict:
    """Obtenir statistiques des corrections"""
    fractured_count = len(list(FRACTURED_DIR.glob("*.jpg")))
    normal_count = len(list(NORMAL_DIR.glob("*.jpg")))
    
    return {
        "total": fractured_count + normal_count,
        "fractured": fractured_count,
        "normal": normal_count
    }
