"""
Milestone 8: drafts a Payment Suspension Letter for a case.

Pipeline: render the case's facts (Milestone 3 data standing in for
UCM/BIU/PECOS/Box) -> retrieve grounding regulatory citations from the
Bedrock Knowledge Base (Milestone 7) -> combine both into a prompt -> call
Claude via Bedrock's Converse API -> persist the draft as a SuspensionLetter
row with status DRAFT.

This is deliberately *not* the final step: the draft is not sent anywhere,
and Milestone 9 adds a grounding-validation pass before a letter is even
eligible for the human review workflow (Milestone 11). A LetterStatus of
DRAFT means "generated, not yet validated."
"""
from pathlib import Path

from botocore.exceptions import ClientError
from sqlalchemy.orm import Session

from app.core.aws_clients import get_bedrock_runtime_client
from app.core.config import get_settings
from app.models.case import Case
from app.models.enums import AuditEventType, LetterStatus
from app.models.suspension_letter import SuspensionLetter
from app.services.audit_service import log_event
from app.services.case_fact_renderer import render_case_facts
from app.services.grounding_validator import apply_grounding_validation
from app.services.regulatory_retrieval_service import retrieve_regulatory_context

_TEMPLATE_PATH = (
    Path(__file__).resolve().parent.parent.parent / "corpus" / "templates" / "nos-letter-structure-guide.txt"
)
_LETTER_STRUCTURE_GUIDE = _TEMPLATE_PATH.read_text(encoding="utf-8")

SYSTEM_PROMPT = f"""You are drafting a Medicare Payment Suspension Letter (Notice of
Suspension / NOS letter) for CMS program integrity staff. This draft will be
reviewed and edited by a human CMS official before anything is sent -- you
are producing a first draft for their review, not a final document.

Follow this structure exactly:

{_LETTER_STRUCTURE_GUIDE}

Hard rules:
1. Every regulatory citation you use MUST come from the "RETRIEVED
   REGULATORY TEXT" block provided in the user message. Never cite a CFR
   section, subsection, or any other legal authority that does not appear
   verbatim in that block. If the retrieved text doesn't cover something
   the structure calls for, write "[regulatory basis not found in retrieved
   text -- reviewer to confirm]" instead of guessing.
2. Every factual claim about the case (dates, dollar amounts, allegations,
   evidence, provider identity) MUST come from the "CASE FACTS" block. Do
   not invent or infer facts not present there.
3. Write in a formal, factual, non-inflammatory tone appropriate for an
   official CMS communication.
4. Cite regulations in exactly this format: "42 CFR 405.372" -- no section
   symbols, no periods inside "CFR", no other punctuation variants. This
   letter is passed through an automated grounding check after drafting
   that matches citations by this exact pattern; a differently-formatted
   citation will be (incorrectly) flagged as unverified even if it's
   correct, so format consistency matters here.
5. Output only the letter text itself -- no preamble, no explanation, no
   markdown formatting."""


def draft_letter_for_case(db: Session, case: Case, top_k_citations: int = 5) -> SuspensionLetter:
    settings = get_settings()

    fact_text = render_case_facts(case)
    log_event(
        db,
        AuditEventType.DATA_PULL,
        case_id=case.id,
        detail={
            "case_number": case.case_number,
            "npi": case.npi,
            "complaint_count": len(case.complaints),
            "evidence_count": len(case.evidence_items),
            "has_enrollment_record": case.enrollment is not None,
        },
    )

    retrieval_query = (
        f"Basis and procedure for suspension of Medicare payment due to {case.scheme_type}. "
        f"{case.summary_of_allegations}"
    )
    citations = retrieve_regulatory_context(retrieval_query, top_k=top_k_citations)
    log_event(
        db,
        AuditEventType.KB_RETRIEVE,
        case_id=case.id,
        detail={
            "knowledge_base_id": settings.bedrock_knowledge_base_id,
            "query": retrieval_query,
            "top_k": top_k_citations,
            "citations_retrieved": [c.citation for c in citations],
        },
    )

    if citations:
        citations_block = "\n\n".join(f"[{c.citation}]\n{c.source_excerpt}" for c in citations)
    else:
        citations_block = "(No regulatory citations were retrieved -- do not cite any CFR provision.)"

    user_message = (
        f"CASE FACTS:\n{fact_text}\n\n"
        f"RETRIEVED REGULATORY TEXT:\n{citations_block}\n\n"
        f"Draft the Payment Suspension Letter now."
    )

    client = get_bedrock_runtime_client()
    try:
        response = client.converse(
            modelId=settings.bedrock_chat_model,
            system=[{"text": SYSTEM_PROMPT}],
            messages=[{"role": "user", "content": [{"text": user_message}]}],
            inferenceConfig={"maxTokens": 2000, "temperature": 0.2},
        )
    except ClientError as e:
        raise RuntimeError(f"Bedrock letter generation failed: {e}") from e

    content_blocks = response.get("output", {}).get("message", {}).get("content", [])
    draft_text = "".join(block.get("text", "") for block in content_blocks).strip()

    if not draft_text:
        raise RuntimeError("Bedrock returned an empty draft (check model access / inference profile).")

    letter = SuspensionLetter(
        case_id=case.id,
        status=LetterStatus.DRAFT,
        draft_text=draft_text,
        regulatory_citations=[c.model_dump() for c in citations],
    )
    db.add(letter)
    db.commit()
    db.refresh(letter)

    log_event(
        db,
        AuditEventType.LLM_GENERATE,
        case_id=case.id,
        letter_id=letter.id,
        detail={
            "model_id": settings.bedrock_chat_model,
            "draft_char_count": len(draft_text),
            "citations_offered": [c.citation for c in citations],
        },
    )

    # Milestone 9: a letter is never left at plain DRAFT -- it's immediately
    # run through the grounding check, which moves it to either
    # PENDING_REVIEW (safe to show a human) or GROUNDING_FAILED (blocked).
    return apply_grounding_validation(db, letter, case)
