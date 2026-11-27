from fastapi import APIRouter

from app.models import IntentResponse, QueryRequest
from app.services.intent import extract_intent

router = APIRouter()


@router.post("/query", response_model=IntentResponse)
async def parse_query(payload: QueryRequest) -> IntentResponse:
    """Extract crop, market, state, and language from voice or text query."""
    return await extract_intent(payload.text, payload.language)
