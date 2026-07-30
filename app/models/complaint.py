"""
Complaint: an individual allegation feeding into a Case. Stands in for a
record pulled from UCM (Unified Case Management) in a real deployment.
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ComplaintSource


class Complaint(Base):
    __tablename__ = "complaints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)

    source: Mapped[ComplaintSource] = mapped_column(Enum(ComplaintSource))
    complaint_date: Mapped[date] = mapped_column(Date)
    description: Mapped[str] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    case: Mapped["Case"] = relationship(back_populates="complaints")
