from typing import Optional
from fastapi import APIRouter, Query

from app.db import add_query_history
from app.models import CompareResponse, LanguageCode, PriceLookupResponse
from app.services.advice import compute_advice
from app.services.prices import compare_markets, lookup_price

router = APIRouter()


@router.get("/prices", response_model=PriceLookupResponse)
async def get_prices(
    crop: str = Query(..., min_length=1),
    market: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    language: LanguageCode = Query(default="en"),
    raw_query: Optional[str] = Query(default=None),
) -> PriceLookupResponse:
    """Look up today's mandi prices and 7-day trend advice for a crop."""
    record, source, message = await lookup_price(crop, market, state)
    if not record:
        return PriceLookupResponse(
            found=False,
            source=source,  # type: ignore[arg-type]
            message=message or "No price found for this crop today",
            record=None,
            advice=None,
        )

    advice = compute_advice(record, language)
    query_label = (raw_query or f"{record.crop} in {record.market}").strip()
    add_query_history(
        raw_query=query_label,
        crop=record.crop,
        market=record.market,
        state=record.state,
        language=language,
        modal_price=record.modal_price,
        advice_action=advice.action,
    )

    return PriceLookupResponse(
        found=True,
        source=source,  # type: ignore[arg-type]
        message=message,
        record=record,
        advice=advice,
    )


@router.get("/compare", response_model=CompareResponse)
async def get_compare(crop: str = Query(..., min_length=1)) -> CompareResponse:
    """Return top 5 markets for the crop sorted by modal price descending."""
    items, source = await compare_markets(crop)
    return CompareResponse(
        crop=crop,
        source=source,  # type: ignore[arg-type]
        markets=items,
    )
