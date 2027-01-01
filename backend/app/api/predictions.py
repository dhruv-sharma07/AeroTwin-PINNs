"""Thermal prediction and simulation API routes."""

from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from backend.app.schemas.prediction import (
    BenchmarkResponse,
    EvaluationResponse,
    InverseRequest,
    InverseResponse,
    ModelComparisonResponse,
    ModelInfoResponse,
    PhysicsAuditResponse,
    PredictionRequest,
    PredictionResponse,
    RegionsResponse,
    SensorDatasetResponse,
    SimulationResponse,
    ThermalAlertResponse,
    TimelineResponse,
)
from backend.app.services.thermal_service import (
    MAX_SIMULATION_TIME,
    compare_baseline_vs_pinn,
    estimate_thermal_conductivity,
    evaluate_against_sensors,
    evaluate_physics_audit,
    evaluate_thermal_alerts,
    get_model_benchmarks,
    get_model_info_metadata,
    get_regional_temperatures,
    get_sensor_dataset,
    predict_point_temperature,
    simulate_timeline,
    simulate_turbine_snapshot,
)

router = APIRouter(prefix="/api/v1", tags=["predictions"])


@router.post("/predict", response_model=PredictionResponse)
def predict_temperature(payload: PredictionRequest) -> PredictionResponse:
    """Predict turbine blade temperature at coordinate (x, y, z) and time t."""
    try:
        temp_k = predict_point_temperature(
            payload.x, payload.y, payload.z, payload.t, model=payload.model
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return PredictionResponse(
        x=payload.x,
        y=payload.y,
        z=payload.z,
        t=payload.t,
        temperature=temp_k,
        mode="pinn-checkpoint" if payload.model == "pinn" else "mock-baseline",
    )


@router.get("/simulate", response_model=SimulationResponse)
def simulate_snapshot(
    t: float = Query(
        0.0,
        ge=0.0,
        le=MAX_SIMULATION_TIME,
        description=f"Simulation time in seconds (0 to {int(MAX_SIMULATION_TIME)})",
    ),
    num_points: int = Query(30, ge=5, le=500, description="Number of blade sample points"),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> SimulationResponse:
    """Return a temperature distribution snapshot across sample turbine points at time t."""
    snapshot = simulate_turbine_snapshot(t=t, num_points=num_points, model=model)
    return SimulationResponse(**snapshot)


@router.get("/model-info", response_model=ModelInfoResponse)
def get_model_info(
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> ModelInfoResponse:
    """Return active model status, checkpoint metadata, and validation summary."""
    return ModelInfoResponse(**get_model_info_metadata(model=model))


@router.get("/simulate-timeline", response_model=TimelineResponse)
def get_simulation_timeline(
    steps: int = Query(13, ge=2, le=61, description="Number of time steps between 0s and t_end"),
    num_points: int = Query(30, ge=5, le=500, description="Number of blade sample points per frame"),
    t_end: float = Query(
        MAX_SIMULATION_TIME,
        gt=0.0,
        le=MAX_SIMULATION_TIME,
        description="End timestamp in seconds (up to 60s)",
    ),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> TimelineResponse:
    """Return cached time-series snapshots across 0s..t_end for frontend slider playback."""
    timeline = simulate_timeline(steps=steps, num_points=num_points, t_end=t_end, model=model)
    return TimelineResponse(**timeline)


@router.get("/alerts", response_model=ThermalAlertResponse)
def get_thermal_alerts(
    t: float = Query(
        0.0,
        ge=0.0,
        le=MAX_SIMULATION_TIME,
        description=f"Simulation time in seconds (0 to {int(MAX_SIMULATION_TIME)})",
    ),
    num_points: int = Query(30, ge=5, le=500, description="Number of blade sample points"),
    warning_threshold: float = Query(600.0, ge=300.0, description="Warning temperature in Kelvin"),
    critical_threshold: float = Query(680.0, ge=300.0, description="Critical temperature in Kelvin"),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> ThermalAlertResponse:
    """Detect the hottest blade coordinate at time t and classify thermal alert severity."""
    if critical_threshold <= warning_threshold:
        raise HTTPException(
            status_code=422,
            detail="critical_threshold must be greater than warning_threshold",
        )
    alert = evaluate_thermal_alerts(
        t=t,
        num_points=num_points,
        warning_threshold=warning_threshold,
        critical_threshold=critical_threshold,
        model=model,
    )
    return ThermalAlertResponse(**alert)


@router.get("/regions", response_model=RegionsResponse)
def get_turbine_regions(
    t: float = Query(0.0, ge=0.0, le=MAX_SIMULATION_TIME),
    unit: Literal["C", "K"] = Query("C"),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> RegionsResponse:
    """Return temperatures for the 6 turbine regions shown in the 3D UI."""
    data = get_regional_temperatures(t=t, unit=unit, model=model)
    return RegionsResponse(**data)


@router.get("/benchmarks", response_model=BenchmarkResponse)
def get_benchmarks(
    num_points: int = Query(100, ge=10, le=1000, description="Number of blade points to time"),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> BenchmarkResponse:
    """Return live backend inference timing, material metadata, and validation status."""
    return BenchmarkResponse(**get_model_benchmarks(num_points=num_points, model=model))


@router.post("/inverse", response_model=InverseResponse)
def estimate_conductivity(payload: InverseRequest) -> InverseResponse:
    """Estimate material thermal conductivity (k) from sensor temperature readings."""
    sample_dicts = [s.model_dump() for s in payload.samples]
    return InverseResponse(**estimate_thermal_conductivity(sample_dicts))


@router.get("/sensors", response_model=SensorDatasetResponse)
def get_sensors(
    limit: int = Query(
        20,
        ge=3,
        le=100,
        description="Number of sensor observations to return (3 to 100)",
    ),
) -> SensorDatasetResponse:
    """Return observed turbine sensor points from Data/sensor_data.csv for inverse analysis."""
    return SensorDatasetResponse(**get_sensor_dataset(limit=limit))


@router.get("/physics-audit", response_model=PhysicsAuditResponse)
def get_physics_audit(
    t: float = Query(
        10.0,
        ge=0.0,
        le=MAX_SIMULATION_TIME,
        description=f"Simulation time in seconds (0 to {int(MAX_SIMULATION_TIME)})",
    ),
    num_points: int = Query(30, ge=5, le=200, description="Number of blade points to audit"),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> PhysicsAuditResponse:
    """Evaluate 3D transient heat-equation PDE residuals across sampled blade points."""
    return PhysicsAuditResponse(**evaluate_physics_audit(t=t, num_points=num_points, model=model))


@router.get("/evaluate", response_model=EvaluationResponse)
def get_sensor_evaluation(
    limit: int = Query(
        100,
        ge=3,
        le=100,
        description="Number of sensor points from Data/sensor_data.csv to evaluate (3 to 100)",
    ),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> EvaluationResponse:
    """Compare active or trained PINN predictions against observed sensor readings."""
    return EvaluationResponse(**evaluate_against_sensors(limit=limit, model=model))


@router.get("/compare", response_model=ModelComparisonResponse)
def compare_models(
    sample_limit: int = Query(100, ge=3, le=100, description="Sensor sample count (3 to 100)"),
    t: float = Query(10.0, ge=0.0, le=MAX_SIMULATION_TIME, description="Simulation time in seconds"),
    num_points: int = Query(30, ge=10, le=200, description="Number of blade points to audit"),
) -> ModelComparisonResponse:
    """Compare mock baseline vs trained PINN accuracy, PDE residuals, and latency."""
    return ModelComparisonResponse(
        **compare_baseline_vs_pinn(sample_limit=sample_limit, t=t, num_points=num_points)
    )
