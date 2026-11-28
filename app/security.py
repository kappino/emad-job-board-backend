import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from .config import MAX_CV_BYTES, SESSION_TTL_DAYS

_ph = PasswordHasher()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def session_expiry_iso() -> str:
    return (datetime.now(timezone.utc) + timedelta(days=SESSION_TTL_DAYS)).isoformat()


def hash_password(password: str) -> str:
    """Restituisce l'hash Argon2 della password."""
    return _ph.hash(password)
    


def verify_password(password: str, password_hash: str) -> bool:
    """Verifica password contro password_hash restituendo False su VerifyMismatchError."""
    try:
        return _ph.verify(password_hash,password)
    except VerifyMismatchError:
        return False



def generate_session_token() -> tuple[str, str]:
    """Genera (raw_token, token_hash) con 256 bit di entropia (ADR-005)."""
    raw = secrets.token_urlsafe(32)
    return (raw, hash_token(raw))

def hash_token(raw_token: str) -> str:
    """Calcola SHA-256 esadecimale del token opaco."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def validate_pdf_bytes(filename: str | None, content: bytes) -> str:
    """
    Valida un file CV PDF:
    1. filename presente ed estensione .pdf (case-insensitive)
    2. dimensione > 0 e <= MAX_CV_BYTES
    3. magic bytes iniziali == b'%PDF-'
    Restituisce il nome file sanitizzato (solo basename) oppure solleva ValueError.
    """

    safe_name = Path(filename or "").name.strip()
    if not safe_name or not safe_name.lower().endswith(".pdf"):
        raise ValueError("Il curriculum deve essere un file PDF.")
    if len(content) == 0 or len(content) > MAX_CV_BYTES:
        raise ValueError("Dimensione del file PDF non valida.")
    if not content.startswith(b"%PDF-"):
        raise ValueError("Il contenuto del file non è un PDF valido.")
    return safe_name

