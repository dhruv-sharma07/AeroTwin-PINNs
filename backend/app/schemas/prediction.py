"""Schemas for turbine blade thermal prediction endpoints."""

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    """Spatial-temporal coordinates on the turbine blade."""

    x: float = Field(..., description="X spatial coordinate (normalized)")
    y: float = Field(..., description="Y spatial coordinate (normalized)")
    z: float = Field(..., description="Z spatial coordinate (normalized)")
    t: float = Field(..., ge=0.0, le=10.0, description="Simulation time in seconds (0 to 10)")


class PredictionResponse(BaseModel):
    """Predicted temperature output for a given coordinate and timestamp."""

    x: float
    y: float
    z: float
    t: float
    temperature: float
    unit: str = "K"
    mode: str = "mock-baseline"
