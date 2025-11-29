from fastapi import FastAPI
from .database import Base, engine
from .routers import user, banker

# Create tables on startup (for demo; in prod use migrations)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Loan Management Backend",
    description="User applies, banker verifies and triggers ML analysis.",
    version="1.0.0",
)

app.include_router(user.router)
app.include_router(banker.router)
