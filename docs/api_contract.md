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
  "model_loaded": "mock"
}
```

---

## 2. Model Status & Metadata
* **`GET /api/v1/model-info`** (used by Dashboard **Model Status** & **Model Accuracy** cards)
* **Response (`200 OK`):**
```json
{
  "model_name": "AeroTwin-PINN (Mock Placeholder)",
  "status": "ready",
  "mode": "mock-baseline",
  "supported_time_range": [0.0, 60.0],
  "accuracy_r2": null,
  "mse": null
}
```

---

## 3. Single-Point Prediction
* **`POST /api/v1/predict`**
* **Request Body:** (`t` in `[0.0, 60.0]`)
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
* **`GET /api/v1/simulate?t=25.0&num_points=30`**
* **Query Params:** `t` (`0.0` to `60.0`), `num_points` (`5` to `500`)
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
* **`GET /api/v1/simulate-timeline?steps=13&num_points=30&t_end=60.0`**
* **Query Params:** `steps` (`2` to `61`), `num_points` (`5` to `500`), `t_end` (`>0.0` up to `60.0`)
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
* **`GET /api/v1/alerts?t=60.0&num_points=30&warning_threshold=600&critical_threshold=680`**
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
* **`WS ws://127.0.0.1:8000/ws/simulate?start_t=0&end_t=60&step=2&delay=0.2`**
* **Streams JSON packets** from `start_t` to `end_t` with `t`, `status`, `max_temp`, `avg_temp`, `hotspot`, and `message`.

---

## 8. 6-Region Turbine Temperatures (for 3D Heatmap)
* **`GET /api/v1/regions?t=12.5&unit=C`** (`unit` supports `C` or `K`)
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
