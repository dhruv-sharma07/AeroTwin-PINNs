"""Thermal prediction helpers (mock placeholder until Week 2 PINN integration)."""

import csv
from functools import lru_cache
import json
import math
from pathlib import Path
import time

MAX_SIMULATION_TIME = 60.0


def predict_point_temperature(x: float, y: float, z: float, t: float) -> float:
    """Compute a smooth, deterministic temperature (in Kelvin) for coordinate (x, y, z) at time t."""
    spatial_term = math.exp(-0.5 * (x * x + y * y + 0.25 * z * z))
    time_growth = 1.0 - math.exp(-0.35 * t)
    return round(300.0 + 450.0 * spatial_term * (0.4 + 0.6 * time_growth), 3)


def generate_blade_grid(num_points: int) -> list[tuple[float, float, float]]:
    """Generate evenly spaced sample coordinates along a normalized turbine blade profile."""
    points: list[tuple[float, float, float]] = []
    for idx in range(num_points):
        frac = idx / max(num_points - 1, 1)
        angle = frac * 2.0 * math.pi
        x = round(0.5 * math.cos(angle), 4)
        y = round(0.2 * math.sin(angle), 4)
        z = round(-1.0 + 2.0 * frac, 4)
        points.append((x, y, z))
    return points


def simulate_turbine_snapshot(t: float, num_points: int) -> dict:
    """Build a full temperature distribution snapshot across sample turbine points at time t."""
    coords = generate_blade_grid(num_points)
    samples = []
    temps = []
    for x, y, z in coords:
        temp = predict_point_temperature(x, y, z, t)
        temps.append(temp)
        samples.append({"x": x, "y": y, "z": z, "temperature": temp})

    return {
        "t": t,
        "unit": "K",
        "mode": "mock-baseline",
        "min_temp": min(temps),
        "max_temp": max(temps),
        "avg_temp": round(sum(temps) / len(temps), 3),
        "points": samples,
    }


@lru_cache(maxsize=16)
def _cached_timeline_frames(steps: int, num_points: int, t_end: float) -> tuple[dict, ...]:
    """Cache evenly spaced simulation snapshots over the 0s..t_end window."""
    return tuple(
        simulate_turbine_snapshot(
            t=round(t_end * idx / (steps - 1), 3),
            num_points=num_points,
        )
        for idx in range(steps)
    )


def simulate_timeline(
    steps: int = 13,
    num_points: int = 30,
    t_end: float = MAX_SIMULATION_TIME,
) -> dict:
    """Return cached snapshots across t=0s..t_end for smooth frontend time-slider playback."""
    if steps < 2:
        raise ValueError("steps must be at least 2")
    frames = list(_cached_timeline_frames(steps, num_points, t_end))
    return {
        "steps": steps,
        "t_start": 0.0,
        "t_end": t_end,
        "frames": frames,
    }


def classify_thermal_status(
    max_temp: float,
    warning_threshold: float = 600.0,
    critical_threshold: float = 680.0,
) -> str:
    """Classify turbine thermal safety state based on peak temperature."""
    if max_temp >= critical_threshold:
        return "CRITICAL"
    if max_temp >= warning_threshold:
        return "WARNING"
    return "NORMAL"


def evaluate_thermal_alerts(
    t: float,
    num_points: int = 30,
    warning_threshold: float = 600.0,
    critical_threshold: float = 680.0,
) -> dict:
    """Locate the hottest blade coordinate at time t and generate an alert summary."""
    snapshot = simulate_turbine_snapshot(t=t, num_points=num_points)
    hotspot = max(snapshot["points"], key=lambda pt: pt["temperature"])
    max_temp = snapshot["max_temp"]
    status = classify_thermal_status(
        max_temp=max_temp,
        warning_threshold=warning_threshold,
        critical_threshold=critical_threshold,
    )
    messages = {
        "NORMAL": f"All blade points within safe operating range (peak {max_temp} K).",
        "WARNING": f"Elevated thermal load detected near z={hotspot['z']} (peak {max_temp} K).",
        "CRITICAL": f"Critical overheat alert at (x={hotspot['x']}, y={hotspot['y']}, z={hotspot['z']}) reaching {max_temp} K.",
    }
    return {
        "t": t,
        "unit": snapshot["unit"],
        "status": status,
        "max_temp": max_temp,
        "avg_temp": snapshot["avg_temp"],
        "warning_threshold": warning_threshold,
        "critical_threshold": critical_threshold,
        "hotspot": hotspot,
        "message": messages[status],
    }


TURBINE_REGION_COORDS: dict[str, tuple[float, float, float]] = {
    "main_casing": (0.0, 0.35, 0.0),
    "front_ring": (0.0, 0.0, -0.9),
    "rear_ring": (0.0, 0.0, 0.9),
    "rotor_hub": (0.0, 0.0, -0.75),
    "rotor_blades": (0.35, 0.15, -0.75),
    "central_shaft": (0.0, 0.0, 0.0),
}


def kelvin_to_celsius(temp_k: float) -> float:
    return round(temp_k - 273.15, 2)


def get_regional_temperatures(t: float, unit: str = "C") -> dict:
    regions = {}
    for name, (x, y, z) in TURBINE_REGION_COORDS.items():
        temp_k = predict_point_temperature(x, y, z, t)
        regions[name] = kelvin_to_celsius(temp_k) if unit == "C" else round(temp_k, 2)

    return {
        "simulation_time": t,
        "temperature_unit": unit,
        "mode": "mock-baseline",
        "regions": regions,
    }


DEFAULT_CONDUCTIVITY_TABLE: list[list[float]] = [
    [20, 11.4],
    [100, 12.5],
    [200, 14.0],
    [300, 15.6],
    [400, 17.3],
    [500, 19.0],
    [600, 20.8],
    [650, 21.3],
]


def _data_dir() -> Path:
    return Path(__file__).resolve().parents[3] / "Data"


def _read_material_json() -> dict | None:
    material_file = _data_dir() / "material.json"
    if not material_file.exists():
        return None
    with material_file.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_material_summary() -> dict:
    raw = _read_material_json()
    if raw:
        props = raw["thermal_properties"]
        return {
            "name": raw["material_name"],
            "type": raw["material_type"],
            "density_kg_m3": props["density"]["value"],
            "specific_heat_j_kg_k": props["specific_heat"]["value"],
            "conductivity_range_c": props["thermal_conductivity"]["validated_interpolation_range"],
            "source": "Data/material.json",
        }
    return {
        "name": "Inconel 718",
        "type": "Nickel-based superalloy",
        "density_kg_m3": 8220,
        "specific_heat_j_kg_k": 420,
        "conductivity_range_c": [20, 650],
        "source": "default-spec",
    }


def _interpolate_conductivity(temp_c: float, table: list[list[float]]) -> float:
    if temp_c <= table[0][0]:
        return float(table[0][1])
    if temp_c >= table[-1][0]:
        return float(table[-1][1])
    for i in range(len(table) - 1):
        t1, k1 = table[i]
        t2, k2 = table[i + 1]
        if t1 <= temp_c <= t2:
            return round(k1 + ((temp_c - t1) / (t2 - t1)) * (k2 - k1), 3)
    return float(table[-1][1])


def estimate_thermal_conductivity(samples: list[dict]) -> dict:
    raw = _read_material_json()
    if raw:
        cond_data = raw["thermal_properties"]["thermal_conductivity"]
        table = cond_data["table"]
        valid_range = cond_data["validated_interpolation_range"]
        material_name = raw["material_name"]
    else:
        table = DEFAULT_CONDUCTIVITY_TABLE
        valid_range = [20, 650]
        material_name = "Inconel 718"

    avg_temp_c = round(sum(s["temperature_c"] for s in samples) / len(samples), 2)
    within_range = valid_range[0] <= avg_temp_c <= valid_range[1]
    estimated_k = _interpolate_conductivity(avg_temp_c, table)

    return {
        "material": material_name,
        "sample_count": len(samples),
        "avg_temperature_c": avg_temp_c,
        "estimated_conductivity_w_mk": estimated_k,
        "within_validated_range": within_range,
        "validated_range_c": valid_range,
        "mode": "table-interpolation-baseline",
        "is_placeholder": True,
        "note": "Baseline table interpolation across sensor temperatures; Week 3 will connect inverse PINN parameter discovery.",
    }


def get_model_benchmarks(num_points: int = 100) -> dict:
    start = time.perf_counter()
    simulate_turbine_snapshot(t=10.0, num_points=num_points)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 3)

    return {
        "model_architecture": "AeroTwinPINN (4 -> 64x4 Tanh -> 1)",
        "mode": "mock-baseline",
        "validation_status": "pending_full_metrics",
        "is_placeholder": True,
        "sample_points": num_points,
        "inference_ms": elapsed_ms,
        "accuracy_r2": None,
        "mse": None,
        "material": load_material_summary(),
        "note": "Measured backend inference latency for sample points; full PINN vs CFD metrics will be added after validation.",
    }


DEFAULT_SENSOR_SAMPLES: list[dict] = [
    {"x": 0.3745, "y": 0.0314, "z": 0.642, "t": 0.5168, "temperature_c": 535.223},
    {"x": 0.9507, "y": 0.6364, "z": 0.0841, "t": 5.3135, "temperature_c": 522.331},
    {"x": 0.732, "y": 0.3144, "z": 0.1616, "t": 5.4064, "temperature_c": 531.356},
]


def _read_sensor_rows() -> tuple[str, list[dict]]:
    """Load turbine sensor observations from Data/sensor_data.csv with fallback samples."""
    sensor_file = _data_dir() / "sensor_data.csv"
    if not sensor_file.exists():
        return "default-fallback", list(DEFAULT_SENSOR_SAMPLES)

    rows: list[dict] = []
    with sensor_file.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rows.append(
                {
                    "x": round(float(row["x"]), 4),
                    "y": round(float(row["y"]), 4),
                    "z": round(float(row["z"]), 4),
                    "t": round(float(row["t"]), 4),
                    "temperature_c": round(float(row["temperature"]), 3),
                }
            )
    if not rows:
        return "default-fallback", list(DEFAULT_SENSOR_SAMPLES)
    return "Data/sensor_data.csv", rows


def get_sensor_dataset(limit: int = 20) -> dict:
    """Return observed sensor coordinates and estimated Inconel 718 thermal conductivity."""
    source, rows = _read_sensor_rows()
    selected = rows[:limit]
    temps = [r["temperature_c"] for r in selected]
    conductivity = estimate_thermal_conductivity(selected)
    return {
        "source": source,
        "total_available": len(rows),
        "returned_count": len(selected),
        "min_temp_c": round(min(temps), 3),
        "max_temp_c": round(max(temps), 3),
        "avg_temp_c": conductivity["avg_temperature_c"],
        "estimated_conductivity_w_mk": conductivity["estimated_conductivity_w_mk"],
        "samples": selected,
    }
