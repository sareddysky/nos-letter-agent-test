"""
Milestone 6: exports the local regulatory corpus (corpus/regulatory/*.txt,
corpus/templates/*.txt) to S3 -- the data source a Bedrock Knowledge Base
ingests and embeds. Same role as KnowledgeBaseExportService in the Java
version, just exporting a fixed regulatory corpus here instead of dynamic
case records, since in this project RAG is used to ground *regulatory
language*, not to retrieve similar cases (case facts are pulled straight
from Postgres and rendered into the drafting prompt in Milestone 8).

Each .txt file gets a `<key>.metadata.json` sidecar next to it in S3 --
Bedrock Knowledge Bases read these automatically and surface the attributes
back on every retrieval result, so RegulatoryRetrievalService (Milestone 7)
can report exactly which citation a piece of grounding text came from.
"""
import json
from pathlib import Path

from app.core.aws_clients import get_s3_client
from app.core.config import get_settings

CORPUS_DIR = Path(__file__).resolve().parent.parent.parent / "corpus"


def _parse_header(text: str) -> dict:
    """Pulls CITATION: / TITLE: lines off the top of a corpus file, if present."""
    citation = None
    title = None
    for line in text.splitlines()[:5]:
        if line.startswith("CITATION:"):
            citation = line.removeprefix("CITATION:").strip()
        elif line.startswith("TITLE:"):
            title = line.removeprefix("TITLE:").strip()
    return {"citation": citation, "title": title}


def export_corpus_to_s3() -> list[str]:
    settings = get_settings()
    if not settings.kb_s3_bucket_name:
        raise ValueError(
            "app.aws.s3.bucket_name / KB_S3_BUCKET_NAME is not set. "
            "Create the S3 bucket in the AWS console first, then set it in .env."
        )

    s3 = get_s3_client()
    uploaded_keys: list[str] = []

    for file_path in sorted(CORPUS_DIR.rglob("*.txt")):
        relative = file_path.relative_to(CORPUS_DIR)
        key = f"corpus/{relative.as_posix()}"
        text = file_path.read_text(encoding="utf-8")
        header = _parse_header(text)

        s3.put_object(Bucket=settings.kb_s3_bucket_name, Key=key, Body=text.encode("utf-8"))

        metadata = {
            "metadataAttributes": {
                "citation": header["citation"] or relative.stem,
                "title": header["title"] or relative.stem,
                "docType": relative.parts[0],  # "regulatory" or "templates"
            }
        }
        s3.put_object(
            Bucket=settings.kb_s3_bucket_name,
            Key=f"{key}.metadata.json",
            Body=json.dumps(metadata).encode("utf-8"),
            ContentType="application/json",
        )
        uploaded_keys.append(key)

    return uploaded_keys
