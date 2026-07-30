"""
Milestone 9: grounding guardrail. A drafted letter (Milestone 8) is not
allowed into the human review queue (Milestone 11) until it passes two
checks:

1. Citation grounding -- every CFR citation that appears in the draft text
   must match one that was actually retrieved from the Knowledge Base for
   this letter (stored on SuspensionLetter.regulatory_citations). This
   catches the LLM inventing or misremembering a citation number instead of
   using only what was retrieved.

2. Case-identity grounding -- the draft must actually reference this case's
   case number and provider NPI. This is a cheap but effective backstop
   against a wrong-case mix-up (e.g. a prompt/response mismatch) reaching a
   human reviewer un-flagged.

This is rule-based, not another LLM call: for a document with real
due-process consequences, a deterministic, auditable check is preferable to
"ask a second model if the first model did a good job."
"""
import re

from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.enums import AuditEventType, LetterStatus
from app.models.suspension_letter import SuspensionLetter
from app.services.audit_service import log_event

# Matches "42 CFR 405.372", "42 C.F.R. 405.372", "42 C.F.R. § 405.372(a)(1)",
# case-insensitively -- capturing just the numeric section so formatting
# noise (periods, section symbols, subsection suffixes) doesn't cause a
# false mismatch against the retrieved citation labels.
_CFR_PATTERN = re.compile(r"42\s*C\.?\s*F\.?\s*R\.?\s*§?\s*(\d+\.\d+)", re.IGNORECASE)


def _canonical_citations(text: str) -> set[str]:
    return {f"42 CFR {section}" for section in _CFR_PATTERN.findall(text)}


def validate_grounding(letter: SuspensionLetter, case: Case) -> tuple[bool, str]:
    issues: list[str] = []

    retrieved = set()
    for c in letter.regulatory_citations or []:
        retrieved |= _canonical_citations(c.get("citation", ""))

    cited_in_draft = _canonical_citations(letter.draft_text)
    ungrounded = cited_in_draft - retrieved
    if ungrounded:
        issues.append(
            "Draft cites regulation(s) not present in the retrieved regulatory "
            "text for this letter: " + ", ".join(sorted(ungrounded))
        )

    if case.case_number not in letter.draft_text:
        issues.append(f"Draft does not mention the case number ({case.case_number}).")
    if case.npi not in letter.draft_text:
        issues.append(f"Draft does not mention the provider's NPI ({case.npi}).")

    passed = not issues
    notes = (
        "All citations and case identifiers verified against source records."
        if passed
        else "; ".join(issues)
    )
    return passed, notes


def apply_grounding_validation(db: Session, letter: SuspensionLetter, case: Case) -> SuspensionLetter:
    passed, notes = validate_grounding(letter, case)
    letter.grounding_check_passed = passed
    letter.grounding_notes = notes
    letter.status = LetterStatus.PENDING_REVIEW if passed else LetterStatus.GROUNDING_FAILED
    db.add(letter)
    db.commit()
    db.refresh(letter)

    log_event(
        db,
        AuditEventType.VALIDATION,
        case_id=case.id,
        letter_id=letter.id,
        detail={"passed": passed, "notes": notes, "resulting_status": letter.status.value},
    )

    return letter
