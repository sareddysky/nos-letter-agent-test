"""
Milestone 11: human review workflow.

A letter only reaches here after passing the Milestone 9 grounding check
(status PENDING_REVIEW). This service doesn't re-check grounding -- it
enforces the state transition: only a PENDING_REVIEW letter can be
approved/rejected. A DRAFT (transient, shouldn't exist post-M9), or a
GROUNDING_FAILED letter, or a letter that was already reviewed, must not be
actionable through this endpoint -- that's the whole point of gating the
review queue on the grounding check having already passed.
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.enums import AuditEventType, LetterStatus
from app.models.suspension_letter import SuspensionLetter
from app.schemas.suspension_letter import LetterReviewAction
from app.services.audit_service import log_event


class InvalidReviewStateError(Exception):
    """Raised when a review action is attempted on a letter not in PENDING_REVIEW."""


def apply_review_action(db: Session, letter: SuspensionLetter, action: LetterReviewAction) -> SuspensionLetter:
    if letter.status != LetterStatus.PENDING_REVIEW:
        raise InvalidReviewStateError(
            f"Letter {letter.id} is in status {letter.status.value}, not PENDING_REVIEW -- "
            "it cannot be reviewed in its current state."
        )

    letter.status = LetterStatus.APPROVED if action.action == "approve" else LetterStatus.REJECTED
    letter.reviewed_by = action.reviewer
    letter.reviewed_at = datetime.now(timezone.utc)
    letter.review_notes = action.notes

    db.add(letter)
    db.commit()
    db.refresh(letter)

    log_event(
        db,
        AuditEventType.REVIEW_ACTION,
        case_id=letter.case_id,
        letter_id=letter.id,
        actor=action.reviewer,
        detail={"action": action.action, "notes": action.notes, "resulting_status": letter.status.value},
    )

    return letter
