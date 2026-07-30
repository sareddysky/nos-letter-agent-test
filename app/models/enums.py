"""
Shared enums for case/letter status. Kept as plain Python Enums (stored as
strings via SQLAlchemy's Enum type) rather than free-text columns, so invalid
states can't silently creep into the database.
"""
import enum


class CaseStatus(str, enum.Enum):
    OPEN = "OPEN"
    UNDER_REVIEW = "UNDER_REVIEW"
    SUSPENSION_RECOMMENDED = "SUSPENSION_RECOMMENDED"
    SUSPENDED = "SUSPENDED"
    CLOSED = "CLOSED"


class ComplaintSource(str, enum.Enum):
    HOTLINE = "HOTLINE"
    BENEFICIARY = "BENEFICIARY"
    WHISTLEBLOWER = "WHISTLEBLOWER"
    DATA_ANALYTICS = "DATA_ANALYTICS"
    LAW_ENFORCEMENT = "LAW_ENFORCEMENT"


class EvidenceType(str, enum.Enum):
    CLAIMS_DATA = "CLAIMS_DATA"
    MEDICAL_RECORDS = "MEDICAL_RECORDS"
    SITE_VISIT_REPORT = "SITE_VISIT_REPORT"
    INTERVIEW_TRANSCRIPT = "INTERVIEW_TRANSCRIPT"
    DATA_ANALYSIS = "DATA_ANALYSIS"


class EnrollmentStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    DEACTIVATED = "DEACTIVATED"
    REVOKED = "REVOKED"


class LetterStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    GROUNDING_FAILED = "GROUNDING_FAILED"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SENT = "SENT"


class AuditEventType(str, enum.Enum):
    DATA_PULL = "DATA_PULL"
    KB_RETRIEVE = "KB_RETRIEVE"
    LLM_GENERATE = "LLM_GENERATE"
    VALIDATION = "VALIDATION"
    REVIEW_ACTION = "REVIEW_ACTION"
