from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Enum
from sqlalchemy.sql import func
import enum

from .database import Base


class ApplicationStatus(str, enum.Enum):
    PENDING = "PENDING"
    ANALYZED = "ANALYZED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    phone = Column(String(20), nullable=False, index=True)
    pan = Column(String(10), nullable=False, index=True)
    aadhaar = Column(String(12), nullable=False, index=True)

    age = Column(Integer, nullable=False)
    monthly_income = Column(Float, nullable=False)
    requested_loan_amount = Column(Float, nullable=False)
    existing_emi = Column(Float, nullable=False, default=0.0)

    # Extra fields that can align with Home Credit-style features
    employment_type = Column(String(50), nullable=True)
    loan_purpose = Column(String(100), nullable=True)
    dependents = Column(Integer, nullable=True)
    residence_years = Column(Float, nullable=True)
    work_experience_years = Column(Float, nullable=True)

    cibil_score = Column(Float, nullable=True)
    risk_label = Column(String(20), nullable=True)

    is_verified_user = Column(Boolean, default=False)     # format/valid data check
    is_verified_banker = Column(Boolean, default=False)  # banker verification

    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.PENDING)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
