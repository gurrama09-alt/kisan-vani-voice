from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_compare_markets_sorted_and_best_highlighted() -> None:
    res = client.get("/api/compare", params={"crop": "Tomato"})
    assert res.status_code == 200
    body = res.json()
    markets = body["markets"]
    assert 1 <= len(markets) <= 5
    prices = [m["modal_price"] for m in markets]
    assert prices == sorted(prices, reverse=True)
    assert markets[0]["is_best"] is True
    assert all(not m["is_best"] for m in markets[1:])


def test_history_persists_last_10_queries(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("DATA_GOV_API_KEY", raising=False)
    monkeypatch.setenv("DB_PATH", str(tmp_path / "history.db"))

    for i in range(12):
        res = client.get(
            "/api/prices",
            params={"crop": "Tomato", "market": "Hyderabad", "raw_query": f"query {i}"},
        )
        assert res.status_code == 200

    hist_res = client.get("/api/history")
    assert hist_res.status_code == 200
    items = hist_res.json()
    assert len(items) == 10
    assert items[0]["raw_query"] == "query 11"
    assert items[-1]["raw_query"] == "query 2"
