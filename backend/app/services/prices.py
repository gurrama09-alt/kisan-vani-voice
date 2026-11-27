import asyncio
import json
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Optional

import httpx

from app.config import DATA_FILE, settings
from app.db import get_cached_price, set_cached_price
from app.models import CompareMarketItem, HistoryPoint, PriceRecord

DATA_GOV_RESOURCE_URL = (
    "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
)


@lru_cache(maxsize=1)
def load_sample_prices() -> list[PriceRecord]:
    """Load bundled realistic demo mandi prices from disk."""
    with open(DATA_FILE, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    return [PriceRecord(**item) for item in raw]


def _find_demo_record(
    crop: str,
    market: Optional[str] = None,
    state: Optional[str] = None,
) -> Optional[PriceRecord]:
    records = load_sample_prices()
    crop_l = crop.strip().lower()
    crop_matches = [r for r in records if r.crop.lower() == crop_l]
    if not crop_matches:
        return None

    if market:
        market_l = market.strip().lower()
        for rec in crop_matches:
            if rec.market.lower() == market_l:
                return rec

    if state:
        state_l = state.strip().lower()
        for rec in crop_matches:
            if rec.state.lower() == state_l:
                return rec

    return crop_matches[0]


def _parse_float(value: object, default: float = 0.0) -> float:
    try:
        return float(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return default


def _build_synthetic_history(date_str: str, modal_price: float) -> list[HistoryPoint]:
    try:
        base_dt = datetime.strptime(date_str, "%d/%m/%Y")
    except ValueError:
        try:
            base_dt = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            base_dt = datetime.utcnow()

    points: list[HistoryPoint] = []
    for offset in range(6, -1, -1):
        d = (base_dt - timedelta(days=offset)).strftime("%Y-%m-%d")
        points.append(HistoryPoint(date=d, modal_price=round(modal_price, 2)))
    return points


async def _fetch_live_agmarknet(
    crop: str,
    market: Optional[str] = None,
    state: Optional[str] = None,
) -> Optional[PriceRecord]:
    cache_key = f"agmarknet|{crop.lower()}|{(market or '').lower()}|{(state or '').lower()}"
    cached = get_cached_price(cache_key, ttl_hours=6)
    if cached:
        return PriceRecord(**cached)

    params: dict[str, str | int] = {
        "api-key": settings.data_gov_api_key,
        "format": "json",
        "limit": 10,
        "filters[commodity]": crop,
    }
    if market:
        params["filters[market]"] = market
    if state:
        params["filters[state]"] = state

    last_exc: Optional[Exception] = None
    async with httpx.AsyncClient(timeout=6.0) as client:
        for attempt in range(2):
            try:
                resp = await client.get(DATA_GOV_RESOURCE_URL, params=params)
                resp.raise_for_status()
                payload = resp.json()
                rows = payload.get("records") or []
                if not rows:
                    return None
                top = rows[0]
                modal_p = _parse_float(top.get("modal_price"))
                if modal_p <= 0:
                    return None
                min_p = _parse_float(top.get("min_price"), modal_p * 0.85)
                max_p = _parse_float(top.get("max_price"), modal_p * 1.15)
                arrival_date = str(top.get("arrival_date") or datetime.utcnow().strftime("%Y-%m-%d"))

                demo_ref = _find_demo_record(crop, market, state)
                history = (
                    demo_ref.history_7d[:-1] + [HistoryPoint(date=arrival_date, modal_price=modal_p)]
                    if demo_ref and len(demo_ref.history_7d) == 7
                    else _build_synthetic_history(arrival_date, modal_p)
                )

                record = PriceRecord(
                    crop=str(top.get("commodity") or crop),
                    market=str(top.get("market") or market or "Local Mandi"),
                    state=str(top.get("state") or state or "India"),
                    min_price=min_p,
                    max_price=max_p,
                    modal_price=modal_p,
                    unit="Rs/Quintal",
                    date=arrival_date,
                    history_7d=history,
                )
                set_cached_price(cache_key, record.model_dump())
                return record
            except Exception as exc:
                last_exc = exc
                if attempt == 0:
                    await asyncio.sleep(0.25)

    if last_exc:
        return None
    return None


async def lookup_price(
    crop: str,
    market: Optional[str] = None,
    state: Optional[str] = None,
) -> tuple[Optional[PriceRecord], str, Optional[str]]:
    """Return (PriceRecord, source='live'|'demo', fallback_message)."""
    if settings.has_data_api:
        live_record = await _fetch_live_agmarknet(crop, market, state)
        if live_record:
            return live_record, "live", None
        demo_fallback = _find_demo_record(crop, market, state)
        if demo_fallback:
            return demo_fallback, "demo", "Live API unavailable or empty; showing demo prices."
        return None, "demo", "No price found for this crop today"

    demo_record = _find_demo_record(crop, market, state)
    if demo_record:
        return demo_record, "demo", "Demo data: key not set"
    return None, "demo", "No price found for this crop today"


async def compare_markets(crop: str) -> tuple[list[CompareMarketItem], str]:
    """Return up to 5 markets for the crop sorted descending by modal_price."""
    records = load_sample_prices()
    crop_l = crop.strip().lower()
    matching = [r for r in records if r.crop.lower() == crop_l]
    matching.sort(key=lambda r: r.modal_price, reverse=True)
    top5 = matching[:5]

    items = [
        CompareMarketItem(
            crop=rec.crop,
            market=rec.market,
            state=rec.state,
            min_price=rec.min_price,
            max_price=rec.max_price,
            modal_price=rec.modal_price,
            date=rec.date,
            is_best=(idx == 0),
        )
        for idx, rec in enumerate(top5)
    ]
    source = "live" if settings.has_data_api else "demo"
    return items, source
