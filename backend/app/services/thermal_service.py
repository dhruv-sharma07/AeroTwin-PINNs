"""Thermal prediction helpers (mock placeholder until Week 2 PINN integration)."""

import csv
from functools import lru_cache
import json
import math
from pathlib import Path
import time
from typing import Literal

from backend.app.services.pinn_loader import LoadedPINNModel, load_pinn_model
from Validation.residuals import calculate_heat_residual

ModelSelector = Literal["baseline", "pinn"]

MAX_SIMULATION_TIME = 60.0


def _raw_point_temperature(x: float, y: float, z: float, t: float) -> float:
    """Evaluate smooth baseline temperature (Kelvin) without rounding."""
    spatial_term = math.exp(-0.5 * (x * x + y * y + 0.25 * z * z))
    time_growth = 1.0 - math.exp(-0.35 * t)
    return 300.0 + 450.0 * spatial_term * (0.4 + 0.6 * time_growth)


def get_loaded_pinn_model() -> LoadedPINNModel:
    """Load the primary trained PINN checkpoint and optional normalization stats."""
    checkpoints = _discover_model_checkpoints()
    if not checkpoints:
        raise FileNotFoundError("No .pth or .pt PINN checkpoint found under Model/")

    preferred = "Model/aerotwin_trained.pth"
    checkpoint_rel = preferred if preferred in checkpoints else checkpoints[0]
    checkpoint_abs = _repo_root() / checkpoint_rel
    norm_abs = checkpoint_abs.parent / "normalization.json"
    return load_pinn_model(
        str(checkpoint_abs),
        str(norm_abs) if norm_abs.is_file() else None,
    )


def _model_mode_label(model: ModelSelector) -> str:
    return "pinn-checkpoint" if model == "pinn" else "mock-baseline"


def _raw_temperature_k(
    x: float,
    y: float,
    z: float,
    t: float,
    model: ModelSelector = "baseline",
) -> float:
    if model == "pinn":
        return get_loaded_pinn_model().predict_raw_kelvin(x, y, z, t)
    return _raw_point_temperature(x, y, z, t)


def _predict_temperature_c(
    x: float,
    y: float,
    z: float,
    t: float,
    model: ModelSelector = "baseline",
) -> float:
    return kelvin_to_celsius(_raw_temperature_k(x, y, z, t, model=model))


def predict_point_temperature(
    x: float,
    y: float,
    z: float,
    t: float,
    model: ModelSelector = "baseline",
) -> float:
    """Compute temperature (in Kelvin) for coordinate (x, y, z) at time t."""
    return round(_raw_temperature_k(x, y, z, t, model=model), 3)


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


def simulate_turbine_snapshot(
    t: float,
    num_points: int,
    model: ModelSelector = "baseline",
) -> dict:
    """Build a full temperature distribution snapshot across sample turbine points at time t."""
    coords = generate_blade_grid(num_points)
    samples = []
    temps = []
    for x, y, z in coords:
        temp = predict_point_temperature(x, y, z, t, model=model)
        temps.append(temp)
        samples.append({"x": x, "y": y, "z": z, "temperature": temp})

    return {
        "t": t,
        "unit": "K",
        "mode": _model_mode_label(model),
        "min_temp": min(temps),
        "max_temp": max(temps),
        "avg_temp": round(sum(temps) / len(temps), 3),
        "points": samples,
    }


@lru_cache(maxsize=16)
def _cached_timeline_frames(
    steps: int,
    num_points: int,
    t_end: float,
    model: ModelSelector = "baseline",
) -> tuple[dict, ...]:
    """Cache evenly spaced simulation snapshots over the 0s..t_end window."""
    return tuple(
        simulate_turbine_snapshot(
            t=round(t_end * idx / (steps - 1), 3),
            num_points=num_points,
            model=model,
        )
        for idx in range(steps)
    )


def simulate_timeline(
    steps: int = 13,
    num_points: int = 30,
    t_end: float = MAX_SIMULATION_TIME,
    model: ModelSelector = "baseline",
) -> dict:
    """Return cached snapshots across t=0s..t_end for smooth frontend time-slider playback."""
    if steps < 2:
        raise ValueError("steps must be at least 2")
    frames = list(_cached_timeline_frames(steps, num_points, t_end, model))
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
    model: ModelSelector = "baseline",
) -> dict:
    """Locate the hottest blade coordinate at time t and generate an alert summary."""
    snapshot = simulate_turbine_snapshot(t=t, num_points=num_points, model=model)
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
        "mode": snapshot["mode"],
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


def get_regional_temperatures(
    t: float,
    unit: str = "C",
    model: ModelSelector = "baseline",
) -> dict:
    regions = {}
    for name, (x, y, z) in TURBINE_REGION_COORDS.items():
        if unit == "C":
            regions[name] = _predict_temperature_c(x, y, z, t, model=model)
        else:
            regions[name] = round(predict_point_temperature(x, y, z, t, model=model), 2)

    return {
        "simulation_time": t,
        "temperature_unit": unit,
        "mode": _model_mode_label(model),
        "regions": regions,
    }


def get_model_info_metadata(model: ModelSelector = "baseline") -> dict:
    """Return active model status, checkpoint details, and validation metadata."""
    checkpoints = _discover_model_checkpoints()
    loaded = get_loaded_pinn_model() if model == "pinn" else None
    if model == "pinn" and loaded is not None:
        return {
            "model_name": "AeroTwinPINN (4 -> 64x4 Tanh -> 1)",
            "status": "ready",
            "mode": "pinn-checkpoint",
            "supported_time_range": [0.0, MAX_SIMULATION_TIME],
            "accuracy_r2": None,
            "mse": None,
            "checkpoint_path": "Model/aerotwin_trained.pth",
            "parameter_count": loaded.parameter_count,
            "normalization_mode": loaded.normalization_mode,
        }

    return {
        "model_name": "AeroTwin-PINN (Mock Placeholder)",
        "status": "ready",
        "mode": "mock-baseline",
        "supported_time_range": [0.0, MAX_SIMULATION_TIME],
        "accuracy_r2": None,
        "mse": None,
        "checkpoint_path": checkpoints[0] if checkpoints else None,
        "parameter_count": None,
        "normalization_mode": "analytical-baseline",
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


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _data_dir() -> Path:
    return _repo_root() / "Data"


def _discover_model_checkpoints() -> list[str]:
    model_dir = _repo_root() / "Model"
    if not model_dir.exists():
        return []
    return sorted(
        p.relative_to(_repo_root()).as_posix()
        for p in model_dir.rglob("*")
        if p.is_file() and p.suffix in {".pth", ".pt"}
    )


def _read_material_json() -> dict | None:
    material_file = _data_dir() / "material.json"
    if not material_file.exists():
        return None
    with material_file.open("r", encoding="utf-8") as f:
        return json.load(f)


def _load_material_physics() -> dict:
    raw = _read_material_json()
    if raw:
        props = raw["thermal_properties"]
        cond_data = props["thermal_conductivity"]
        return {
            "name": raw["material_name"],
            "type": raw["material_type"],
            "density": props["density"]["value"],
            "specific_heat": props["specific_heat"]["value"],
            "table": cond_data["table"],
            "valid_range": cond_data["validated_interpolation_range"],
            "heat_generation": raw["model_assumptions"]["heat_generation"],
            "source": "Data/material.json",
        }
    return {
        "name": "Inconel 718",
        "type": "Nickel-based superalloy",
        "density": 8220,
        "specific_heat": 420,
        "table": DEFAULT_CONDUCTIVITY_TABLE,
        "valid_range": [20, 650],
        "heat_generation": 0,
        "source": "default-spec",
    }


def load_material_summary() -> dict:
    mat = _load_material_physics()
    return {
        "name": mat["name"],
        "type": mat["type"],
        "density_kg_m3": mat["density"],
        "specific_heat_j_kg_k": mat["specific_heat"],
        "conductivity_range_c": mat["valid_range"],
        "source": mat["source"],
    }


def _conductivity_and_slope(temp_c: float, table: list[list[float]]) -> tuple[float, float]:
    if temp_c <= table[0][0]:
        return float(table[0][1]), 0.0
    if temp_c >= table[-1][0]:
        return float(table[-1][1]), 0.0
    for i in range(len(table) - 1):
        t1, k1 = table[i]
        t2, k2 = table[i + 1]
        if t1 <= temp_c <= t2:
            slope = (k2 - k1) / (t2 - t1)
            k = k1 + slope * (temp_c - t1)
            return round(k, 3), round(slope, 6)
    return float(table[-1][1]), 0.0


def _interpolate_conductivity(temp_c: float, table: list[list[float]]) -> float:
    return _conductivity_and_slope(temp_c, table)[0]


def estimate_thermal_conductivity(samples: list[dict]) -> dict:
    mat = _load_material_physics()
    valid_range = mat["valid_range"]

    avg_temp_c = round(sum(s["temperature_c"] for s in samples) / len(samples), 2)
    within_range = valid_range[0] <= avg_temp_c <= valid_range[1]
    estimated_k = _interpolate_conductivity(avg_temp_c, mat["table"])

    return {
        "material": mat["name"],
        "sample_count": len(samples),
        "avg_temperature_c": avg_temp_c,
        "estimated_conductivity_w_mk": estimated_k,
        "within_validated_range": within_range,
        "validated_range_c": valid_range,
        "mode": "table-interpolation-baseline",
        "is_placeholder": True,
        "note": "Baseline table interpolation across sensor temperatures; Week 3 will connect inverse PINN parameter discovery.",
    }


def get_model_benchmarks(
    num_points: int = 100,
    model: ModelSelector = "baseline",
) -> dict:
    start = time.perf_counter()
    simulate_turbine_snapshot(t=10.0, num_points=num_points, model=model)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 3)

    if model == "pinn":
        sensor_eval = evaluate_against_sensors(limit=100, model="pinn")
        return {
            "model_architecture": "AeroTwinPINN (4 -> 64x4 Tanh -> 1)",
            "mode": "pinn-checkpoint",
            "validation_status": "checkpoint_evaluated_on_sensors",
            "is_placeholder": False,
            "sample_points": num_points,
            "inference_ms": elapsed_ms,
            "accuracy_r2": None,
            "mse": round(sensor_eval["rmse_c"] ** 2, 3),
            "material": load_material_summary(),
            "note": f"Measured trained PINN checkpoint inference latency across {num_points} blade points; sensor MAE {sensor_eval['mae_c']} C.",
        }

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
        "note": "Measured backend inference latency for sample points; pass model=pinn to benchmark saved weights.",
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


def _finite_diff_derivatives(
    x: float,
    y: float,
    z: float,
    t: float,
    model: ModelSelector = "baseline",
    eps: float = 1e-3,
    dt: float = 1e-3,
) -> dict[str, float]:
    """Compute central finite-difference spatial and time derivatives at (x, y, z, t)."""
    center = _raw_temperature_k(x, y, z, t, model=model)
    dT_dx = (_raw_temperature_k(x + eps, y, z, t, model=model) - _raw_temperature_k(x - eps, y, z, t, model=model)) / (2.0 * eps)
    dT_dy = (_raw_temperature_k(x, y + eps, z, t, model=model) - _raw_temperature_k(x, y - eps, z, t, model=model)) / (2.0 * eps)
    dT_dz = (_raw_temperature_k(x, y, z + eps, t, model=model) - _raw_temperature_k(x, y, z - eps, t, model=model)) / (2.0 * eps)

    d2T_dx2 = (_raw_temperature_k(x + eps, y, z, t, model=model) - 2.0 * center + _raw_temperature_k(x - eps, y, z, t, model=model)) / (eps * eps)
    d2T_dy2 = (_raw_temperature_k(x, y + eps, z, t, model=model) - 2.0 * center + _raw_temperature_k(x, y - eps, z, t, model=model)) / (eps * eps)
    d2T_dz2 = (_raw_temperature_k(x, y, z + eps, t, model=model) - 2.0 * center + _raw_temperature_k(x, y, z - eps, t, model=model)) / (eps * eps)

    t_prev = max(0.0, t - dt)
    t_next = t + dt
    dT_dt = (_raw_temperature_k(x, y, z, t_next, model=model) - _raw_temperature_k(x, y, z, t_prev, model=model)) / (t_next - t_prev)

    return {
        "dT_dt": dT_dt,
        "dT_dx": dT_dx,
        "dT_dy": dT_dy,
        "dT_dz": dT_dz,
        "d2T_dx2": d2T_dx2,
        "d2T_dy2": d2T_dy2,
        "d2T_dz2": d2T_dz2,
    }


def evaluate_physics_audit(
    t: float = 10.0,
    num_points: int = 30,
    model: ModelSelector = "baseline",
) -> dict:
    """Evaluate 3D transient heat-equation residuals across sampled blade points."""
    mat = _load_material_physics()
    coords = generate_blade_grid(num_points)
    residuals: list[float] = []
    conductivities: list[float] = []

    for x, y, z in coords:
        temp_c = _raw_temperature_k(x, y, z, t, model=model) - 273.15
        k, dk_dt = _conductivity_and_slope(temp_c, mat["table"])
        derivs = _finite_diff_derivatives(x, y, z, t, model=model)
        res = calculate_heat_residual(
            dT_dt=derivs["dT_dt"],
            dT_dx=derivs["dT_dx"],
            dT_dy=derivs["dT_dy"],
            dT_dz=derivs["dT_dz"],
            d2T_dx2=derivs["d2T_dx2"],
            d2T_dy2=derivs["d2T_dy2"],
            d2T_dz2=derivs["d2T_dz2"],
            density=mat["density"],
            specific_heat=mat["specific_heat"],
            conductivity=k,
            conductivity_slope=dk_dt,
            heat_generation=mat["heat_generation"],
        )
        residuals.append(res)
        conductivities.append(k)

    mean_abs = sum(abs(r) for r in residuals) / len(residuals)
    rms = math.sqrt(sum(r * r for r in residuals) / len(residuals))
    max_abs = max(abs(r) for r in residuals)
    is_pinn = model == "pinn"

    return {
        "t": t,
        "material": mat["name"],
        "sample_points": num_points,
        "mean_abs_residual": round(mean_abs, 4),
        "rms_residual": round(rms, 4),
        "max_abs_residual": round(max_abs, 4),
        "avg_conductivity_w_mk": round(sum(conductivities) / len(conductivities), 3),
        "pde_equation": "rho * cp * dT/dt - k(T) * Laplacian(T) - (dk/dT) * |grad(T)|^2 - Q = 0",
        "mode": "pinn-pde-audit" if is_pinn else "baseline-pde-audit",
        "is_placeholder": not is_pinn,
        "note": (
            "Evaluates 3D heat-equation PDE residuals across blade points using the trained AeroTwinPINN checkpoint."
            if is_pinn
            else "Evaluates 3D heat-equation PDE residuals across blade points using Validation/residuals.py and Data/material.json."
        ),
    }


def evaluate_against_sensors(
    limit: int = 100,
    model: ModelSelector = "baseline",
) -> dict:
    """Compare active predictions against observed sensor readings and list model checkpoints."""
    source, rows = _read_sensor_rows()
    selected = rows[:limit]

    errors: list[float] = []
    abs_errors: list[float] = []
    observed_temps: list[float] = []
    predicted_temps: list[float] = []
    comparisons: list[dict] = []

    for row in selected:
        obs_c = row["temperature_c"]
        pred_c = _predict_temperature_c(
            row["x"], row["y"], row["z"], row["t"], model=model
        )
        err = pred_c - obs_c
        abs_err = round(abs(err), 3)
        errors.append(err)
        abs_errors.append(abs(err))
        observed_temps.append(obs_c)
        predicted_temps.append(pred_c)
        if len(comparisons) < 5:
            comparisons.append(
                {
                    "x": row["x"],
                    "y": row["y"],
                    "z": row["z"],
                    "t": row["t"],
                    "observed_c": obs_c,
                    "predicted_c": pred_c,
                    "abs_error_c": abs_err,
                }
            )

    count = len(selected)
    mae_c = sum(abs_errors) / count
    rmse_c = math.sqrt(sum(e * e for e in errors) / count)
    mode_label = _model_mode_label(model)
    note = (
        "Loaded trained AeroTwinPINN checkpoint weights against Data/sensor_data.csv."
        if model == "pinn"
        else "Baseline predictions compared against Data/sensor_data.csv; pass model=pinn to evaluate trained weights."
    )

    return {
        "source": source,
        "sample_count": count,
        "mae_c": round(mae_c, 3),
        "rmse_c": round(rmse_c, 3),
        "max_abs_error_c": round(max(abs_errors), 3),
        "mean_observed_c": round(sum(observed_temps) / count, 3),
        "mean_predicted_c": round(sum(predicted_temps) / count, 3),
        "available_checkpoints": _discover_model_checkpoints(),
        "sample_comparisons": comparisons,
        "mode": mode_label,
        "note": note,
    }


def _percent_reduction(before: float, after: float) -> float:
    if before <= 0:
        return 0.0
    return round(((before - after) / before) * 100.0, 2)


def compare_baseline_vs_pinn(
    sample_limit: int = 100,
    t: float = 10.0,
    num_points: int = 30,
) -> dict:
    """Compare baseline predictions against trained PINN weights across error, PDE residual, and latency."""
    base_eval = evaluate_against_sensors(limit=sample_limit, model="baseline")
    pinn_eval = evaluate_against_sensors(limit=sample_limit, model="pinn")
    base_audit = evaluate_physics_audit(t=t, num_points=num_points, model="baseline")
    pinn_audit = evaluate_physics_audit(t=t, num_points=num_points, model="pinn")
    base_bench = get_model_benchmarks(num_points=num_points, model="baseline")
    pinn_bench = get_model_benchmarks(num_points=num_points, model="pinn")
    pinn_info = get_model_info_metadata(model="pinn")

    return {
        "active_checkpoint": pinn_info["checkpoint_path"],
        "parameter_count": pinn_info["parameter_count"],
        "normalization_mode": pinn_info["normalization_mode"],
        "sensor_evaluation": {
            "source": pinn_eval["source"],
            "sample_count": pinn_eval["sample_count"],
            "baseline_mae_c": base_eval["mae_c"],
            "pinn_mae_c": pinn_eval["mae_c"],
            "baseline_rmse_c": base_eval["rmse_c"],
            "pinn_rmse_c": pinn_eval["rmse_c"],
            "mae_reduction_pct": _percent_reduction(base_eval["mae_c"], pinn_eval["mae_c"]),
        },
        "physics_audit": {
            "t": t,
            "sample_points": num_points,
            "baseline_mean_residual": base_audit["mean_abs_residual"],
            "pinn_mean_residual": pinn_audit["mean_abs_residual"],
            "residual_reduction_pct": _percent_reduction(
                base_audit["mean_abs_residual"], pinn_audit["mean_abs_residual"]
            ),
        },
        "latency": {
            "sample_points": num_points,
            "baseline_ms": base_bench["inference_ms"],
            "pinn_ms": pinn_bench["inference_ms"],
        },
    }
