"""
ProviderEnrollment: PECOS-style enrollment record for the provider named in
a Case. In production this would be a live pull from PECOS; here it's
synthesized alongside the case (Milestone 3), one-to-one with Case.
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import EnrollmentStatus


class ProviderEnrollment(Base):
    __tablename__ = "provider_enrollments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), unique=True, index=True)

    npi: Mapped[str] = mapped_column(String(10))
    legal_business_name: Mapped[str] = mapped_column(String(200))
    provider_type: Mapped[str] = mapped_column(String(100))
    medicare_id: Mapped[str] = mapped_column(String(20))
    practice_address: Mapped[str] = mapped_column(String(500))

    enrollment_status: Mapped[EnrollmentStatus] = mapped_column(Enum(EnrollmentStatus))
    enrollment_date: Mapped[date] = mapped_column(Date)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    case: Mapped["Case"] = relationship(back_populates="enrollment")
