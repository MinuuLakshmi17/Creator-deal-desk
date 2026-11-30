"""API tests, running against a throwaway SQLite file."""

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("CREATOR_DEAL_DESK_DB", str(tmp_path / "test.db"))
    from app.main import app
    with TestClient(app) as c:
        yield c


def sample(name):
    return (SAMPLES / name).read_text(encoding="utf-8")


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_homepage_serves_frontend(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "Creator Deal Desk" in res.text
    assert "Analyze this deal" in res.text


def test_samples_endpoint_lists_three(client):
    samples = client.get("/api/samples").json()
    assert len(samples) == 3
    titles = [s["title"] for s in samples]
    assert any("Glow" in t for t in titles)
    assert any("FitFuel" in t for t in titles)
    assert any("NovaTech" in t for t in titles)


def test_ratecard_get_and_put(client):
    card = client.get("/api/ratecard").json()
    assert card["reel"] == 800
    updated = client.put("/api/ratecard", json={
        "reel": 1000, "story": 400, "post": 600, "video": 1500, "cpm": 30})
    assert updated.status_code == 200
    assert updated.json()["reel"] == 1000
    bad = client.put("/api/ratecard", json={
        "reel": -5, "story": 400, "post": 600, "video": 1500, "cpm": 30})
    assert bad.status_code == 400


def test_analyze_glow_end_to_end(client):
    res = client.post("/api/analyze", json={"text": sample("good_glow.txt")})
    assert res.status_code == 200
    body = res.json()
    assert body["score"] == 95
    assert body["terms"]["brand"] == "Glow Skincare"
    assert body["flags"] == []
    assert "Accept as offered" in body["counter"]


def test_analyze_rejects_empty_text(client):
    res = client.post("/api/analyze", json={"text": "   "})
    assert res.status_code == 400


def test_save_list_compare_and_delete(client):
    first = client.post("/api/deals",
                        json={"text": sample("good_glow.txt")}).json()
    second = client.post("/api/deals",
                         json={"text": sample("bad_terms_novatech.txt")}).json()
    assert first["score"] == 95
    assert second["score"] == 50
    listed = client.get("/api/deals").json()
    assert len(listed) == 2
    assert listed[0]["brand"] == "NovaTech"
    one = client.get("/api/deals/" + str(first["id"])).json()
    assert one["brand"] == "Glow Skincare"
    assert one["extracted"]["rate"] == 2400
    compared = client.get(
        "/api/compare?ids=" + str(first["id"]) + "," + str(second["id"])).json()
    assert len(compared) == 2
    assert [d["score"] for d in compared] == [95, 50]
    missing = client.get("/api/compare?ids=999")
    assert missing.status_code == 404
    deleted = client.delete("/api/deals/" + str(first["id"]))
    assert deleted.status_code == 200
    assert len(client.get("/api/deals").json()) == 1
    gone = client.get("/api/deals/" + str(first["id"]))
    assert gone.status_code == 404
