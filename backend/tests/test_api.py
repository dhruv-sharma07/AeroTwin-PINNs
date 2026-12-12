"""Tests for the AeroTwin FastAPI backend."""

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "aerotwin-backend"


def test_predict_valid_coordinates() -> None:
    payload = {"x": 0.2, "y": 0.4, "z": 0.1, "t": 2.5}
    response = client.post("/api/v1/predict", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["unit"] == "K"
    assert body["mode"] == "mock-baseline"
    assert body["temperature"] > 300.0


def test_predict_rejects_out_of_range_time() -> None:
    payload = {"x": 0.2, "y": 0.4, "z": 0.1, "t": -1.0}
    response = client.post("/api/v1/predict", json=payload)
    assert response.status_code == 422


def test_simulate_snapshot_returns_stats_and_points() -> None:
    response = client.get("/api/v1/simulate?t=5.0&num_points=20")
    assert response.status_code == 200
    body = response.json()
    assert body["t"] == 5.0
    assert len(body["points"]) == 20
    assert body["min_temp"] <= body["avg_temp"] <= body["max_temp"]


def test_simulate_rejects_invalid_time() -> None:
    response = client.get("/api/v1/simulate?t=15.0")
    assert response.status_code == 422


def test_model_info_endpoint() -> None:
    response = client.get("/api/v1/model-info")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["supported_time_range"] == [0.0, 10.0]
