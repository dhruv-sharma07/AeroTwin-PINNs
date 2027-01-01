# AeroTwin Backend API Contract

Base URL (local development): `http://127.0.0.1:8000`  
Interactive Swagger UI: `http://127.0.0.1:8000/docs`

---

## 1. Health Check
* **`GET /health`**
* **Response (`200 OK`):**
```json
{
  "status": "ok",
  "service": "aerotwin-backend",
  "model_loaded": "pinn-ready"
}
```

---

## 2. Model Status & Metadata
* **`GET /api/v1/model-info?model=baseline|pinn`** (used by Dashboard **Model Status** & **Model Accuracy** cards)
* **Response (`200 OK`):**
```json
{
  "model_name": "AeroTwin-PINN (Mock Placeholder)",
  "status": "ready",
  "mode": "mock-baseline",
  "supported_time_range": [0.0, 60.0],
  "accuracy_r2": null,
  "mse": null,
  "checkpoint_path": "Model/aerotwin_trained.pth",
  "parameter_count": null,
  "normalization_mode": "analytical-baseline"
}
```
Pass `?model=pinn` to inspect `Model/aerotwin_trained.pth` (`12865` parameters, `mode: "pinn-checkpoint"`).

---

## 3. Single-Point Prediction
* **`POST /api/v1/predict`**
* **Request Body:** (`t` in `[0.0, 60.0]`, optional `model`: `"baseline"` or `"pinn"`)
```json
{
  "x": 0.2,
  "y": 0.4,
  "z": 0.1,
  "t": 12.5
}
```
* **Response (`200 OK`):**
```json
{
  "x": 0.2,
  "y": 0.4,
  "z": 0.1,
  "t": 12.5,
  "temperature": 698.374,
  "unit": "K",
  "mode": "mock-baseline"
}
```

---

## 4. Turbine Temperature Snapshot at Time `t`
* **`GET /api/v1/simulate?t=25.0&num_points=30&model=baseline|pinn`**
* **Query Params:** `t` (`0.0` to `60.0`), `num_points` (`5` to `500`), `model` (`baseline` or `pinn`)
* **Response (`200 OK`):**
```json
{
  "t": 25.0,
  "unit": "K",
  "mode": "mock-baseline",
  "min_temp": 605.4,
  "max_temp": 688.2,
  "avg_temp": 642.8,
  "points": [
    { "x": 0.5, "y": 0.0, "z": -1.0, "temperature": 605.4 }
  ]
}
```

---

## 5. Cached Time-Series Playback (`0s` to `60s`)
* **`GET /api/v1/simulate-timeline?steps=13&num_points=30&t_end=60.0&model=baseline|pinn`**
* **Query Params:** `steps` (`2` to `61`), `num_points` (`5` to `500`), `t_end` (`>0.0` up to `60.0`), `model` (`baseline` or `pinn`)
* **Response (`200 OK`):**
```json
{
  "steps": 13,
  "t_start": 0.0,
  "t_end": 60.0,
  "frames": [
    {
      "t": 0.0,
      "unit": "K",
      "mode": "mock-baseline",
      "min_temp": 422.1,
      "max_temp": 455.3,
      "avg_temp": 438.5,
      "points": []
    }
  ]
}
```

---

## 6. Thermal Hotspot & Overheat Alerts
* **`GET /api/v1/alerts?t=60.0&num_points=30&warning_threshold=600&critical_threshold=680&model=baseline|pinn`**
* **Response (`200 OK`):**
```json
{
  "t": 60.0,
  "unit": "K",
  "status": "CRITICAL",
  "max_temp": 697.12,
  "avg_temp": 664.28,
  "warning_threshold": 600.0,
  "critical_threshold": 680.0,
  "hotspot": { "x": -0.5, "y": 0.0, "z": 0.0, "temperature": 697.12 },
  "message": "Critical overheat alert at (x=-0.5, y=0.0, z=0.0) reaching 697.12 K."
}
```

---

## 7. Live WebSocket Telemetry Stream
* **`WS ws://127.0.0.1:8000/ws/simulate?start_t=0&end_t=60&step=2&delay=0.2&model=baseline|pinn`**
* **Streams JSON packets** from `start_t` to `end_t` with `t`, `mode`, `status`, `max_temp`, `avg_temp`, `hotspot`, and `message`.

---

## 8. 6-Region Turbine Temperatures (for 3D Heatmap)
* **`GET /api/v1/regions?t=12.5&unit=C&model=baseline|pinn`** (`unit` supports `C` or `K`)
* **Response (`200 OK`):**
```json
{
  "simulation_time": 12.5,
  "temperature_unit": "C",
  "mode": "mock-baseline",
  "regions": {
    "main_casing": 417.63,
    "front_ring": 343.62,
    "rear_ring": 343.62,
    "rotor_hub": 367.27,
    "rotor_blades": 333.76,
    "central_shaft": 444.44
  }
}
```

---

## 9. Inference Timing & Material Benchmarks
* **`GET /api/v1/benchmarks?num_points=100&model=baseline|pinn`** (`num_points` between `10` and `1000`)
* **Response (`200 OK`):**
```json
{
  "model_architecture": "AeroTwinPINN (4 -> 64x4 Tanh -> 1)",
  "mode": "mock-baseline",
  "validation_status": "pending_full_metrics",
  "is_placeholder": true,
  "sample_points": 100,
  "inference_ms": 0.24,
  "accuracy_r2": null,
  "mse": null,
  "material": {
    "name": "Inconel 718",
    "type": "Nickel-based superalloy",
    "density_kg_m3": 8220,
    "specific_heat_j_kg_k": 420,
    "conductivity_range_c": [20, 650],
    "source": "Data/material.json"
  },
  "note": "Measured backend inference latency for sample points; full PINN vs CFD metrics will be added after validation."
}
```

---

## 10. Inverse Thermal Conductivity Estimation
* **`POST /api/v1/inverse`** (requires at least `3` sensor readings)
* **Request Body:**
```json
{
  "samples": [
    { "x": 0.1, "y": 0.2, "z": 0.3, "t": 1.0, "temperature_c": 290.0 },
    { "x": 0.4, "y": 0.5, "z": 0.6, "t": 2.0, "temperature_c": 300.0 },
    { "x": 0.7, "y": 0.3, "z": 0.2, "t": 3.0, "temperature_c": 310.0 }
  ]
}
```
* **Response (`200 OK`):**
```json
{
  "material": "Inconel 718",
  "sample_count": 3,
  "avg_temperature_c": 300.0,
  "estimated_conductivity_w_mk": 15.6,
  "within_validated_range": true,
  "validated_range_c": [20, 650],
  "mode": "table-interpolation-baseline",
  "is_placeholder": true,
  "note": "Baseline table interpolation across sensor temperatures; Week 3 will connect inverse PINN parameter discovery."
}
```

---

## 11. Sensor Dataset Observations
* **`GET /api/v1/sensors?limit=20`** (`limit` range: `3` to `100`)
* **Response (`200 OK`):**
```json
{
  "source": "Data/sensor_data.csv",
  "total_available": 100,
  "returned_count": 20,
  "min_temp_c": 496.446,
  "max_temp_c": 577.975,
  "avg_temp_c": 545.46,
  "estimated_conductivity_w_mk": 19.818,
  "samples": [
    { "x": 0.3745, "y": 0.0314, "z": 0.642, "t": 0.5168, "temperature_c": 535.223 }
  ]
}
```

---

## 12. Physics Heat-Equation Residual Audit
* **`GET /api/v1/physics-audit?t=10.0&num_points=30&model=baseline|pinn`** (`t` in `0.0`–`60.0`, `num_points` in `5`–`200`)
* **Response (`200 OK`):**
```json
{
  "t": 10.0,
  "material": "Inconel 718",
  "sample_points": 30,
  "mean_abs_residual": 8779502.3,
  "rms_residual": 8795980.3918,
  "max_abs_residual": 9407929.4438,
  "avg_conductivity_w_mk": 17.64,
  "pde_equation": "rho * cp * dT/dt - k(T) * Laplacian(T) - (dk/dT) * |grad(T)|^2 - Q = 0",
  "mode": "baseline-pde-audit",
  "is_placeholder": true,
  "note": "Evaluates 3D heat-equation PDE residuals across blade points using Validation/residuals.py and Data/material.json."
}
```

---

## 13. Sensor Accuracy Evaluation & Checkpoint Discovery
* **`GET /api/v1/evaluate?limit=100&model=baseline|pinn`** (`limit` range: `3` to `100`)
* **Response (`200 OK`):**
```json
{
  "source": "Data/sensor_data.csv",
  "sample_count": 100,
  "mae_c": 35.662,
  "rmse_c": 41.038,
  "max_abs_error_c": 79.644,
  "mean_observed_c": 543.981,
  "mean_predicted_c": 508.702,
  "available_checkpoints": ["Model/aerotwin_trained.pth"],
  "mode": "pinn-checkpoint"
}
```
Defaults to `model=baseline`; pass `?model=pinn` to evaluate the saved `Model/aerotwin_trained.pth` weights directly against `Data/sensor_data.csv`.

---

## 14. Baseline vs. PINN Comparison Summary
* **`GET /api/v1/compare?sample_limit=100&t=10.0&num_points=30`**
* **Response (`200 OK`):**
```json
{
  "active_checkpoint": "Model/aerotwin_trained.pth",
  "parameter_count": 12865,
  "normalization_mode": "pinn-model-default",
  "sensor_evaluation": {
    "source": "Data/sensor_data.csv",
    "sample_count": 100,
    "baseline_mae_c": 252.586,
    "pinn_mae_c": 35.662,
    "baseline_rmse_c": 261.742,
    "pinn_rmse_c": 41.038,
    "mae_reduction_pct": 85.88
  },
  "physics_audit": {
    "t": 10.0,
    "sample_points": 30,
    "baseline_mean_residual": 8779502.3,
    "pinn_mean_residual": 152854.2043,
    "residual_reduction_pct": 98.26
  },
  "latency": {
    "sample_points": 30,
    "baseline_ms": 0.353,
    "pinn_ms": 128.607
  }
}
```
