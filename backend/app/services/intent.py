import json
import re
from typing import Optional

import httpx

from app.config import settings
from app.models import IntentResponse, LanguageCode


# 30 crops with English, Hindi (Devanagari + transliterated), and Telugu (script + transliterated)
CROP_ALIASES: dict[str, list[str]] = {
    "Tomato": ["tomato", "tomatoes", "टमाटर", "tamatar", "టమాటా", "టమోటా", "tamata", "tamota"],
    "Onion": ["onion", "onions", "प्याज", "प्याज़", "pyaz", "pyaj", "ఉల్లిపాయ", "ఉల్లి", "ullipaya", "ulli"],
    "Potato": ["potato", "potatoes", "आलू", "aloo", "alu", "బంగాళాదుంప", "ఆలుగడ్డ", "bangaladumpa", "alugadda"],
    "Rice": ["rice", "paddy", "चावल", "धान", "chawal", "dhan", "బియ్యం", "వరి", "biyyam", "vari"],
    "Wheat": ["wheat", "गेहूं", "गेहूँ", "gehu", "gehun", "గోధుమలు", "గోధుమ", "godhumalu", "godhuma"],
    "Cotton": ["cotton", "कपास", "kapas", "పత్తి", "patti"],
    "Maize": ["maize", "corn", "मक्का", "मकई", "makka", "makai", "మొక్కజొన్న", "mokkajonna"],
    "Chilli": ["chilli", "chili", "chillies", "मिर्च", "लाल मिर्च", "हरी मिर्च", "mirch", "mirchi", "మిరప", "మిర్చి", "mirapa"],
    "Turmeric": ["turmeric", "हल्दी", "haldi", "పసుపు", "pasupu"],
    "Soybean": ["soybean", "soyabean", "सोयाबीन", "సోయాబీన్"],
    "Groundnut": ["groundnut", "peanut", "मूंगफली", "moongfali", "mungfali", "వేరుశనగ", "పల్లీలు", "verusanaga", "pallilu"],
    "Banana": ["banana", "bananas", "केला", "kela", "అరటి", "arati"],
    "Brinjal": ["brinjal", "eggplant", "बैंगन", "baingan", "వంకాయ", "vankaya"],
    "Okra": ["okra", "ladies finger", "lady finger", "भिंडी", "bhindi", "బెండకాయ", "bendakaya"],
    "Cabbage": ["cabbage", "पत्ता गोभी", "बंद गोभी", "patta gobhi", "band gobhi", "క్యాబేజీ"],
    "Garlic": ["garlic", "लहसुन", "lahsun", "lehsun", "వెల్లుల్లి", "vellulli"],
    "Ginger": ["ginger", "अदरक", "adrak", "అల్లం", "allam"],
    "Sugarcane": ["sugarcane", "गन्ना", "ganna", "చెరకు", "cheraku"],
    "Mustard": ["mustard", "सरसों", "sarson", "ఆవాలు", "avalu"],
    "Bajra": ["bajra", "pearl millet", "बाजरा", "సజ్జలు", "sajjalu"],
    "Jowar": ["jowar", "sorghum", "ज्वार", "జొన్నలు", "jonna"],
    "Ragi": ["ragi", "finger millet", "रागी", "రాగులు", "ragulu"],
    "Tur Dal": ["tur dal", "toor dal", "pigeon pea", "अरहर", "तूर", "arhar", "కందులు", "kandulu"],
    "Chana": ["chana", "chickpea", "bengal gram", "चना", "శనగలు", "senagalu"],
    "Moong": ["moong", "green gram", "मूंग", "పెసలు", "pesalu"],
    "Mango": ["mango", "mangoes", "आम", "aam", "మామిడి", "mamidi"],
    "Apple": ["apple", "apples", "सेब", "seb", "ఆపిల్"],
    "Lemon": ["lemon", "lime", "नींबू", "nimbu", "నిమ్మకాయ", "nimmakaya"],
    "Cauliflower": ["cauliflower", "फूलगोभी", "phool gobhi", "కాలీఫ్లవర్"],
    "Carrot": ["carrot", "carrots", "गाजर", "gajar", "క్యారెట్"],
}

# 20 major Indian agricultural markets mapped to state and multilingual aliases
MARKET_INFO: dict[str, dict[str, object]] = {
    "Hyderabad": {"state": "Telangana", "aliases": ["hyderabad", "हैदराबाद", "హైదరాబాద్"]},
    "Bowenpally": {"state": "Telangana", "aliases": ["bowenpally", "boyanpally", "बोवेनपल्ली", "బోయినపల్లి"]},
    "Warangal": {"state": "Telangana", "aliases": ["warangal", "वारंगल", "వరంగల్"]},
    "Karimnagar": {"state": "Telangana", "aliases": ["karimnagar", "करीमनगर", "కరీంనగర్"]},
    "Nizamabad": {"state": "Telangana", "aliases": ["nizamabad", "निजामाबाद", "నిజామాబాదు"]},
    "Guntur": {"state": "Andhra Pradesh", "aliases": ["guntur", "गुंटूर", "గుంటూరు"]},
    "Vijayawada": {"state": "Andhra Pradesh", "aliases": ["vijayawada", "विजयवाड़ा", "విజయవాడ"]},
    "Kurnool": {"state": "Andhra Pradesh", "aliases": ["kurnool", "कुरनूल", "కర్నూలు"]},
    "Visakhapatnam": {"state": "Andhra Pradesh", "aliases": ["visakhapatnam", "vizag", "विशाखापत्तनम", "విశాఖపట్నం"]},
    "Pune": {"state": "Maharashtra", "aliases": ["pune", "poona", "पुणे", "పుణె"]},
    "Nashik": {"state": "Maharashtra", "aliases": ["nashik", "nasik", "नासिक", "నాసిక్"]},
    "Lasalgaon": {"state": "Maharashtra", "aliases": ["lasalgaon", "लासलगांव", "లాసల్‌గావ్"]},
    "Nagpur": {"state": "Maharashtra", "aliases": ["nagpur", "नागपुर", "నాగ్‌పూర్"]},
    "Mumbai": {"state": "Maharashtra", "aliases": ["mumbai", "vashi", "bombay", "मुंबई", "ముంబై"]},
    "Bengaluru": {"state": "Karnataka", "aliases": ["bengaluru", "bangalore", "बेंगलुरु", "బెంగళూరు"]},
    "Kolar": {"state": "Karnataka", "aliases": ["kolar", "कोलार", "కోలార్"]},
    "Hubballi": {"state": "Karnataka", "aliases": ["hubballi", "hubli", "हुबली", "హుబ్బళ్లి"]},
    "Lucknow": {"state": "Uttar Pradesh", "aliases": ["lucknow", "लखनऊ", "లక్నో"]},
    "Agra": {"state": "Uttar Pradesh", "aliases": ["agra", "आगरा", "ఆగ్రా"]},
    "Kanpur": {"state": "Uttar Pradesh", "aliases": ["kanpur", "कानपुर", "కాన్పూర్"]},
}

STATE_ALIASES: dict[str, list[str]] = {
    "Telangana": ["telangana", "तेलंगाना", "తెలంగాణ"],
    "Andhra Pradesh": ["andhra pradesh", "andhra", "आंध्र प्रदेश", "ఆంధ్రప్రదేశ్"],
    "Maharashtra": ["maharashtra", "महाराष्ट्र", "మహారాష్ట్ర"],
    "Karnataka": ["karnataka", "कर्नाटक", "కర్ణాటక"],
    "Uttar Pradesh": ["uttar pradesh", "up", "उत्तर प्रदेश", "ఉత్తర ప్రదేశ్"],
}


def detect_script_language(text: str, default_lang: LanguageCode) -> LanguageCode:
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    if re.search(r"[\u0C00-\u0C7F]", text):
        return "te"
    return default_lang


def _alias_matches(normalized_text: str, alias: str) -> bool:
    alias_lower = alias.lower()
    if alias_lower.isascii():
        pattern = r"(?<![a-z0-9])" + re.escape(alias_lower) + r"(?![a-z0-9])"
        return bool(re.search(pattern, normalized_text))
    return alias_lower in normalized_text


def _match_canonical(normalized_text: str, mapping: dict[str, list[str]]) -> Optional[str]:
    candidates: list[tuple[int, str]] = []
    for canonical, aliases in mapping.items():
        for alias in aliases:
            if _alias_matches(normalized_text, alias):
                candidates.append((len(alias), canonical))
    if not candidates:
        return None
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def rule_based_extract(text: str, language: LanguageCode = "en") -> IntentResponse:
    """Extract crop, market, state, and language using multilingual dictionaries."""
    cleaned = re.sub(r"[?!.,।]+", " ", text.strip().lower())
    detected_lang = detect_script_language(text, language)

    crop = _match_canonical(cleaned, CROP_ALIASES)

    market_map = {k: v["aliases"] for k, v in MARKET_INFO.items()}  # type: ignore[misc]
    market = _match_canonical(cleaned, market_map)  # type: ignore[arg-type]

    state: Optional[str] = None
    if market and market in MARKET_INFO:
        state = str(MARKET_INFO[market]["state"])
    else:
        state = _match_canonical(cleaned, STATE_ALIASES)

    return IntentResponse(
        crop=crop,
        market=market,
        state=state,
        language=detected_lang,
        mode="rules",
        found=bool(crop),
        raw_query=text,
    )


def _normalize_crop_name(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    lower = name.strip().lower()
    for canonical, aliases in CROP_ALIASES.items():
        if lower == canonical.lower() or lower in [a.lower() for a in aliases]:
            return canonical
    return name.strip().title()


def _normalize_market_name(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    lower = name.strip().lower()
    for canonical, info in MARKET_INFO.items():
        aliases = [a.lower() for a in info["aliases"]]  # type: ignore[attr-defined]
        if lower == canonical.lower() or lower in aliases:
            return canonical
    return name.strip().title()


async def extract_intent(text: str, language: LanguageCode = "en") -> IntentResponse:
    """Extract intent via configured LLM with automatic fallback to rule-based matching."""
    fallback = rule_based_extract(text, language)
    if not settings.has_llm:
        return fallback

    system_prompt = (
        "Extract Indian mandi query entities as strict JSON with keys: "
        '{"crop": string|null, "market": string|null, "state": string|null, '
        '"language": "en"|"hi"|"te"}. Use English canonical names for crop, market, and state.'
    )
    payload = {
        "model": settings.llm_model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Language hint: {language}. Query: {text}"},
        ],
    }
    headers = {
        "Authorization": f"Bearer {settings.llm_api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(
                f"{settings.llm_base_url}/chat/completions",
                json=payload,
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)

        crop = _normalize_crop_name(parsed.get("crop")) or fallback.crop
        market = _normalize_market_name(parsed.get("market")) or fallback.market
        state = parsed.get("state") or (
            str(MARKET_INFO[market]["state"]) if market and market in MARKET_INFO else fallback.state
        )
        lang_val = parsed.get("language")
        final_lang: LanguageCode = lang_val if lang_val in ("en", "hi", "te") else fallback.language

        return IntentResponse(
            crop=crop,
            market=market,
            state=state,
            language=final_lang,
            mode="live",
            found=bool(crop),
            raw_query=text,
        )
    except Exception:
        return fallback
