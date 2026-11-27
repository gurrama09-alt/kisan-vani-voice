from typing import Optional
from xml.sax.saxutils import escape

from app.models import LanguageCode
from app.services.advice import compute_advice
from app.services.intent import extract_intent
from app.services.prices import lookup_price


TWILIO_LANG_MAP: dict[LanguageCode, str] = {
    "en": "en-IN",
    "hi": "hi-IN",
    "te": "te-IN",
}


async def build_twiml_response(
    speech_result: Optional[str],
    language: LanguageCode = "en",
) -> str:
    """Build TwiML for Twilio <Gather input='speech'> and <Say> responses."""
    twilio_lang = TWILIO_LANG_MAP.get(language, "en-IN")

    if not speech_result or not speech_result.strip():
        return (
            '<?xml version="1.0" encoding="UTF-8"?>'
            "<Response>"
            f'<Gather input="speech" language="{twilio_lang}" speechTimeout="auto" action="/api/voice/twilio" method="POST">'
            f'<Say language="{twilio_lang}">Welcome to KisanVani. Please ask your crop and market price after the beep.</Say>'
            "</Gather>"
            f'<Say language="{twilio_lang}">Could not hear you, please try again later.</Say>'
            "</Response>"
        )

    intent = await extract_intent(speech_result, language)
    if not intent.found or not intent.crop:
        msg = "No price found for this crop today. Please call again and name a crop and market."
        return (
            '<?xml version="1.0" encoding="UTF-8"?>'
            "<Response>"
            f'<Say language="{twilio_lang}">{escape(msg)}</Say>'
            "</Response>"
        )

    record, _, _ = await lookup_price(intent.crop, intent.market, intent.state)
    if not record:
        msg = "No price found for this crop today."
        return (
            '<?xml version="1.0" encoding="UTF-8"?>'
            "<Response>"
            f'<Say language="{twilio_lang}">{escape(msg)}</Say>'
            "</Response>"
        )

    advice = compute_advice(record, intent.language)
    reply_lang = TWILIO_LANG_MAP.get(intent.language, twilio_lang)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<Response>"
        f'<Say language="{reply_lang}">{escape(advice.spoken_text)}</Say>'
        "</Response>"
    )
