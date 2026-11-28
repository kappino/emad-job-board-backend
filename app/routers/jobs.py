from fastapi import APIRouter, Depends, HTTPException, status

from ..database import get_db
from ..deps import AuthenticatedCompany, get_current_company
from ..schemas import CompanyJobOut, JobCreateRequest, JobOut
from ..security import utc_now_iso

router = APIRouter(tags=["jobs"])


@router.get("/api/jobs", response_model=list[JobOut])
def list_public_jobs():
    """R5: Elenco pubblico degli annunci ordinati dal più recente."""
    # TODO: SELECT jobs JOIN companies ORDER BY jobs.id DESC
    raise NotImplementedError


@router.get("/api/jobs/{job_id}", response_model=JobOut)
def get_public_job(job_id: int):
    """R5: Dettaglio di un singolo annuncio (404 se non trovato)."""
    # TODO: SELECT singolo annuncio JOIN companies; 404 se None
    raise NotImplementedError


@router.post("/api/jobs", response_model=JobOut, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreateRequest,
    company: AuthenticatedCompany = Depends(get_current_company),
):
    """R4: Pubblica un nuovo annuncio associato all'azienda autenticata."""
    # TODO: INSERT INTO jobs (company_id, title, description, created_at) e restituisci JobOut
    raise NotImplementedError


@router.get("/api/company/jobs", response_model=list[CompanyJobOut])
def list_company_jobs(company: AuthenticatedCompany = Depends(get_current_company)):
    """R7: Elenco dei soli annunci dell'azienda autenticata con applications_count."""
    # TODO: SELECT jobs + COUNT(applications.id) WHERE jobs.company_id = ? GROUP BY jobs.id ORDER BY jobs.id DESC
    raise NotImplementedError
