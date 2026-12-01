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
    # TODO [CORE - tocca a te!]:
    # 1. Pulisci first_name/last_name (.strip()); se vuoti -> HTTPException(422, detail="...")
    #    Valida email con _email_adapter.validate_python(email.strip()) dentro try/except ValidationError -> 422
    # 2. Controlla che job_id esista in jobs (altrimenti HTTPException(404, detail="Annuncio non trovato."))
    # 3. content = await cv.read()
    #    Se len(content) > MAX_CV_BYTES -> HTTPException(413, detail="Il file supera il limite di 5 MB.")
    #    Valida con original_name = validate_pdf_bytes(cv.filename, content) dentro try/except ValueError -> 400
    # 4. stored_name = f"{uuid4().hex}.pdf"
    #    dest_path = UPLOAD_DIR / stored_name
    #    dest_path.write_bytes(content)
    # 5. Dentro try: INSERT INTO applications (...) con get_db()
    #    In except Exception: dest_path.unlink(missing_ok=True) e raise!
    # 6. Restituisci ApplicationOut(...)
    clean_first = first_name.strip()
    clean_last = last_name.strip()
    if not clean_first or not clean_last:
        raise HTTPException(status_code=422, detail="Nome e cognome sono obbligatori.")
    
    try:
        clean_email = str(_email_adapter.validate_python(email.strip())).lower()
    except ValidationError:
        raise HTTPException(status_code=422, detail="Indirizzo email non valido.")

    with get_db() as conn:
        job = conn.execute(
            """
            SELECT id FROM jobs
            WHERE id = ?
            """, (job_id,)
        ).fetchone()
    if job is None:
        raise HTTPException(status_code=404, detail="Annuncio non trovato.")

    content = await cv.read(MAX_CV_BYTES + 1)

    if len(content) > MAX_CV_BYTES:
        raise HTTPException(status_code=413, detail="Il file supera il limite di 5 MB.") 

    try:
        original_name = validate_pdf_bytes(cv.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    stored_name = f"{uuid4().hex}.pdf"
    dest_path = UPLOAD_DIR / stored_name
    dest_path.write_bytes(content)
    created_at = utc_now_iso()

    try:
        with get_db() as conn:
            cur = conn.execute(
                """
                INSERT INTO applications (job_id,first_name,last_name,email,cv_original_name,cv_stored_name,created_at)
                VALUES(?,?,?,?,?,?,?)
                """,(job_id,clean_first,clean_last,clean_email,original_name,stored_name,created_at)
            )
            app_id = cur.lastrowid
    except Exception:
        dest_path.unlink(missing_ok=True)
        raise
    return ApplicationOut(id=app_id, job_id=job_id,first_name=clean_first, last_name=clean_last, email=clean_email,cv_original_name=original_name, created_at=created_at)


@router.get("/api/company/jobs/{job_id}/applications", response_model=list[ApplicationOut])
def list_job_applications(
    job_id: int,
    company: AuthenticatedCompany = Depends(get_current_company),
):
    """R7: Restituisce le candidature ricevute per un annuncio di proprietà dell'azienda (anti-IDOR)."""
    with get_db() as conn:
        owner = conn.execute(
            "SELECT id FROM jobs WHERE id = ? AND company_id = ?",
            (job_id, company.id),
        ).fetchone()
        if owner is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Annuncio non trovato.",
            )
        rows = conn.execute(
            """
            SELECT id, job_id, first_name, last_name, email, cv_original_name, created_at
            FROM applications
            WHERE job_id = ?
            ORDER BY id DESC
            """,
            (job_id,),
        ).fetchall()
    return [ApplicationOut(**dict(r)) for r in rows]


@router.get("/api/company/applications/{application_id}/cv")
def download_application_cv(
    application_id: int,
    company: AuthenticatedCompany = Depends(get_current_company),
):
    """R7: Scarica il CV PDF solo se la candidatura appartiene a un annuncio dell'azienda (anti-IDOR)."""
    # TODO [CORE - tocca a te!]:
    # 1. Con get_db(), esegui SELECT a.cv_original_name, a.cv_stored_name
    #    FROM applications a JOIN jobs j ON j.id = a.job_id
    #    WHERE a.id = ? AND j.company_id = ?
    #    Se row is None -> HTTPException(404, detail="Curriculum non trovato.")
    # 2. file_path = UPLOAD_DIR / row["cv_stored_name"]
    #    Se not file_path.is_file() -> HTTPException(404, detail="File curriculum non disponibile.")
    # 3. return FileResponse(path=file_path, media_type="application/pdf", filename=row["cv_original_name"])
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT a.cv_original_name, a.cv_stored_name
            FROM applications a
            JOIN jobs j ON j.id = a.job_id
            WHERE a.id = ? AND j.company_id = ?
            """, (application_id,company.id)
        ).fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Curriculum non trovato.")
    
    file_path = UPLOAD_DIR / row["cv_stored_name"]
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File curriculum non disponibile.")
    
    return FileResponse(path=file_path, media_type="application/pdf",filename=row["cv_original_name"])



