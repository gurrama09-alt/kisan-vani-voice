from app.models import AdviceAction, AdviceResult, LanguageCode, PriceRecord


DISCLAIMERS: dict[LanguageCode, str] = {
    "en": "Guidance only — verify local mandi rates before selling.",
    "hi": "केवल मार्गदर्शन — बेचने से पहले मंडी भाव की पुष्टि करें।",
    "te": "మార్గదర్శనం మాత్రమే — అమ్మే ముందు మార్కెట్ ధర నిర్ధారించండి.",
}

ACTION_LABELS: dict[AdviceAction, dict[LanguageCode, str]] = {
    "Sell today": {
        "en": "Sell today",
        "hi": "आज बेचें",
        "te": "ఈరోజే అమ్మండి",
    },
    "Wait 2-3 days": {
        "en": "Wait 2-3 days",
        "hi": "2-3 दिन रुकें",
        "te": "2-3 రోజులు ఆగండి",
    },
    "Price stable": {
        "en": "Price stable",
        "hi": "भाव स्थिर है",
        "te": "ధర స్థిరంగా ఉంది",
    },
}


def _truncate_words(text: str, max_words: int = 24) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words])


def compute_advice(record: PriceRecord, language: LanguageCode = "en") -> AdviceResult:
    """Compare today's modal price against 7-day average and generate concise multilingual advice."""
    if record.history_7d:
        avg_7d = sum(point.modal_price for point in record.history_7d) / len(record.history_7d)
    else:
        avg_7d = record.modal_price

    pct_diff = ((record.modal_price - avg_7d) / avg_7d * 100.0) if avg_7d > 0 else 0.0
    rounded_pct = round(abs(pct_diff))

    if pct_diff > 5.0:
        action: AdviceAction = "Sell today"
    elif pct_diff < -5.0:
        action = "Wait 2-3 days"
    else:
        action = "Price stable"

    reasons = {
        "Sell today": {
            "en": f"Today's rate is {rounded_pct}% above the 7-day average (₹{round(avg_7d)}).",
            "hi": f"आज का भाव 7-दिन के औसत (₹{round(avg_7d)}) से {rounded_pct}% ऊपर है।",
            "te": f"ఈరోజు ధర 7 రోజుల సగటు (₹{round(avg_7d)}) కంటే {rounded_pct}% ఎక్కువగా ఉంది.",
        },
        "Wait 2-3 days": {
            "en": f"Today's rate is {rounded_pct}% below the 7-day average (₹{round(avg_7d)}).",
            "hi": f"आज का भाव 7-दिन के औसत (₹{round(avg_7d)}) से {rounded_pct}% नीचे है।",
            "te": f"ఈరోజు ధర 7 రోజుల సగటు (₹{round(avg_7d)}) కంటే {rounded_pct}% తక్కువగా ఉంది.",
        },
        "Price stable": {
            "en": f"Today's rate is close to the 7-day average (₹{round(avg_7d)}).",
            "hi": f"आज का भाव 7-दिन के औसत (₹{round(avg_7d)}) के आसपास स्थिर है।",
            "te": f"ఈరోజు ధర 7 రోజుల సగటు (₹{round(avg_7d)}) దగ్గర స్థిరంగా ఉంది.",
        },
    }

    price_int = round(record.modal_price)
    action_loc = ACTION_LABELS[action][language]

    if language == "hi":
        spoken = f"{record.market} में {record.crop} आज {price_int} रुपये क्विंटल है। {action_loc}।"
    elif language == "te":
        spoken = f"{record.market} లో {record.crop} క్వింటాల్ {price_int} రూపాయలు. {action_loc}."
    else:
        spoken = f"{record.crop} in {record.market} is {price_int} rupees per quintal today. {action_loc}."

    return AdviceResult(
        action=action,
        action_localized=action_loc,
        reason=reasons[action][language],
        disclaimer=DISCLAIMERS[language],
        avg_7d=round(avg_7d, 2),
        pct_diff=round(pct_diff, 2),
        spoken_text=_truncate_words(spoken, 24),
    )
