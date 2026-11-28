import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Response, status

from ..database import get_db
from ..deps import AuthenticatedCompany, get_current_company
from ..schemas import CompanyOut, LoginRequest, LoginResponse, RegisterRequest
from ..security import (
    generate_session_token,
    hash_password,
    session_expiry_iso,
    utc_now_iso,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    """R1: Crea un nuovo account azienda (409 se email già registrata)."""
    # TODO:
    # 1. Hash password con hash_password()
    # 2. INSERT INTO companies (name, email, password_hash, created_at)
    # 3. Gestisci sqlite3.IntegrityError -> HTTPException(409, detail="Email già registrata")
    # 4. Restituisci CompanyOut
    raise NotImplementedError


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest):
    """R2: Autentica l'azienda e crea una sessione persistente su SQLite."""
    # TODO:
    # 1. SELECT azienda per email
    # 2. Se non esiste o verify_password() è False -> HTTPException(401, detail="Credenziali non valide")
    # 3. generate_session_token() -> INSERT INTO sessions (token_hash, company_id, created_at, expires_at)
    # 4. Restituisci LoginResponse(token=raw_token, company=...)
    raise NotImplementedError


@router.get("/me", response_model=CompanyOut)
def me(company: AuthenticatedCompany = Depends(get_current_company)):
    """Verifica la sessione corrente e restituisce il profilo azienda."""
    # TODO: recupera created_at (o restituisci i dati dell'azienda autenticata)
    raise NotImplementedError


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(company: AuthenticatedCompany = Depends(get_current_company)):
    """R3: Revoca il token corrente eliminandolo da sessions."""
    # TODO: DELETE FROM sessions WHERE token_hash = ?
    return Response(status_code=status.HTTP_204_NO_CONTENT)
