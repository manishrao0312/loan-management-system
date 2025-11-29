from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import schemas, crud
from ..database import get_db

router = APIRouter(prefix="/user", tags=["user"])


@router.post("/apply", response_model=schemas.LoanApplicationOut, status_code=status.HTTP_201_CREATED)
def apply_loan(payload: schemas.LoanApplicationCreate, db: Session = Depends(get_db)):
    # Basic uniqueness check: PAN + phone combo
    existing = (
        db.query(crud.models.LoanApplication)
        .filter(
            crud.models.LoanApplication.pan == payload.pan,
            crud.models.LoanApplication.phone == payload.phone,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="An application with this PAN and phone already exists.")
    app = crud.create_application(db, payload)
    return app


@router.get("/application/{app_id}", response_model=schemas.LoanApplicationOut)
def get_application_status(app_id: int, db: Session = Depends(get_db)):
    app = crud.get_application(db, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app
