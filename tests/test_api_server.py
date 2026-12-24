"""
FastAPI Integration Tests for Open-Source OpticEvidence Server.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.server import app

client = TestClient(app)


def test_health_and_catalog_endpoints():
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.json()["total_lenses"] >= 400

    cat = client.get("/api/catalog")
    assert cat.status_code == 200
    body = cat.json()
    assert body["verified_clinical_links"] >= 150
    assert len(body["brands"]) == 14


def test_recommend_api_endpoint():
    payload = {
        "right_eye": {"sph": -2.5, "cyl": -0.5, "ax": 180, "add": 0.0},
        "left_eye": {"sph": -2.25, "cyl": -0.25, "ax": 175, "add": 0.0},
        "age": 10,
        "frame_type": "Tam",
        "screen_hours": 3.5,
        "night_driving": False,
        "light_preference": "clear",
        "eye_conditions": [],
    }
    resp = client.post("/api/recommend", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["recommendations"]) == 4
    for rec in body["recommendations"]:
        assert "budget_tier" not in rec
        assert "reference_price_pair_tl" not in rec
