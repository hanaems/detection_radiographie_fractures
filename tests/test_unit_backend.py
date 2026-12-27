"""
Tests unitaires légers pour la pipeline CI de FractureAI.
Ces tests valident l'authentification (bcrypt/JWT), le service de correction MD5
et la logique métier sans nécessiter les poids PyTorch/YOLO ni PostgreSQL.
"""
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image
import io

# S'assurer que la racine du projet est dans sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from auth import hash_password, verify_password, create_access_token, decode_token
import correction_service


def test_password_hashing_and_verification():
    plain = "FractureAI_Test_2026!"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_jwt_create_and_decode():
    payload = {"sub": "doctor@fractureai.ma", "role": "doctor"}
    token = create_access_token(payload)
    assert isinstance(token, str) and len(token) > 20

    decoded = decode_token(token)
    assert decoded is not None
    assert decoded["sub"] == "doctor@fractureai.ma"
    assert decoded["role"] == "doctor"
    assert "exp" in decoded


def test_jwt_invalid_token_returns_none():
    assert decode_token("invalid.jwt.token") is None


def test_correction_service_roundtrip(tmp_path, monkeypatch):
    # Isoler le dossier temporaire pour ne pas toucher correction_dataset/ réel
    frac_dir = tmp_path / "fractured"
    norm_dir = tmp_path / "normal"
    frac_dir.mkdir()
    norm_dir.mkdir()
    monkeypatch.setattr(correction_service, "CORRECTION_DIR", tmp_path)
    monkeypatch.setattr(correction_service, "FRACTURED_DIR", frac_dir)
    monkeypatch.setattr(correction_service, "NORMAL_DIR", norm_dir)

    img = Image.new("RGB", (64, 64), color=(120, 120, 120))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    img_bytes = buf.getvalue()

    assert correction_service.check_correction_exists(img_bytes)["found"] is False

    saved_path = correction_service.save_correction(img_bytes, "fractured")
    assert os.path.exists(saved_path)

    res = correction_service.check_correction_exists(img_bytes)
    assert res["found"] is True
    assert res["correction"] == "fractured"

    stats = correction_service.get_correction_stats()
    assert stats == {"total": 1, "fractured": 1, "normal": 0}
