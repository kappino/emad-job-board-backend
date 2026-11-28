import hashlib
import secrets
from datetime import datetime, timedelta, timezone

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
    # TODO: usa _ph.hash(password)
    raise NotImplementedError


def verify_password(password: str, password_hash: str) -> bool:
    """Verifica password contro password_hash restituendo False su VerifyMismatchError."""
    # TODO: usa _ph.verify(password_hash, password) gestendo VerifyMismatchError
    raise NotImplementedError


def generate_session_token() -> tuple[str, str]:
    """Genera (raw_token, token_hash) con 256 bit di entropia (ADR-005)."""
    # TODO: raw_token = secrets.token_urlsafe(32), token_hash = hash_token(raw_token)
    raise NotImplementedError


def hash_token(raw_token: str) -> str:
    """Calcola SHA-256 esadecimale del token opaco."""
    # TODO: usa hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    raise NotImplementedError


def validate_pdf_bytes(filename: str | None, content: bytes) -> str:
    """
    Valida un file CV PDF:
    1. filename presente ed estensione .pdf (case-insensitive)
    2. dimensione > 0 e <= MAX_CV_BYTES
    3. magic bytes iniziali == b'%PDF-'
    Restituisce il nome file sanitizzato (solo basename) oppure solleva ValueError.
    """
    # TODO: implementa i 3 controlli di sicurezza
    raise NotImplementedError
