from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_twilio_returns_503_when_keys_missing(monkeypatch) -> None:
    monkeypatch.delenv("TWILIO_ACCOUNT_SID", raising=False)
    monkeypatch.delenv("TWILIO_AUTH_TOKEN", raising=False)

    res = client.post("/api/voice/twilio")
    assert res.status_code == 503
    assert res.json() == {"status": "key not set"}


def test_twilio_returns_gather_and_say_twiml_when_configured(monkeypatch) -> None:
    monkeypatch.setenv("TWILIO_ACCOUNT_SID", "AC123")
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "token123")
    monkeypatch.delenv("DATA_GOV_API_KEY", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    gather_res = client.post("/api/voice/twilio")
    assert gather_res.status_code == 200
    assert "application/xml" in gather_res.headers["content-type"]
    assert '<Gather input="speech"' in gather_res.text

    say_res = client.post(
        "/api/voice/twilio",
        data={"SpeechResult": "Tomato price in Hyderabad"},
    )
    assert say_res.status_code == 200
    assert "<Say" in say_res.text
    assert "Tomato" in say_res.text
