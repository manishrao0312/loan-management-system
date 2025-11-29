from pydantic import BaseModel, Field
from typing import Literal


class AnalyzeRequest(BaseModel):
    age: int = Field(..., ge=18, le=80)
    monthly_income: float = Field(..., gt=0)
    requested_loan_amount: float = Field(..., gt=0)
    existing_emi: float = Field(default=0, ge=0)
    employment_type: str = ""
    loan_purpose: str = ""
    dependents: int = Field(default=0, ge=0)
    residence_years: float = Field(default=0, ge=0)
    work_experience_years: float = Field(default=0, ge=0)


class AnalyzeResponse(BaseModel):
    cibil_score: float
    risk_label: Literal["LOW", "MEDIUM", "HIGH"]
    default_probability: float
