"""2D domain and boundary coordinate sampling utilities for AeroTwin PINNs."""

import numpy as np


def sample_interior_points(
    n_points: int,
    x_bounds: tuple[float, float] = (0.0, 1.0),
    y_bounds: tuple[float, float] = (0.0, 1.0),
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """Sample uniformly distributed interior collocation points (x, y) in a 2D box."""
    if n_points <= 0:
        raise ValueError("n_points must be positive")
    rng = np.random.default_rng(seed)
    x = rng.uniform(x_bounds[0], x_bounds[1], size=(n_points, 1))
    y = rng.uniform(y_bounds[0], y_bounds[1], size=(n_points, 1))
    return x, y


def sample_boundary_points(
    n_per_edge: int,
    x_bounds: tuple[float, float] = (0.0, 1.0),
    y_bounds: tuple[float, float] = (0.0, 1.0),
    seed: int = 42,
) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Sample points along the four edges (inlet, outlet, bottom_wall, top_wall) of a 2D box."""
    if n_per_edge <= 0:
        raise ValueError("n_per_edge must be positive")
    rng = np.random.default_rng(seed)
    x_min, x_max = x_bounds
    y_min, y_max = y_bounds

    # Map each edge name to (fixed_axis, fixed_value, free_bounds)
    edge_specs = {
        "inlet": ("x", x_min, y_bounds),
        "outlet": ("x", x_max, y_bounds),
        "bottom_wall": ("y", y_min, x_bounds),
        "top_wall": ("y", y_max, x_bounds),
    }

    boundaries: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for name, (fixed_axis, fixed_val, free_bounds) in edge_specs.items():
        fixed_vals = np.full((n_per_edge, 1), fixed_val, dtype=float)
        free_vals = rng.uniform(free_bounds[0], free_bounds[1], size=(n_per_edge, 1))
        boundaries[name] = (
            (fixed_vals, free_vals) if fixed_axis == "x" else (free_vals, fixed_vals)
        )
    return boundaries


if __name__ == "__main__":
    x_int, y_int = sample_interior_points(1000)
    print(f"Interior points: x={x_int.shape}, y={y_int.shape}")
    bc = sample_boundary_points(100)
    for edge, (xb, yb) in bc.items():
        print(f"  {edge}: x={xb.shape} [{xb.min():.2f}, {xb.max():.2f}], y={yb.shape} [{yb.min():.2f}, {yb.max():.2f}]")
