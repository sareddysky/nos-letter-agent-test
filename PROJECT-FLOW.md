# Project Flow: How the NOS Letter Agent Was Built

A milestone-by-milestone narrative of the build, in order. Each milestone
was implemented, run locally, and verified before moving to the next.

## M1 -- Scaffold the Python/FastAPI project

Set up the `pyproject.toml`, dependency list, and base FastAPI app skeleton
with a `/health` endpoint. `requires-python` started at `>=3.11` and was
lowered to `>=3.10` once it was confirmed nothing 3.11-only was actually
used, to match the Python version available in the dev environment.

## M2 -- Data model

Defined the SQLAlchemy 2.0 models (`Mapped`/`mapped_column` style): `Case`,
`Complaint`, `Evidence`, `ProviderEnrollment`, plus the Pydantic schemas for
each. `Case.program` and `ProviderEnrollment.practice_address` were widened
from their initial column lengths (`String(20)` and `String(300)`) after a
`StringDataRightTruncation` error surfaced real values like
`"Medicare-Medicaid Dual"` that didn't fit -- fixed to `String(40)` and
`String(500)` respectively, verified against a 500-case synthetic run.

## M3 -- Synthetic data seeder

Built `app/seed/seeder.py` using `Faker` and `random.Random(42)` for
deterministic, idempotent seeding -- standing in for FDOC Box, UCM, BIU,
and PECOS, which aren't accessible outside CMS. Re-running the seeder
against an already-populated database is a no-op.

## M4 -- REST API skeleton

Read endpoints for cases (`GET /cases`, `GET /cases/{id}`), wired into the
FastAPI app with a lifespan hook that creates tables and auto-seeds on
startup if the database is empty.

## M5 -- Bedrock access + boto3 client config

Added `app/core/aws_clients.py` (cached `boto3` client factories for
`bedrock-runtime`, `bedrock-agent-runtime`, and `s3`) and confirmed model
access to `us.anthropic.claude-sonnet-4-5-20250929-v1:0` (a cross-region
inference profile -- the profile-prefixed ID is required; the bare model ID
is rejected).

## M6 -- Regulatory corpus, S3 export, Bedrock Knowledge Base

Pulled real 42 CFR text live from eCFR and Cornell LII (405.370, 405.371,
405.372, 405.374) -- deliberately not written from memory, since legal
citation accuracy matters here. `app/services/kb_export_service.py`
uploads each document plus a metadata sidecar JSON to S3. The Knowledge
Base itself is a **managed** KB, which requires
`retrievalConfiguration.managedSearchConfiguration` rather than
`vectorSearchConfiguration` -- confirmed against real `boto3` API docs
after an initial wrong guess.

## M7 -- RAG retrieval service

`app/services/regulatory_retrieval_service.py` calls the Bedrock Agent
Runtime `Retrieve` API and maps results into `RegulatoryCitation` objects.
`GET /admin/test-retrieval` exists purely to sanity-check this in isolation
before wiring it into drafting.

## M8 -- Letter drafting via Claude (Converse API)

`app/services/letter_drafting_service.py` renders case facts
(`case_fact_renderer.py`), retrieves citations, and calls Claude via the
Converse API with a system prompt that hard-requires every citation to
appear verbatim in retrieved text and every fact to come from the
case-facts block -- never invented, never inferred.

## M9 -- Grounding validation guardrail

`app/services/grounding_validator.py` is a deliberately rule-based (not
LLM-as-judge) validator: regex-extracts citations from the draft and checks
each one was actually retrieved for that letter, and confirms the case
number and provider NPI appear in the text. Chosen over an LLM judge for
auditability in a compliance-sensitive workflow. Sets the letter to
`PENDING_REVIEW` on pass, `GROUNDING_FAILED` on failure.

## M10 -- Audit logging

`app/services/audit_service.py` writes an `AuditLogEntry` for every
`DATA_PULL`, `KB_RETRIEVE`, `LLM_GENERATE`, `VALIDATION`, and
`REVIEW_ACTION` event, synchronously, in the same transaction as the work
it's logging -- not fire-and-forget.

## M11 -- Human review workflow

`app/services/review_service.py` enforces the state machine server-side:
only a `PENDING_REVIEW` letter can be approved or rejected
(`InvalidReviewStateError` -> HTTP 409 otherwise). `GET /letters?status=`
is the reviewer's work queue.
