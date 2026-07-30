"""
Importing every model module here ensures they're all registered on
Base.metadata before anything calls Base.metadata.create_all(engine) or
Alembic autogenerate -- otherwise a model that's never imported elsewhere
would silently be skipped.
"""
from app.models.audit_log import AuditLogEntry  # noqa: F401
from app.models.case import Case  # noqa: F401
from app.models.complaint import Complaint  # noqa: F401
from app.models.evidence import Evidence  # noqa: F401
from app.models.provider_enrollment import ProviderEnrollment  # noqa: F401
from app.models.suspension_letter import SuspensionLetter  # noqa: F401
