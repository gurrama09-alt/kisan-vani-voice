import json
from fastapi.testclient import TestClient

from app.main import app
from app.models import HistoryPoint, PriceRecord
from app.services.advice import compute_advice
from app.services.prices import load_sample_prices


client = TestClient(app)


def test_sample_prices_dataset_requirements() -> None:
    records = load_sample_prices()
    assert len(records) >= 60
    crops = {r.crop for r in records}
    states = {r.state for r in records}
    assert len(crops) >= 15
    assert len(states) >= 5
    for rec in records:
        assert len(rec.history_7d) == 7
        assert rec.min_price <= rec.modal_price <= rec.max_price


def test_price_lookup_demo_tomato_hyderabad(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("DATA_GOV_API_KEY", raising=False)
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))

    res = client.get("/api/prices", params={"crop": "Tomato", "market": "Hyderabad", "language": "en"})
    assert res.status_code == 200
    body = res.json()
    assert body["found"] is True
    assert body["source"] == "demo"
    assert body["record"]["crop"] == "Tomato"
    assert body["record"]["market"] == "Hyderabad"
    assert len(body["advice"]["spoken_text"].split()) < 25


def test_advice_thresholds_and_word_count() -> None:
    base_history = [HistoryPoint(date=f"2026-11-2{i}", modal_price=1000) for i in range(1, 8)]

    sell_rec = PriceRecord(
        crop="Tomato", market="Hyderabad", state="Telangana",
        min_price=900, max_price=1200, modal_price=1120, date="2026-11-27",
        history_7d=base_history,
    )
    wait_rec = PriceRecord(
        crop="Onion", market="Nashik", state="Maharashtra",
        min_price=700, max_price=1000, modal_price=850, date="2026-11-27",
        history_7d=base_history,
    )
    stable_rec = PriceRecord(
        crop="Potato", market="Agra", state="Uttar Pradesh",
        min_price=900, max_price=1100, modal_price=1010, date="2026-11-27",
        history_7d=base_history,
    )

    for lang in ("en", "hi", "te"):
        adv_sell = compute_advice(sell_rec, lang)  # type: ignore[arg-type]
        adv_wait = compute_advice(wait_rec, lang)  # type: ignore[arg-type]
        adv_stable = compute_advice(stable_rec, lang)  # type: ignore[arg-type]

        assert adv_sell.action == "Sell today"
        assert adv_wait.action == "Wait 2-3 days"
        assert adv_stable.action == "Price stable"
        assert len(adv_sell.spoken_text.split()) < 25
        assert len(adv_wait.spoken_text.split()) < 25
        assert len(adv_stable.spoken_text.split()) < 25


def test_live_data_gov_api_and_sqlite_cache(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("DATA_GOV_API_KEY", "live-demo-key")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "cache.db"))

    calls = {"count": 0}

    class FakeResp:
        def raise_for_status(self) -> None:
            return None

        def json(self):
            return {
                "records": [
                    {
                        "commodity": "Tomato",
                        "market": "Hyderabad",
                        "state": "Telangana",
                        "min_price": "1900",
                        "max_price": "2600",
                        "modal_price": "2400",
                        "arrival_date": "27/11/2026",
                    }
                ]
            }

    async def fake_get(self, url, **kwargs):
        calls["count"] += 1
        return FakeResp()

    monkeypatch.setattr("httpx.AsyncClient.get", fake_get)

    res1 = client.get("/api/prices", params={"crop": "Tomato", "market": "Hyderabad"})
    assert res1.status_code == 200
    assert res1.json()["source"] == "live"
    assert res1.json()["record"]["modal_price"] == 2400.0
    assert calls["count"] == 1

    # Second call within 6 hours must hit SQLite cache without network call
    res2 = client.get("/api/prices", params={"crop": "Tomato", "market": "Hyderabad"})
    assert res2.status_code == 200
    assert res2.json()["source"] == "live"
    assert calls["count"] == 1
