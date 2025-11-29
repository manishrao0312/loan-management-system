from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import httpx

from .. import schemas, crud, models
from ..database import get_db
from ..config import settings
from ..deps import banker_auth, get_application_or_404

router = APIRouter(prefix="/banker", tags=["banker"])


@router.get("/applications", response_model=list[schemas.LoanApplicationOut])
def list_applications(
    db: Session = Depends(get_db),
    _auth: bool = Depends(banker_auth),
):
    apps = crud.list_applications(db)
    return apps


@router.get("/applications/{app_id}", response_model=schemas.LoanApplicationOut)
def get_application(
    app_id: int,
    db: Session = Depends(get_db),
    _auth: bool = Depends(banker_auth),
):
    app = crud.get_application(db, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.patch("/applications/{app_id}/verify", response_model=schemas.LoanApplicationOut)
def verify_application(
    app_id: int,
    db: Session = Depends(get_db),
    _auth: bool = Depends(banker_auth),
):
    app = get_application_or_404(app_id, db)
    app = crud.set_banker_verification(db, app, verified=True)
    return app


@router.post("/applications/{app_id}/analyze", response_model=schemas.LoanApplicationOut)
async def analyze_application(
    app_id: int,
    db: Session = Depends(get_db),
    _auth: bool = Depends(banker_auth),
):
    app = get_application_or_404(app_id, db)

    if not app.is_verified_banker:
        raise HTTPException(
            status_code=400,
            detail="Application must be banker-verified before analysis.",
        )

    # Prepare payload for ML service – must match ml_service.schemas.AnalyzeRequest
    payload = {
        "age": app.age,
        "monthly_income": app.monthly_income,
        "requested_loan_amount": app.requested_loan_amount,
        "existing_emi": app.existing_emi,
        "employment_type": app.employment_type or "",
        "loan_purpose": app.loan_purpose or "",
        "dependents": app.dependents or 0,
        "residence_years": app.residence_years or 0.0,
        "work_experience_years": app.work_experience_years or 0.0,
    }

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(f"{settings.ml_service_url}/analyze", json=payload, timeout=20.0)
        except httpx.RequestError as e:
            raise HTTPException(status_code=502, detail=f"ML service unavailable: {e}")

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail=f"ML service error: {resp.text}")

    data = resp.json()
    result = schemas.AnalysisResult(**data)

    app = crud.set_analysis_result(db, app, result.cibil_score, result.risk_label)
    return app
