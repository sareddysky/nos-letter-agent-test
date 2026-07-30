"""
Evidence: a piece of supporting documentation for a Case. Stands in for a
document pulled from FDOC Box, or an investigative artifact logged by BIU.
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import EvidenceType


class Evidence(Base):
    __tablename__ = "evidence_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)

    evidence_type: Mapped[EvidenceType] = mapped_column(Enum(EvidenceType))
    description: Mapped[str] = mapped_column(Text)
    collected_date: Mapped[date] = mapped_column(Date)

    # Synthetic stand-in for a real Box file ID / permalink.
    box_document_id: Mapped[str] = mapped_column(String(40))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    case: Mapped["Case"] = relationship(back_populates="evidence_items")
