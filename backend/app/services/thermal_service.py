"""Thermal prediction helpers (mock placeholder until Week 2 PINN integration)."""

from functools import lru_cache
import math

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
