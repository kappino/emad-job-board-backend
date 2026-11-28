from dataclasses import dataclass
from datetime import datetime, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .database import get_db
from .security import hash_token

_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedCompany:
    id: int
    name: str
    email: str
    token_hash: str


def get_current_company(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> AuthenticatedCompany:
    """
    Estrae il Bearer token, calcola token_hash, verifica sessione esistente e non scaduta
    su SQLite e restituisce AuthenticatedCompany (oppure 401 Unauthorized).
    """
    # TODO:
    # 1. Se credentials è None o scheme.lower() != "bearer" -> HTTPException(401)
    # 2. Calcola token_hash = hash_token(credentials.credentials)
    # 3. Query JOIN sessions + companies per token_hash
    # 4. Verifica expires_at > now (se scaduta, eliminala e solleva 401)
    # 5. Restituisci AuthenticatedCompany
    raise NotImplementedError
