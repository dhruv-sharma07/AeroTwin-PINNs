"""FastAPI entrypoint for the AeroTwin backend."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.predictions import router as predictions_router
from backend.app.api.stream import router as stream_router
from backend.app.services.thermal_service import _discover_model_checkpoints

app = FastAPI(
    title="AeroTwin PINN API",
    description="Backend API serving turbine blade thermal predictions for the AeroTwin digital twin.",
    version="0.1.0",
)

# Allow local React/Vite dev servers to call the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predictions_router)
app.include_router(stream_router)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Verify that the backend service is running and report checkpoint readiness."""
    model_state = "pinn-ready" if _discover_model_checkpoints() else "mock"
    return {
        "status": "ok",
        "service": "aerotwin-backend",
        "model_loaded": model_state,
    }
