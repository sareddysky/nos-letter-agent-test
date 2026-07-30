"""
AuditLogEntry: an immutable record of every step the pipeline takes on the
way to a letter -- data pull, KB retrieve, LLM generate, validation, review
action. This is the same rationale as AuditLogEntry in the Java version:
a government-facing document workflow needs a defensible paper trail of
*why* a letter said what it said, independent of the final letter text.
"""
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.enums import AuditEventType


class AuditLogEntry(Base):
    __tablename__ = "audit_log_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    case_id: Mapped[int | None] = mapped_column(ForeignKey("cases.id"), nullable=True, index=True)
    letter_id: Mapped[int | None] = mapped_column(ForeignKey("suspension_letters.id"), nullable=True, index=True)

    event_type: Mapped[AuditEventType] = mapped_column(Enum(AuditEventType))
    actor: Mapped[str] = mapped_column(String(100), default="system")
    detail: Mapped[str] = mapped_column(Text)  # JSON-serialized payload, kept as text for simplicity/portability

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
