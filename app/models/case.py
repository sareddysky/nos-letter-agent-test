"""
Case: the program-integrity case a Payment Suspension Letter would be drafted
for. In a real CMS deployment, most of these fields would be populated from
UCM (case metadata) and BIU (allegation/scheme details). Here they're
populated by the synthetic seeder (Milestone 3).
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import CaseStatus


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)

    provider_name: Mapped[str] = mapped_column(String(200))
    npi: Mapped[str] = mapped_column(String(10), index=True)
    specialty: Mapped[str] = mapped_column(String(100))
    program: Mapped[str] = mapped_column(String(40))  # Medicare / Medicaid / Medicare-Medicaid Dual

    status: Mapped[CaseStatus] = mapped_column(Enum(CaseStatus), default=CaseStatus.OPEN)
    scheme_type: Mapped[str] = mapped_column(String(100))
    summary_of_allegations: Mapped[str] = mapped_column(Text)

    opened_date: Mapped[date] = mapped_column(Date)
    biu_referral_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    complaints: Mapped[list["Complaint"]] = relationship(back_populates="case", cascade="all, delete-orphan")
    evidence_items: Mapped[list["Evidence"]] = relationship(back_populates="case", cascade="all, delete-orphan")
    enrollment: Mapped["ProviderEnrollment | None"] = relationship(
        back_populates="case", cascade="all, delete-orphan", uselist=False
    )
    letters: Mapped[list["SuspensionLetter"]] = relationship(back_populates="case", cascade="all, delete-orphan")
