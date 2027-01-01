"""Tests for the AeroTwin FastAPI backend."""

from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend.app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "aerotwin-backend"
    assert body["model_loaded"] == "pinn-ready"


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
    response = client.get("/api/v1/simulate?t=25.0&num_points=20")
    assert response.status_code == 200
    body = response.json()
    assert body["t"] == 25.0
    assert len(body["points"]) == 20
    assert body["min_temp"] <= body["avg_temp"] <= body["max_temp"]


def test_simulate_rejects_invalid_time() -> None:
    response = client.get("/api/v1/simulate?t=65.0")
    assert response.status_code == 422


def test_model_info_endpoint() -> None:
    response = client.get("/api/v1/model-info")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["supported_time_range"] == [0.0, 60.0]


def test_simulate_timeline_returns_ordered_frames() -> None:
    response = client.get("/api/v1/simulate-timeline?steps=13&num_points=10")
    assert response.status_code == 200
    body = response.json()
    assert body["steps"] == 13
    assert body["t_start"] == 0.0
    assert body["t_end"] == 60.0
    assert len(body["frames"]) == 13
    assert body["frames"][0]["t"] == 0.0
    assert body["frames"][-1]["t"] == 60.0
    assert body["frames"][-1]["avg_temp"] > body["frames"][0]["avg_temp"]


def test_simulate_timeline_rejects_invalid_steps() -> None:
    response = client.get("/api/v1/simulate-timeline?steps=1")
    assert response.status_code == 422


def test_alerts_normal_at_start() -> None:
    response = client.get("/api/v1/alerts?t=0.0&num_points=20")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "NORMAL"
    assert body["hotspot"]["temperature"] == body["max_temp"]


def test_alerts_critical_at_high_time() -> None:
    response = client.get("/api/v1/alerts?t=60.0&num_points=20")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "CRITICAL"
    assert body["max_temp"] >= body["critical_threshold"]


def test_alerts_rejects_inverted_thresholds() -> None:
    response = client.get("/api/v1/alerts?t=5.0&warning_threshold=700&critical_threshold=650")
    assert response.status_code == 422


def test_websocket_stream_simulation() -> None:
    frames = []
    with client.websocket_connect("/ws/simulate?start_t=0&end_t=4&step=2&delay=0&num_points=10") as ws:
        while True:
            try:
                frames.append(ws.receive_json())
            except WebSocketDisconnect:
                break

    assert [f["t"] for f in frames] == [0.0, 2.0, 4.0]
    assert all("status" in f and "hotspot" in f for f in frames)


def test_regions_returns_six_turbine_parts_in_celsius() -> None:
    response = client.get("/api/v1/regions?t=12.5&unit=C")
    assert response.status_code == 200
    body = response.json()
    assert body["simulation_time"] == 12.5
    assert body["temperature_unit"] == "C"
    expected_keys = {
        "main_casing",
        "front_ring",
        "rear_ring",
        "rotor_hub",
        "rotor_blades",
        "central_shaft",
    }
    assert set(body["regions"].keys()) == expected_keys


def test_regions_supports_kelvin_and_rejects_bad_unit() -> None:
    c_val = client.get("/api/v1/regions?t=5.0&unit=C").json()["regions"]["central_shaft"]
    k_val = client.get("/api/v1/regions?t=5.0&unit=K").json()["regions"]["central_shaft"]
    assert abs((k_val - c_val) - 273.15) < 0.05

    bad = client.get("/api/v1/regions?t=5.0&unit=F")
    assert bad.status_code == 422


def test_benchmarks_returns_material_and_timing() -> None:
    response = client.get("/api/v1/benchmarks?num_points=50")
    assert response.status_code == 200
    body = response.json()
    assert body["sample_points"] == 50
    assert body["inference_ms"] >= 0.0
    assert body["is_placeholder"] is True
    assert body["material"]["name"] == "Inconel 718"


def test_benchmarks_rejects_invalid_num_points() -> None:
    response = client.get("/api/v1/benchmarks?num_points=2")
    assert response.status_code == 422


def test_inverse_estimates_inconel_conductivity() -> None:
    payload = {
        "samples": [
            {"x": 0.1, "y": 0.2, "z": 0.3, "t": 1.0, "temperature_c": 290.0},
            {"x": 0.4, "y": 0.5, "z": 0.6, "t": 2.0, "temperature_c": 300.0},
            {"x": 0.7, "y": 0.3, "z": 0.2, "t": 3.0, "temperature_c": 310.0},
        ]
    }
    response = client.post("/api/v1/inverse", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["material"] == "Inconel 718"
    assert body["avg_temperature_c"] == 300.0
    assert body["estimated_conductivity_w_mk"] == 15.6
    assert body["within_validated_range"] is True


def test_inverse_rejects_too_few_samples() -> None:
    payload = {
        "samples": [
            {"x": 0.1, "y": 0.2, "z": 0.3, "t": 1.0, "temperature_c": 300.0},
        ]
    }
    response = client.post("/api/v1/inverse", json=payload)
    assert response.status_code == 422


def test_sensors_returns_dataset_and_conductivity() -> None:
    response = client.get("/api/v1/sensors?limit=10")
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "Data/sensor_data.csv"
    assert body["total_available"] == 100
    assert body["returned_count"] == 10
    assert len(body["samples"]) == 10
    assert body["min_temp_c"] <= body["avg_temp_c"] <= body["max_temp_c"]

    inverse_res = client.post("/api/v1/inverse", json={"samples": body["samples"]})
    assert inverse_res.status_code == 200
    assert (
        inverse_res.json()["estimated_conductivity_w_mk"]
        == body["estimated_conductivity_w_mk"]
    )


def test_sensors_rejects_invalid_limit() -> None:
    response = client.get("/api/v1/sensors?limit=1")
    assert response.status_code == 422


def test_physics_audit_returns_pde_residuals() -> None:
    response = client.get("/api/v1/physics-audit?t=10.0&num_points=25")
    assert response.status_code == 200
    body = response.json()
    assert body["material"] == "Inconel 718"
    assert body["sample_points"] == 25
    assert body["mean_abs_residual"] >= 0.0
    assert body["rms_residual"] >= body["mean_abs_residual"]
    assert body["max_abs_residual"] >= body["rms_residual"]
    assert body["avg_conductivity_w_mk"] > 10.0


def test_physics_audit_rejects_invalid_points() -> None:
    response = client.get("/api/v1/physics-audit?num_points=2")
    assert response.status_code == 422


def test_evaluate_returns_sensor_error_metrics() -> None:
    response = client.get("/api/v1/evaluate?limit=25")
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "Data/sensor_data.csv"
    assert body["sample_count"] == 25
    assert body["mae_c"] >= 0.0
    assert body["rmse_c"] >= body["mae_c"]
    assert body["max_abs_error_c"] >= body["rmse_c"]
    assert "Model/aerotwin_trained.pth" in body["available_checkpoints"]
    assert len(body["sample_comparisons"]) == 5


def test_evaluate_rejects_invalid_limit() -> None:
    response = client.get("/api/v1/evaluate?limit=1")
    assert response.status_code == 422


def test_pinn_predict_uses_trained_checkpoint() -> None:
    payload = {"x": 0.2, "y": 0.4, "z": 0.1, "t": 2.5, "model": "pinn"}
    response = client.post("/api/v1/predict", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "pinn-checkpoint"
    assert body["unit"] == "K"
    assert 700.0 <= body["temperature"] <= 900.0


def test_model_info_pinn_reports_checkpoint_metadata() -> None:
    response = client.get("/api/v1/model-info?model=pinn")
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "pinn-checkpoint"
    assert body["checkpoint_path"] == "Model/aerotwin_trained.pth"
    assert body["parameter_count"] == 12865


def test_regions_pinn_returns_six_regions() -> None:
    response = client.get("/api/v1/regions?t=5.0&unit=C&model=pinn")
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "pinn-checkpoint"
    assert len(body["regions"]) == 6


def test_evaluate_pinn_beats_baseline_on_sensor_data() -> None:
    base = client.get("/api/v1/evaluate?limit=50&model=baseline").json()
    pinn = client.get("/api/v1/evaluate?limit=50&model=pinn").json()
    assert base["mode"] == "mock-baseline"
    assert pinn["mode"] == "pinn-checkpoint"
    assert pinn["mae_c"] < base["mae_c"]


def test_simulate_and_timeline_pinn_mode() -> None:
    snap = client.get("/api/v1/simulate?t=10.0&num_points=10&model=pinn")
    assert snap.status_code == 200
    snap_body = snap.json()
    assert snap_body["mode"] == "pinn-checkpoint"
    assert len(snap_body["points"]) == 10
    assert snap_body["min_temp"] <= snap_body["avg_temp"] <= snap_body["max_temp"]

    tl = client.get("/api/v1/simulate-timeline?steps=5&num_points=10&model=pinn")
    assert tl.status_code == 200
    tl_body = tl.json()
    assert len(tl_body["frames"]) == 5
    assert all(frame["mode"] == "pinn-checkpoint" for frame in tl_body["frames"])


def test_alerts_pinn_mode() -> None:
    response = client.get("/api/v1/alerts?t=10.0&num_points=15&model=pinn")
    assert response.status_code == 200
    body = response.json()
    assert body["unit"] == "K"
    assert body["max_temp"] >= 700.0
    assert body["status"] == "CRITICAL"


def test_benchmarks_and_physics_audit_pinn_mode() -> None:
    bench = client.get("/api/v1/benchmarks?num_points=25&model=pinn")
    assert bench.status_code == 200
    bench_body = bench.json()
    assert bench_body["mode"] == "pinn-checkpoint"
    assert bench_body["is_placeholder"] is False
    assert bench_body["validation_status"] == "checkpoint_evaluated_on_sensors"
    assert bench_body["mse"] is not None and bench_body["mse"] > 0.0

    base_audit = client.get("/api/v1/physics-audit?t=10.0&num_points=15&model=baseline").json()
    audit = client.get("/api/v1/physics-audit?t=10.0&num_points=15&model=pinn")
    assert audit.status_code == 200
    audit_body = audit.json()
    assert audit_body["mode"] == "pinn-pde-audit"
    assert audit_body["is_placeholder"] is False
    assert audit_body["mean_abs_residual"] >= 0.0
    assert audit_body["max_abs_residual"] >= audit_body["rms_residual"]
    assert audit_body["mean_abs_residual"] < base_audit["mean_abs_residual"]


def test_websocket_stream_supports_pinn_mode() -> None:
    frames = []
    with client.websocket_connect(
        "/ws/simulate?start_t=0&end_t=2&step=2&delay=0&num_points=10&model=pinn"
    ) as ws:
        while True:
            try:
                frames.append(ws.receive_json())
            except WebSocketDisconnect:
                break

    assert [f["t"] for f in frames] == [0.0, 2.0]
    assert all(f["mode"] == "pinn-checkpoint" for f in frames)


def test_compare_models_reports_sensor_and_physics_improvements() -> None:
    response = client.get("/api/v1/compare?sample_limit=50&t=10.0&num_points=20")
    assert response.status_code == 200
    body = response.json()
    assert body["active_checkpoint"] == "Model/aerotwin_trained.pth"
    assert body["parameter_count"] == 12865
    assert body["sensor_evaluation"]["mae_reduction_pct"] > 50.0
    assert body["physics_audit"]["residual_reduction_pct"] > 50.0
    assert body["latency"]["pinn_ms"] >= 0.0
