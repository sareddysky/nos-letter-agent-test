"""
Milestone 10: audit logging.

Every step of the drafting pipeline -- pulling case data, querying the
Knowledge Base, calling the LLM, and running the grounding validator --
writes an AuditLogEntry. For a workflow that produces an official CMS
communication, being able to answer "why did the letter say this" after the
fact isn't optional: same rationale as AuditLogEntry in the Java version.

log_event commits as part of the caller's session, in the same request, so
an entry is never silently dropped by a background/async path.
"""
import json

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLogEntry
from app.models.enums import AuditEventType


def log_event(
    db: Session,
    event_type: AuditEventType,
    detail: dict,
    case_id: int | None = None,
    letter_id: int | None = None,
    actor: str = "system",
) -> AuditLogEntry:
    entry = AuditLogEntry(
        case_id=case_id,
        letter_id=letter_id,
        event_type=event_type,
        actor=actor,
        detail=json.dumps(detail, default=str),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
