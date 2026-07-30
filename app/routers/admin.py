"""
Admin-only operational endpoints. Not part of the case/letter domain API --
these trigger one-off infrastructure actions (corpus export) rather than
serving application data.
"""
from fastapi import APIRouter, HTTPException

from app.schemas.suspension_letter import RegulatoryCitation
from app.services.kb_export_service import export_corpus_to_s3
from app.services.regulatory_retrieval_service import retrieve_regulatory_context

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/export-corpus-to-s3")
def export_corpus():
    try:
        keys = export_corpus_to_s3()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"uploaded": len(keys), "keys": keys}


@router.get("/test-retrieval", response_model=list[RegulatoryCitation])
def test_retrieval(query: str, top_k: int = 5):
    """
    Milestone 7 sanity check: hit the Knowledge Base directly with an
    arbitrary query string, independent of the full case-drafting flow
    (Milestone 8), to confirm the KB is synced and retrieval actually works
    before wiring it into letter generation.
    """
    try:
        return retrieve_regulatory_context(query, top_k=top_k)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
