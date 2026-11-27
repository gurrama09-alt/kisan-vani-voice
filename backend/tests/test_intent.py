from fastapi.testclient import TestClient

from app.main import app
from app.services.intent import CROP_ALIASES, MARKET_INFO


client = TestClient(app)


def test_dictionaries_meet_minimum_coverage() -> None:
    assert len(CROP_ALIASES) >= 30
    assert len(MARKET_INFO) >= 20


def test_intent_english_tomato_hyderabad(monkeypatch) -> None:
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    res = client.post(
        "/api/query",
        json={"text": "Tomato price in Hyderabad today?", "language": "en"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["found"] is True
    assert body["crop"] == "Tomato"
    assert body["market"] == "Hyderabad"
    assert body["state"] == "Telangana"
    assert body["mode"] == "rules"


def test_intent_hindi_and_telugu_matching(monkeypatch) -> None:
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    res_hi = client.post(
        "/api/query",
        json={"text": "नासिक में प्याज का भाव क्या है", "language": "hi"},
    )
    assert res_hi.status_code == 200
    assert res_hi.json()["crop"] == "Onion"
    assert res_hi.json()["market"] == "Nashik"
    assert res_hi.json()["state"] == "Maharashtra"

    res_te = client.post(
        "/api/query",
        json={"text": "గుంటూరు లో మిర్చి ధర ఎంత", "language": "te"},
    )
    assert res_te.status_code == 200
    assert res_te.json()["crop"] == "Chilli"
    assert res_te.json()["market"] == "Guntur"
    assert res_te.json()["state"] == "Andhra Pradesh"


def test_intent_unknown_query_returns_not_found(monkeypatch) -> None:
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    res = client.post("/api/query", json={"text": "xyz", "language": "en"})
    assert res.status_code == 200
    assert res.json()["found"] is False
    assert res.json()["crop"] is None


def test_intent_llm_live_and_fallback_on_error(monkeypatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test-key")

    class FakeResp:
        def raise_for_status(self) -> None:
            raise RuntimeError("upstream down")

    async def fake_post(self, url, **kwargs):
        return FakeResp()

    monkeypatch.setattr("httpx.AsyncClient.post", fake_post)
    res = client.post(
        "/api/query",
        json={"text": "tomato price in hyderabad", "language": "en"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["found"] is True
    assert body["crop"] == "Tomato"
    assert body["mode"] == "rules"


def test_intent_llm_live_json_success(monkeypatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test-key")

    class FakeOkResp:
        def raise_for_status(self) -> None:
            return None

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": '{"crop":"Onion","market":"Nashik","state":"Maharashtra","language":"hi"}'
                        }
                    }
                ]
            }

    async def fake_post(self, url, **kwargs):
        return FakeOkResp()

    monkeypatch.setattr("httpx.AsyncClient.post", fake_post)
    res = client.post(
        "/api/query",
        json={"text": "nasik pyaz rate", "language": "hi"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["found"] is True
    assert body["crop"] == "Onion"
    assert body["market"] == "Nashik"
    assert body["state"] == "Maharashtra"
    assert body["mode"] == "live"
