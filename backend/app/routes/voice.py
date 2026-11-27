from typing import Optional
from fastapi import APIRouter, Form, Query, Response
from fastapi.responses import JSONResponse

from app.config import settings
from app.models import LanguageCode
from app.services.twilio_handler import build_twiml_response

router = APIRouter()


@router.post("/voice/twilio")
async def twilio_voice_webhook(
    SpeechResult: Optional[str] = Form(default=None),
    lang: LanguageCode = Query(default="en"),
) -> Response:
    """Twilio voice IVR webhook; returns 503 when Twilio keys are unset."""
    if not settings.has_twilio:
        return JSONResponse(
            status_code=503,
            content={"status": "key not set"},
        )

    twiml = await build_twiml_response(SpeechResult, lang)
    return Response(content=twiml, media_type="application/xml")
