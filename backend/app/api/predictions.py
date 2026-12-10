"""Thermal prediction API routes."""

import math
from fastapi import APIRouter

from backend.app.schemas.prediction import PredictionRequest, PredictionResponse

router = APIRouter(prefix="/api/v1", tags=["predictions"])


def _mock_predict_temperature(x: float, y: float, z: float, t: float) -> float:
    """Placeholder thermal field until the trained PINN model is integrated in Week 2."""
    spatial_term = math.exp(-0.5 * (x * x + y * y + 0.25 * z * z))
    time_growth = 1.0 - math.exp(-0.35 * t)
    return round(300.0 + 450.0 * spatial_term * (0.4 + 0.6 * time_growth), 3)


@router.post("/predict", response_model=PredictionResponse)
def predict_temperature(payload: PredictionRequest) -> PredictionResponse:
    """Predict turbine blade temperature at coordinate (x, y, z) and time t."""
    temp_k = _mock_predict_temperature(payload.x, payload.y, payload.z, payload.t)
    return PredictionResponse(
        x=payload.x,
        y=payload.y,
        z=payload.z,
        t=payload.t,
        temperature=temp_k,
    )
