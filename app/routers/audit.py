"""
Read-only endpoints over the audit trail (Milestone 10). Entries are never
created through the API -- they're written internally by the drafting and
validation services as a side effect of doing their work.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.audit_log import AuditLogEntry
from app.schemas.audit_log import AuditLogEntryOut

router = APIRouter(tags=["audit"])


@router.get("/cases/{case_id}/audit-log", response_model=list[AuditLogEntryOut])
def get_case_audit_log(case_id: int, db: Session = Depends(get_db)):
    return (
        db.query(AuditLogEntry)
        .filter(AuditLogEntry.case_id == case_id)
        .order_by(AuditLogEntry.created_at)
        .all()
    )


@router.get("/letters/{letter_id}/audit-log", response_model=list[AuditLogEntryOut])
def get_letter_audit_log(letter_id: int, db: Session = Depends(get_db)):
    return (
        db.query(AuditLogEntry)
        .filter(AuditLogEntry.letter_id == letter_id)
        .order_by(AuditLogEntry.created_at)
        .all()
    )
