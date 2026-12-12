"""Thermal prediction and simulation API routes."""

from fastapi import APIRouter, Query

from backend.app.schemas.prediction import (
    ModelInfoResponse,
    PredictionRequest,
    PredictionResponse,
    SimulationResponse,
)
from backend.app.services.thermal_service import (
    predict_point_temperature,
    simulate_turbine_snapshot,
)

router = APIRouter(prefix="/api/v1", tags=["predictions"])


@router.post("/predict", response_model=PredictionResponse)
def predict_temperature(payload: PredictionRequest) -> PredictionResponse:
    """Predict turbine blade temperature at coordinate (x, y, z) and time t."""
    temp_k = predict_point_temperature(payload.x, payload.y, payload.z, payload.t)
    return PredictionResponse(
        x=payload.x,
        y=payload.y,
        z=payload.z,
        t=payload.t,
        temperature=temp_k,
    )


@router.get("/simulate", response_model=SimulationResponse)
def simulate_snapshot(
    t: float = Query(0.0, ge=0.0, le=10.0, description="Simulation time in seconds (0 to 10)"),
    num_points: int = Query(30, ge=5, le=500, description="Number of blade sample points"),
) -> SimulationResponse:
    """Return a temperature distribution snapshot across sample turbine points at time t."""
    snapshot = simulate_turbine_snapshot(t=t, num_points=num_points)
    return SimulationResponse(**snapshot)


@router.get("/model-info", response_model=ModelInfoResponse)
def get_model_info() -> ModelInfoResponse:
    """Return active model status and validation metadata for the dashboard."""
    return ModelInfoResponse(
        model_name="AeroTwin-PINN (Mock Placeholder)",
        status="ready",
        mode="mock-baseline",
        supported_time_range=[0.0, 10.0],
        accuracy_r2=None,
        mse=None,
    )
