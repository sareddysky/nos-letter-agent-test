# NOS Letter Agent

AI-assisted drafting tool for CMS Payment Suspension (Notice of Suspension /
NOS) Letters. Pulls case data from source-system stand-ins, grounds
regulatory language via a Bedrock Knowledge Base (RAG), and presents a
validated draft for human review before anything is sent.

Business requirement this project implements: *"Provide an automated,
AI/ML-powered tool that drafts Payment Suspension Letters by pulling data
from integrated sources (FDOC Box, UCM, BIU, PECOS), applying regulatory
language via Retrieval-Augmented Generation, and presenting a validated
draft to CMS staff for final human review and approval."*

## Why this exists / what it isn't

This is a portfolio project. Real access to FDOC Box, UCM, BIU, and PECOS
isn't available outside CMS, so a deterministic synthetic-data seeder
(`app/seed/seeder.py`, seeded with `random.Random(42)`) stands in for those
systems -- same shape of data (case metadata, complaints, evidence,
provider enrollment), generated instead of pulled. Everything downstream of
that seed step -- the RAG retrieval, the drafting, the grounding
validation, the audit trail, the review workflow -- is real, working code
against real AWS Bedrock APIs, not mocked.

## Architecture

```
Source Systems (synthetic) -> Case Service (FastAPI + Postgres)
   -> Knowledge Base (Bedrock RAG, live eCFR/Cornell LII regulatory text)
   -> Claude (Bedrock Converse API) -> Grounding Validator -> Human Review
```

Two interfaces reach that same pipeline: the REST API directly
(`POST /cases/{id}/letters/draft`), and a Strands agent deployed to Amazon
Bedrock AgentCore Runtime (Milestone 12) that calls the same services as
tools. See `docs/ARCHITECTURE.md` for the full diagram-level writeup and
`docs/PROJECT-FLOW.md` for how it was built, milestone by milestone.

## Tech stack

- **API**: FastAPI, Pydantic v2 / pydantic-settings
- **Data**: PostgreSQL 16 (via `docker-compose`), SQLAlchemy 2.0 (`Mapped`/`mapped_column`)
- **AI**: AWS Bedrock -- Claude via the Converse API, Bedrock Knowledge Bases (managed) for RAG, direct `boto3` calls (no abstraction framework)
- **Agentic interface**: Strands Agents SDK + Amazon Bedrock AgentCore Runtime
- **Synthetic data**: `Faker`, deterministic seeding

## Project structure

```
app/
  core/            settings, DB session, boto3 client factories
  models/          SQLAlchemy entities (Case, Complaint, Evidence,
                   ProviderEnrollment, SuspensionLetter, AuditLogEntry)
  schemas/         Pydantic request/response models
  routers/         REST endpoints (cases, letters, admin, audit)
  services/        the actual pipeline -- retrieval, drafting, grounding,
                   audit, review
  seed/            synthetic data generator
corpus/
  regulatory/      real 42 CFR text (405.370, .371, .372, .374), fetched
                   live from eCFR / Cornell LII, not written from memory
  templates/       letter-structure guide used in the system prompt
agent_runtime.py  Milestone 12 AgentCore entrypoint (legacy toolkit)
deploy/agentcore/ Milestone 13 entrypoint + config for the @aws/agentcore CLI
docs/
  PROJECT-FLOW.md  milestone-by-milestone build narrative
  ARCHITECTURE.md  architecture writeup
  DEPLOYMENT.md    Milestone 13 deployment runbook
```

## Running it locally

### 1. Start Postgres

```bash
docker compose up -d
```

Runs Postgres 16 on `localhost:5433` (not 5432, to avoid colliding with
other local projects), database `nosletters`, user `nosuser`.

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -e .
```

Requires Python 3.10+.

### 3. Configure environment

```bash
cp .env.example .env
```

At minimum, after you've created a Bedrock Knowledge Base and S3 bucket
(Milestone 6), set `BEDROCK_KNOWLEDGE_BASE_ID` and `KB_S3_BUCKET_NAME` in
`.env`. `DATABASE_URL`, `AWS_REGION`, and `BEDROCK_CHAT_MODEL` already have
working defaults for local dev (see `app/core/config.py`).

AWS credentials themselves are picked up the standard `boto3` way (shared
credentials file, environment variables, or an assumed role) -- they are
not part of this app's own `.env`.

### 4. Run the API

```bash
uvicorn app.main:app --reload --port 8000
```

On first startup, tables are created and the database is auto-seeded with
100 synthetic cases (`SEED_ENABLED`/`SEED_CASE_COUNT` in `.env` control
this). Swagger UI: `http://localhost:8000/docs`.

### 5. Export the regulatory corpus and confirm retrieval

```bash
curl -X POST http://localhost:8000/admin/export-corpus-to-s3
curl "http://localhost:8000/admin/test-retrieval?query=suspension+of+payment"
```

The second call only returns results once the Knowledge Base has finished
syncing the S3 data source in the AWS console.

### 6. Draft and review a letter

```bash
curl -X POST http://localhost:8000/cases/1/letters/draft
curl "http://localhost:8000/letters?status=PENDING_REVIEW"
curl -X POST http://localhost:8000/letters/1/review \
  -H "Content-Type: application/json" \
  -d '{"action": "approve", "reviewer": "jsmith", "notes": "Looks good."}'
```

## REST API reference

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/cases` | List cases (paginated) |
| GET | `/cases/{id}` | Case detail: complaints, evidence, enrollment |
| POST | `/cases/{id}/letters/draft` | Run the full drafting pipeline for a case |
| GET | `/cases/{id}/letters` | Letters drafted for a case |
| GET | `/letters/{id}` | A single letter |
| POST | `/letters/{id}/validate` | Re-run the grounding check on an existing letter |
| GET | `/letters?status=` | Review queue (filterable by status) |
| POST | `/letters/{id}/review` | Approve/reject a `PENDING_REVIEW` letter |
| GET | `/cases/{id}/audit-log` | Audit trail for a case |
| GET | `/letters/{id}/audit-log` | Audit trail for a letter |
| POST | `/admin/export-corpus-to-s3` | Push the regulatory corpus + metadata to S3 |
| GET | `/admin/test-retrieval?query=` | Sanity-check Knowledge Base retrieval directly |
| GET | `/health` | Health check |
