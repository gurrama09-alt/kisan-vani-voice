from fastapi import APIRouter
from app.config import settings

router = APIRouter()


@router.get("/health")
async def get_health() -> dict[str, str]:
    """Return service status and live vs fallback configuration modes."""
    return {
        "status": "ok",
        "data_api": "live" if settings.has_data_api else "demo",
        "llm": "live" if settings.has_llm else "rules",
        "twilio": "configured" if settings.has_twilio else "key not set",
    }
