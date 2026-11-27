from fastapi import APIRouter

from app.db import get_recent_history
from app.models import HistoryItem

router = APIRouter()


@router.get("/history", response_model=list[HistoryItem])
async def get_history() -> list[HistoryItem]:
    """Return the last 10 queries persisted in SQLite."""
    rows = get_recent_history(limit=10)
    return [HistoryItem(**row) for row in rows]
