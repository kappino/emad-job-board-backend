from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Auth ---

class RegisterRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class CompanyOut(BaseModel):
    id: int
    name: str
    email: str
    created_at: str


class LoginResponse(BaseModel):
    token: str
    company: CompanyOut


# --- Jobs ---

class JobCreateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(..., min_length=3, max_length=160)
    description: str = Field(..., min_length=10, max_length=5000)


class JobOut(BaseModel):
    id: int
    company_id: int
    company_name: str
    title: str
    description: str
    created_at: str


class CompanyJobOut(JobOut):
    applications_count: int = 0


# --- Applications ---

class ApplicationOut(BaseModel):
    id: int
    job_id: int
    first_name: str
    last_name: str
    email: str
    cv_original_name: str
    created_at: str
