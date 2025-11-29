from sqlalchemy.orm import Session
from . import models, schemas


def create_application(db: Session, data: schemas.LoanApplicationCreate) -> models.LoanApplication:
    app = models.LoanApplication(
        **data.model_dump(),
        is_verified_user=True,  # basic format validation already done via Pydantic
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


def get_application(db: Session, app_id: int) -> models.LoanApplication | None:
    return db.query(models.LoanApplication).filter(models.LoanApplication.id == app_id).first()


def list_applications(db: Session):
    return db.query(models.LoanApplication).order_by(models.LoanApplication.created_at.desc()).all()


def update_application(db: Session, app: models.LoanApplication, data: schemas.LoanApplicationUpdate):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(app, field, value)
    db.commit()
    db.refresh(app)
    return app


def set_banker_verification(db: Session, app: models.LoanApplication, verified: bool = True):
    app.is_verified_banker = verified
    db.commit()
    db.refresh(app)
    return app


def set_analysis_result(
    db: Session,
    app: models.LoanApplication,
    cibil_score: float,
    risk_label: str,
):
    app.cibil_score = cibil_score
    app.risk_label = risk_label
    from .models import ApplicationStatus
    app.status = ApplicationStatus.ANALYZED
    db.commit()
    db.refresh(app)
    return app
