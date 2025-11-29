from pydantic import BaseModel, EmailStr, Field, constr
from typing import Optional
from enum import Enum


class ApplicationStatus(str, Enum):
    PENDING = "PENDING"
    ANALYZED = "ANALYZED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class LoanApplicationBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    phone: constr(min_length=10, max_length=15)
    pan: constr(min_length=10, max_length=10, pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]$")
    aadhaar: constr(min_length=12, max_length=12, pattern=r"^[0-9]{12}$")

    age: int = Field(..., ge=18, le=80)
    monthly_income: float = Field(..., gt=0)
    requested_loan_amount: float = Field(..., gt=0)
    existing_emi: float = Field(default=0, ge=0)

    employment_type: Optional[str] = None
    loan_purpose: Optional[str] = None
    dependents: Optional[int] = Field(default=None, ge=0)
    residence_years: Optional[float] = Field(default=None, ge=0)
    work_experience_years: Optional[float] = Field(default=None, ge=0)


class LoanApplicationCreate(LoanApplicationBase):
    pass


class LoanApplicationUpdate(BaseModel):
    # for banker to adjust or verify fields if needed
    monthly_income: Optional[float] = Field(default=None, gt=0)
    requested_loan_amount: Optional[float] = Field(default=None, gt=0)
    existing_emi: Optional[float] = Field(default=None, ge=0)
    employment_type: Optional[str] = None
    loan_purpose: Optional[str] = None
    dependents: Optional[int] = Field(default=None, ge=0)
    residence_years: Optional[float] = Field(default=None, ge=0)
    work_experience_years: Optional[float] = Field(default=None, ge=0)


class LoanApplicationOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    pan: str
    aadhaar: str
    age: int
    monthly_income: float
    requested_loan_amount: float
    existing_emi: float
    employment_type: Optional[str]
    loan_purpose: Optional[str]
    dependents: Optional[int]
    residence_years: Optional[float]
    work_experience_years: Optional[float]
    cibil_score: Optional[float]
    risk_label: Optional[str]
    is_verified_user: bool
    is_verified_banker: bool
    status: ApplicationStatus

    class Config:
        from_attributes = True


class AnalysisResult(BaseModel):
    cibil_score: float
    risk_label: str
    default_probability: float
