"""
SuspensionLetter: the AI-drafted (and eventually human-approved) Payment
Suspension Letter for a Case. `regulatory_citations` stores the Knowledge
Base retrieval results that grounded the draft, so a reviewer (or an
auditor) can see exactly which source passages the letter's language came
from -- not just the letter's final text.
"""
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.core.database import Base
from app.models.enums import LetterStatus


class SuspensionLetter(Base):
    __tablename__ = "suspension_letters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)

    status: Mapped[LetterStatus] = mapped_column(Enum(LetterStatus), default=LetterStatus.DRAFT)

    draft_text: Mapped[str] = mapped_column(Text)

    # List of {"citation": ..., "source_excerpt": ..., "score": ...} objects
    # returned by the Bedrock Knowledge Base Retrieve call (Milestone 7).
    regulatory_citations: Mapped[list | None] = mapped_column(JSON, nullable=True)

    grounding_check_passed: Mapped[bool | None] = mapped_column(nullable=True)
    grounding_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    reviewed_by: Mapped[str | None] = mapped_column(String(200), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    case: Mapped["Case"] = relationship(back_populates="letters")
