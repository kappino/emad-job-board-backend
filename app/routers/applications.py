from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from pydantic import EmailStr, TypeAdapter, ValidationError

from ..config import MAX_CV_BYTES, UPLOAD_DIR
from ..database import get_db
from ..deps import AuthenticatedCompany, get_current_company
from ..schemas import ApplicationOut
from ..security import utc_now_iso, validate_pdf_bytes

router = APIRouter(tags=["applications"])
_email_adapter = TypeAdapter(EmailStr)


@router.post(
    "/api/jobs/{job_id}/applications",
    response_model=ApplicationOut,
    status_code=status.HTTP_201_CREATED,
)
async def submit_application(
    job_id: int,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    cv: UploadFile = File(...),
):
    """R6: Invia una candidatura pubblica con file CV PDF."""
    # TODO:
    # 1. Valida campi testuali (non vuoti, email valida con _email_adapter.validate_python(email))
    # 2. Verifica che job_id esista in jobs (altrimenti 404)
    # 3. Leggi i byte del CV (controllo > MAX_CV_BYTES -> 413) e valida con validate_pdf_bytes() (-> 400)
    # 4. Genera stored_name = f"{uuid4().hex}.pdf" e salva in UPLOAD_DIR / stored_name
    # 5. INSERT INTO applications (...); in caso di errore DB, rimuovi il file orfano nel blocco except!
    # 6. Restituisci ApplicationOut
    raise NotImplementedError


@router.get("/api/company/jobs/{job_id}/applications", response_model=list[ApplicationOut])
def list_job_applications(
    job_id: int,
    company: AuthenticatedCompany = Depends(get_current_company),
):
    """R7: Restituisce le candidature ricevute per un annuncio di proprietà dell'azienda (anti-IDOR)."""
    # TODO:
    # 1. Verifica che jobs.id = job_id AND jobs.company_id = company.id (altrimenti 404)
    # 2. SELECT * FROM applications WHERE job_id = ? ORDER BY id DESC
    raise NotImplementedError


@router.get("/api/company/applications/{application_id}/cv")
def download_application_cv(
    application_id: int,
    company: AuthenticatedCompany = Depends(get_current_company),
):
    """R7: Scarica il CV PDF solo se la candidatura appartiene a un annuncio dell'azienda (anti-IDOR)."""
    # TODO:
    # 1. SELECT applications.* JOIN jobs ON jobs.id = applications.job_id
    #    WHERE applications.id = ? AND jobs.company_id = ? (altrimenti 404)
    # 2. Verifica che (UPLOAD_DIR / cv_stored_name).is_file() (altrimenti 404)
    # 3. Restituisci FileResponse(path, media_type="application/pdf", filename=cv_original_name)
    raise NotImplementedError
