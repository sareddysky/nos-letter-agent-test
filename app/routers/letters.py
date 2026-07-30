"""
Letter drafting, read, and (Milestone 11) review endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.models.case import Case
from app.models.enums import LetterStatus
from app.models.suspension_letter import SuspensionLetter
from app.schemas.suspension_letter import LetterReviewAction, SuspensionLetterOut
from app.services.grounding_validator import apply_grounding_validation
from app.services.letter_drafting_service import draft_letter_for_case
from app.services.review_service import InvalidReviewStateError, apply_review_action

router = APIRouter(tags=["letters"])


def _load_case_or_404(db: Session, case_id: int) -> Case:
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


@router.post("/cases/{case_id}/letters/draft", response_model=SuspensionLetterOut)
def create_draft(case_id: int, db: Session = Depends(get_db)):
    case = _load_case_or_404(db, case_id)
    try:
        return draft_letter_for_case(db, case)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/cases/{case_id}/letters", response_model=list[SuspensionLetterOut])
def list_letters(case_id: int, db: Session = Depends(get_db)):
    _load_case_or_404(db, case_id)
    return (
        db.query(SuspensionLetter)
        .filter(SuspensionLetter.case_id == case_id)
        .order_by(SuspensionLetter.generated_at.desc())
        .all()
    )


@router.get("/letters/{letter_id}", response_model=SuspensionLetterOut)
def get_letter(letter_id: int, db: Session = Depends(get_db)):
    letter = db.query(SuspensionLetter).filter(SuspensionLetter.id == letter_id).first()
    if letter is None:
        raise HTTPException(status_code=404, detail=f"No letter found with id {letter_id}")
    return letter


@router.post("/letters/{letter_id}/validate", response_model=SuspensionLetterOut)
def revalidate_letter(letter_id: int, db: Session = Depends(get_db)):
    """
    Re-runs the Milestone 9 grounding check on an existing letter. Useful if
    the corpus changed, or the draft_text was hand-edited and you want to
    re-check it before moving on to Milestone 11's review step.
    """
    letter = db.query(SuspensionLetter).filter(SuspensionLetter.id == letter_id).first()
    if letter is None:
        raise HTTPException(status_code=404, detail=f"No letter found with id {letter_id}")
    case = db.query(Case).filter(Case.id == letter.case_id).first()
    return apply_grounding_validation(db, letter, case)


@router.get("/letters", response_model=list[SuspensionLetterOut])
def list_letters_queue(status: LetterStatus | None = None, db: Session = Depends(get_db)):
    """
    Milestone 11: the review queue. `?status=PENDING_REVIEW` is the view a
    CMS reviewer would actually use day to day; omitting the filter returns
    every letter regardless of state (useful for the audit/ops side).
    Ordered oldest-first, like a real work queue.
    """
    query = db.query(SuspensionLetter)
    if status is not None:
        query = query.filter(SuspensionLetter.status == status)
    return query.order_by(SuspensionLetter.generated_at.asc()).all()


@router.post("/letters/{letter_id}/review", response_model=SuspensionLetterOut)
def review_letter(letter_id: int, action: LetterReviewAction, db: Session = Depends(get_db)):
    """
    CMS staff final review step: approve or reject a PENDING_REVIEW letter.
    Only letters that already passed the Milestone 9 grounding check are
    eligible -- attempting to review a DRAFT or GROUNDING_FAILED letter, or
    one that's already been reviewed, returns 409.
    """
    letter = db.query(SuspensionLetter).filter(SuspensionLetter.id == letter_id).first()
    if letter is None:
        raise HTTPException(status_code=404, detail=f"No letter found with id {letter_id}")
    try:
        return apply_review_action(db, letter, action)
    except InvalidReviewStateError as e:
        raise HTTPException(status_code=409, detail=str(e))
