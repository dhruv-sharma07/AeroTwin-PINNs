"""WebSocket route for streaming live turbine thermal updates."""

import asyncio
from typing import Literal

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from backend.app.services.thermal_service import (
    MAX_SIMULATION_TIME,
    evaluate_thermal_alerts,
)

router = APIRouter(tags=["stream"])


@router.websocket("/ws/simulate")
async def stream_simulation(
    websocket: WebSocket,
    start_t: float = Query(0.0, ge=0.0, le=MAX_SIMULATION_TIME),
    end_t: float = Query(MAX_SIMULATION_TIME, ge=0.0, le=MAX_SIMULATION_TIME),
    step: float = Query(2.0, gt=0.0, le=10.0),
    delay: float = Query(0.2, ge=0.0, le=5.0),
    num_points: int = Query(30, ge=5, le=500),
    model: Literal["baseline", "pinn"] = Query("baseline"),
) -> None:
    """Stream temperature stats and alert status over time from start_t to end_t."""
    await websocket.accept()
    if end_t < start_t:
        await websocket.close(code=1008, reason="end_t must be >= start_t")
        return

    current_t = start_t
    try:
        while current_t <= end_t + 1e-9:
            payload = evaluate_thermal_alerts(
                t=round(current_t, 3),
                num_points=num_points,
                model=model,
            )
            await websocket.send_json(payload)
            if delay > 0:
                await asyncio.sleep(delay)
            current_t += step
        await websocket.close()
    except WebSocketDisconnect:
        pass
