from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import AuditEventType


class AuditLogEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int | None
    letter_id: int | None
    event_type: AuditEventType
    actor: str
    detail: str
    created_at: datetime
