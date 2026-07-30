"""
Case read endpoints. Write access to Case/Complaint/Evidence/ProviderEnrollment
isn't exposed via the API by design -- in the real system that data arrives
from UCM/BIU/PECOS/Box, not from a form in this app. Here it arrives from the
seeder (Milestone 3) instead.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.models.case import Case
from app.schemas.case import CaseDetail, CaseSummary

router = APIRouter(prefix="/cases", tags=["cases"])


@router.get("", response_model=list[CaseSummary])
def list_cases(db: Session = Depends(get_db), limit: int = 50, offset: int = 0):
    return db.query(Case).order_by(Case.id).offset(offset).limit(limit).all()


@router.get("/{case_id}", response_model=CaseDetail)
def get_case(case_id: int, db: Session = Depends(get_db)):
    case = (
        db.query(Case)
        .options(
            joinedload(Case.complaints),
            joinedload(Case.evidence_items),
            joinedload(Case.enrollment),
        )
        .filter(Case.id == case_id)
        .first()
    )
    if case is None:
        raise HTTPException(status_code=404, detail=f"No case found with id {case_id}")
    return case
