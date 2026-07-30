"""
Pydantic schemas for the drafted letter and the review actions taken on it.
"""
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from app.models.enums import LetterStatus


class RegulatoryCitation(BaseModel):
    """One grounding source pulled from the Bedrock Knowledge Base (Milestone 7)."""

    citation: str  # e.g. "42 CFR 405.371(a)(2)"
    source_excerpt: str
    score: float


class SuspensionLetterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    status: LetterStatus
    draft_text: str
    regulatory_citations: list[dict[str, Any]] | None = None
    grounding_check_passed: bool | None = None
    grounding_notes: str | None = None
    generated_at: datetime
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None
    review_notes: str | None = None


class LetterReviewAction(BaseModel):
    """Body for POST /letters/{id}/review (Milestone 11)."""

    action: Literal["approve", "reject"]
    reviewer: str
    notes: str | None = None
