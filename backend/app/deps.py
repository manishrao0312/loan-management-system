from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from .database import get_db
from . import crud, models


def get_db_dep():
    return next(get_db())


def get_application_or_404(app_id: int, db: Session = Depends(get_db)):
    app = crud.get_application(db, app_id)
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return app


# In future, plug proper auth / roles here.
def banker_auth():
    # Stub – in real system check JWT / API key etc.
    return True
