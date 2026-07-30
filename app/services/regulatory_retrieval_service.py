"""
Milestone 7: queries the Bedrock Knowledge Base built from the regulatory
corpus (Milestone 6) and returns grounding citations for a given piece of
case-fact text. This is the RAG step -- Milestone 8's drafting prompt is
built from these citations plus the case facts pulled straight from
Postgres, not from the KB directly.

Same managedSearchConfiguration requirement discovered in the Java version
applies here: this project's Knowledge Base is a Bedrock "managed knowledge
base" (the console's "Quick create" flow), which only accepts
managedSearchConfiguration in retrievalConfiguration -- vectorSearchConfiguration
is for knowledge bases backed by a customer-owned vector store and will be
rejected at request time with "Incompatible configuration" if used here.
"""
from botocore.exceptions import ClientError

from app.core.aws_clients import get_bedrock_agent_runtime_client
from app.core.config import get_settings
from app.schemas.suspension_letter import RegulatoryCitation


def retrieve_regulatory_context(query_text: str, top_k: int = 5) -> list[RegulatoryCitation]:
    settings = get_settings()
    if not settings.bedrock_knowledge_base_id:
        raise ValueError(
            "app.aws.knowledge_base.id / BEDROCK_KNOWLEDGE_BASE_ID is not set. "
            "Create the Knowledge Base in the AWS console first, then set it in .env."
        )

    client = get_bedrock_agent_runtime_client()

    try:
        response = client.retrieve(
            knowledgeBaseId=settings.bedrock_knowledge_base_id,
            retrievalQuery={"text": query_text},
            retrievalConfiguration={
                "managedSearchConfiguration": {"numberOfResults": top_k},
            },
        )
    except ClientError as e:
        # Surface the real AWS error message (e.g. wrong KB id, KB not yet
        # finished syncing) rather than a generic 500 with no context.
        raise RuntimeError(f"Bedrock Knowledge Base retrieval failed: {e}") from e

    citations: list[RegulatoryCitation] = []
    for result in response.get("retrievalResults", []):
        content_text = result.get("content", {}).get("text", "")
        metadata = result.get("metadata") or {}
        citation_label = metadata.get("citation") or metadata.get("title") or "Unknown source"
        score = result.get("score", 0.0)

        citations.append(
            RegulatoryCitation(
                citation=str(citation_label),
                source_excerpt=content_text,
                score=float(score),
            )
        )

    return citations
