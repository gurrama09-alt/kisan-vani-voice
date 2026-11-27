from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_default_demo_mode(monkeypatch) -> None:
    monkeypatch.delenv("DATA_GOV_API_KEY", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("TWILIO_ACCOUNT_SID", raising=False)
    monkeypatch.delenv("TWILIO_AUTH_TOKEN", raising=False)

    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "data_api": "demo",
        "llm": "rules",
        "twilio": "key not set",
    }
