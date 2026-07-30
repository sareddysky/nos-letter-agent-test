"""
Renders a fully-loaded Case ORM object into a plain-text fact pattern.

This text is used two ways in Milestone 8: as the Knowledge Base retrieval
query (so regulatory citations retrieved are relevant to this case's
specific scheme type and posture), and as the case-facts block in the
drafting prompt sent to Claude. Keeping one renderer for both uses means
the LLM only ever sees facts that are actually in the case record --
there's no separate, possibly-inconsistent summarization step.
"""
from app.models.case import Case


def render_case_facts(case: Case) -> str:
    lines = [
        f"Case Number: {case.case_number}",
        f"Program: {case.program}",
        f"Provider/Supplier: {case.provider_name} (NPI {case.npi})",
        f"Specialty: {case.specialty}",
        f"Case Status: {case.status.value}",
        f"Opened: {case.opened_date.isoformat()}",
    ]
    if case.biu_referral_date:
        lines.append(f"BIU Referral Date: {case.biu_referral_date.isoformat()}")
    lines.append(f"Alleged Scheme Type: {case.scheme_type}")
    lines.append(f"Summary of Allegations: {case.summary_of_allegations}")

    if case.enrollment:
        e = case.enrollment
        lines += [
            "",
            "PECOS Enrollment Record:",
            f"  Legal Business Name: {e.legal_business_name}",
            f"  Provider Type: {e.provider_type}",
            f"  Medicare ID (PTAN): {e.medicare_id}",
            f"  Practice Address: {e.practice_address}",
            f"  Enrollment Status: {e.enrollment_status.value}",
            f"  Enrollment Date: {e.enrollment_date.isoformat()}",
        ]

    if case.complaints:
        lines.append("")
        lines.append("Complaints on Record (source: UCM):")
        for c in case.complaints:
            lines.append(f"  - [{c.source.value}, {c.complaint_date.isoformat()}] {c.description}")

    if case.evidence_items:
        lines.append("")
        lines.append("Evidence on Record (source: BIU / FDOC Box):")
        for ev in case.evidence_items:
            lines.append(
                f"  - [{ev.evidence_type.value}, {ev.collected_date.isoformat()}, "
                f"Box doc {ev.box_document_id}] {ev.description}"
            )

    return "\n".join(lines)
