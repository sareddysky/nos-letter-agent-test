"""
Pydantic schemas for Case and its nested source-system stand-in records.
These are the FastAPI request/response shapes -- the equivalent of DTOs in
the Java version.
"""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import CaseStatus, ComplaintSource, EnrollmentStatus, EvidenceType


class ComplaintOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: ComplaintSource
    complaint_date: date
    description: str


class EvidenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    evidence_type: EvidenceType
    description: str
    collected_date: date
    box_document_id: str


class ProviderEnrollmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    npi: str
    legal_business_name: str
    provider_type: str
    medicare_id: str
    practice_address: str
    enrollment_status: EnrollmentStatus
    enrollment_date: date


class CaseSummary(BaseModel):
    """Lightweight shape for list views."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_number: str
    provider_name: str
    npi: str
    status: CaseStatus
    scheme_type: str
    opened_date: date


class CaseDetail(CaseSummary):
    """Full case detail, including everything a letter draft would need to
    cite -- this is what's rendered into the drafting prompt in Milestone 8."""

    specialty: str
    program: str
    summary_of_allegations: str
    biu_referral_date: date | None
    created_at: datetime
    updated_at: datetime

    complaints: list[ComplaintOut] = []
    evidence_items: list[EvidenceOut] = []
    enrollment: ProviderEnrollmentOut | None = None
