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
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticazione richiesta.")
    
    token_hash = hash_token(credentials.credentials)
    expired = False
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT c.id, c.name, c.email, s.expires_at
            FROM sessions s 
            JOIN companies c ON c.id = s.company_id 
            WHERE s.token_hash = ?
            """, (token_hash,),
            ).fetchone()
        if row is not None and datetime.fromisoformat(row["expires_at"]) <= datetime.now(timezone.utc):
            conn.execute("DELETE FROM sessions WHERE token_hash = ?",(token_hash,))
            expired = True
    if row is None:
        raise HTTPException(401, detail="Sessione non valida.")
    if expired:
        raise HTTPException(401, detail="Sessione scaduta.")
    return AuthenticatedCompany(id=row["id"], name=row["name"], email=row["email"],token_hash=token_hash)
