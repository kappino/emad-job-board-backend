from fastapi import APIRouter, Depends, HTTPException, status

from ..database import get_db
from ..deps import AuthenticatedCompany, get_current_company
from ..schemas import CompanyJobOut, JobCreateRequest, JobOut
from ..security import utc_now_iso

router = APIRouter(tags=["jobs"])


@router.get("/api/jobs", response_model=list[JobOut])
def list_public_jobs():
    """R5: Elenco pubblico degli annunci ordinati dal più recente."""
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT j.id, j.company_id, c.name AS company_name, j.title, j.description, j.created_at
            FROM jobs j
            JOIN companies c ON c.id = j.company_id
            ORDER BY j.id DESC
            """
        ).fetchall()
    return [JobOut(**dict(r)) for r in rows]


@router.get("/api/jobs/{job_id}", response_model=JobOut)
def get_public_job(job_id: int):
    """R5: Dettaglio di un singolo annuncio (404 se non trovato)."""
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT j.id, j.company_id, c.name AS company_name, j.title, j.description, j.created_at
            FROM jobs j
            JOIN companies c ON c.id = j.company_id
            WHERE j.id = ?
            """,
            (job_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Annuncio non trovato.")
    return JobOut(**dict(row))


@router.post("/api/jobs", response_model=JobOut, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreateRequest,
    company: AuthenticatedCompany = Depends(get_current_company),
):
    """R4: Pubblica un nuovo annuncio associato all'azienda autenticata."""
    title = payload.title.strip()
    description = payload.description.strip()
    created_at = utc_now_iso()
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO jobs (company_id, title, description, created_at) VALUES (?, ?, ?, ?)",
            (company.id, title, description, created_at),
        )
        job_id = cur.lastrowid
    return JobOut(
        id=job_id,
        company_id=company.id,
        company_name=company.name,
        title=title,
        description=description,
        created_at=created_at,
    )


@router.get("/api/company/jobs", response_model=list[CompanyJobOut])
def list_company_jobs(company: AuthenticatedCompany = Depends(get_current_company)):
    """R7: Elenco dei soli annunci dell'azienda autenticata con applications_count."""

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT j.id, j.company_id, c.name AS company_name, j.title, j.description, j.created_at,
            COUNT (a.id) AS applications_count
            FROM jobs j
            JOIN companies c ON c.id = j.company_id
            LEFT JOIN applications a ON a.job_id = j.id
            WHERE j.company_id = ?
            GROUP BY j.id
            ORDER BY j.id DESC
            """,
            (company.id,),
        ).fetchall()
        return [CompanyJobOut(**dict(r)) for r in rows]