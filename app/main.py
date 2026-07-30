"""
FastAPI application entrypoint.

Run locally with:
    uvicorn app.main:app --reload --port 8080

Swagger UI: http://localhost:8080/docs
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.routers import admin, audit, cases, letters
from app.seed.seeder import seed_database

import app.models  # noqa: F401  (registers all tables on Base.metadata)

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    # dev/demo convenience: create tables and seed synthetic data on startup
    # if the DB is empty. A real deployment would use Alembic migrations
    # instead of create_all -- fine for a portfolio project's single schema.
    Base.metadata.create_all(engine)
    if settings.seed_enabled:
        db = SessionLocal()
        try:
            created = seed_database(db, case_count=settings.seed_case_count)
            if created:
                print(f"Seeded {created} synthetic cases.")
        finally:
            db.close()
    yield


app = FastAPI(
    title="NOS Letter Agent",
    description=(
        "AI-assisted drafting tool for CMS Payment Suspension Letters. "
        "Pulls case data from source-system stand-ins (synthetic data standing "
        "in for FDOC Box / UCM / BIU / PECOS), grounds regulatory language via "
        "a Bedrock Knowledge Base (RAG), and presents a validated draft for "
        "human review before anything is finalized."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(cases.router)
app.include_router(admin.router)
app.include_router(letters.router)
app.include_router(audit.router)


@app.get("/health", tags=["system"])
def health() -> dict:
    return {"status": "ok"}


# The review/approval workflow (Milestone 11) extends letters.router later.
