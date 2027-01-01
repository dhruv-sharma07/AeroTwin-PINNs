"""Schemas for turbine blade thermal prediction endpoints."""

from typing import Literal

from pydantic import BaseModel, Field

from backend.app.services.thermal_service import MAX_SIMULATION_TIME


class PredictionRequest(BaseModel):
    """Spatial-temporal coordinates on the turbine blade."""

    x: float = Field(..., description="X spatial coordinate (normalized)")
    y: float = Field(..., description="Y spatial coordinate (normalized)")
    z: float = Field(..., description="Z spatial coordinate (normalized)")
    t: float = Field(
        ...,
        ge=0.0,
        le=MAX_SIMULATION_TIME,
        description=f"Simulation time in seconds (0 to {int(MAX_SIMULATION_TIME)})",
    )
    model: Literal["baseline", "pinn"] = Field(
        "baseline",
        description="Prediction backend to query ('baseline' or trained 'pinn' checkpoint)",
    )


class PredictionResponse(BaseModel):
    """Predicted temperature output for a given coordinate and timestamp."""

    x: float
    y: float
    z: float
    t: float
    temperature: float
    unit: str = "K"
    mode: str = "mock-baseline"


class SimulationPoint(BaseModel):
    """Single 3D coordinate sample with its predicted temperature."""

    x: float
    y: float
    z: float
    temperature: float


class SimulationResponse(BaseModel):
    """Temperature distribution snapshot across sample turbine points at time t."""

    t: float
    unit: str = "K"
    mode: str = "mock-baseline"
    min_temp: float
    max_temp: float
    avg_temp: float
    points: list[SimulationPoint]


class ModelInfoResponse(BaseModel):
    """Metadata and validation status for the active thermal model."""

    model_name: str
    status: str
    mode: str
    supported_time_range: list[float]
    accuracy_r2: float | None = None
    mse: float | None = None
    checkpoint_path: str | None = None
    parameter_count: int | None = None
    normalization_mode: str | None = None


class TimelineResponse(BaseModel):
    """Ordered simulation snapshots across the 0s-60s playback window."""

    steps: int
    t_start: float
    t_end: float
    frames: list[SimulationResponse]


class ThermalAlertResponse(BaseModel):
    """Thermal hotspot and safety alert status at simulation timestamp t."""

    t: float
    unit: str = "K"
    mode: str = "mock-baseline"
    status: str
    max_temp: float
    avg_temp: float
    warning_threshold: float
    critical_threshold: float
    hotspot: SimulationPoint
    message: str


class TurbineRegions(BaseModel):
    main_casing: float
    front_ring: float
    rear_ring: float
    rotor_hub: float
    rotor_blades: float
    central_shaft: float


class RegionsResponse(BaseModel):
    simulation_time: float
    temperature_unit: str
    mode: str = "mock-baseline"
    regions: TurbineRegions


class MaterialSummary(BaseModel):
    name: str
    type: str
    density_kg_m3: float
    specific_heat_j_kg_k: float
    conductivity_range_c: list[float]
    source: str


class BenchmarkResponse(BaseModel):
    model_architecture: str
    mode: str
    validation_status: str
    is_placeholder: bool
    sample_points: int
    inference_ms: float
    accuracy_r2: float | None = None
    mse: float | None = None
    material: MaterialSummary
    note: str


class SensorReading(BaseModel):
    x: float
    y: float
    z: float
    t: float = Field(..., ge=0.0, le=MAX_SIMULATION_TIME)
    temperature_c: float = Field(..., ge=-50.0, le=1500.0)


class InverseRequest(BaseModel):
    samples: list[SensorReading] = Field(..., min_length=3, max_length=500)


class InverseResponse(BaseModel):
    material: str
    sample_count: int
    avg_temperature_c: float
    estimated_conductivity_w_mk: float
    within_validated_range: bool
    validated_range_c: list[float]
    mode: str
    is_placeholder: bool
    note: str


class SensorDatasetResponse(BaseModel):
    source: str
    total_available: int
    returned_count: int
    min_temp_c: float
    max_temp_c: float
    avg_temp_c: float
    estimated_conductivity_w_mk: float
    samples: list[SensorReading]


class PhysicsAuditResponse(BaseModel):
    t: float
    material: str
    sample_points: int
    mean_abs_residual: float
    rms_residual: float
    max_abs_residual: float
    avg_conductivity_w_mk: float
    pde_equation: str
    mode: str
    is_placeholder: bool
    note: str


class SensorComparisonSample(BaseModel):
    x: float
    y: float
    z: float
    t: float
    observed_c: float
    predicted_c: float
    abs_error_c: float


class EvaluationResponse(BaseModel):
    source: str
    sample_count: int
    mae_c: float
    rmse_c: float
    max_abs_error_c: float
    mean_observed_c: float
    mean_predicted_c: float
    available_checkpoints: list[str]
    sample_comparisons: list[SensorComparisonSample]
    mode: str
    note: str


class SensorComparisonSummary(BaseModel):
    source: str
    sample_count: int
    baseline_mae_c: float
    pinn_mae_c: float
    baseline_rmse_c: float
    pinn_rmse_c: float
    mae_reduction_pct: float


class PhysicsComparisonSummary(BaseModel):
    t: float
    sample_points: int
    baseline_mean_residual: float
    pinn_mean_residual: float
    residual_reduction_pct: float


class LatencyComparisonSummary(BaseModel):
    sample_points: int
    baseline_ms: float
    pinn_ms: float


class ModelComparisonResponse(BaseModel):
    active_checkpoint: str | None
    parameter_count: int | None
    normalization_mode: str | None
    sensor_evaluation: SensorComparisonSummary
    physics_audit: PhysicsComparisonSummary
    latency: LatencyComparisonSummary
