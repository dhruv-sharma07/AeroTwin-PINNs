
import os
os.environ.setdefault("DDE_BACKEND", "pytorch")

from pathlib import Path

import deepxde as dde  # pyright: ignore[reportMissingImports]
import numpy as np
import pandas as pd
import torch

import os
os.environ.setdefault("DDE_BACKEND", "pytorch")

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import deepxde as dde  # pyright: ignore[reportMissingImports]
import numpy as np
import pandas as pd
import torch

from Model.pinn_physics import (
    normalize_inputs,
    temperature_output_transform,
    heat_equation_pde
)

from Model.pinn_physics import (
    normalize_inputs,
    temperature_output_transform,
    heat_equation_pde
)

# --------------------------------------------------
# 1. PATHS AND CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

COLLOCATION_FILE = ROOT / "Data" / "collocation_points.csv"
CHECKPOINT = ROOT / "Model" / "week2_results" / "aerotwin_week2-3000.pt"

OUTPUT_DIR = ROOT / "Validation" / "week2_results"
OUTPUT_DIR.mkdir(exist_ok=True)

BATCH_SIZE = 512

print("========== AEROTWIN PHYSICS AUDIT ==========")

# --------------------------------------------------
# 2. LOAD COLLOCATION POINTS
# --------------------------------------------------

# Generate independent validation points
rng = np.random.default_rng(123)

points = rng.uniform(
    low=[0, 0, 0, 0],
    high=[1, 1, 1, 10],
    size=(10000, 4)
).astype(np.float32)

print("Collocation points:", len(points))

# --------------------------------------------------
# 3. REBUILD THE TRAINED NETWORK
# --------------------------------------------------

net = dde.nn.FNN(
    [4, 64, 64, 64, 1],
    "tanh",
    "Glorot normal"
)

net.apply_feature_transform(normalize_inputs)
net.apply_output_transform(temperature_output_transform)

checkpoint = torch.load(
    CHECKPOINT,
    map_location="cpu"
)

net.load_state_dict(checkpoint["model_state_dict"])
net.eval()

print("Trained checkpoint loaded successfully.")

# --------------------------------------------------
# 4. CALCULATE PHYSICS RESIDUALS
# --------------------------------------------------

all_residuals = []
all_predictions = []

for start in range(0, len(points), BATCH_SIZE):

    batch = torch.tensor(
        points[start:start + BATCH_SIZE],
        dtype=torch.float32,
        requires_grad=True
    )

    predictions = net(batch)

    residual = heat_equation_pde(
        batch,
        predictions
    )[0]

    all_residuals.append(
        residual.detach().cpu().numpy().reshape(-1)
    )

    all_predictions.append(
        predictions.detach().cpu().numpy().reshape(-1)
    )

    print(
        f"Validated {min(start + BATCH_SIZE, len(points))}"
        f" / {len(points)} points"
    )

residuals = np.concatenate(all_residuals)
predictions = np.concatenate(all_predictions)

# --------------------------------------------------
# 5. CALCULATE PHYSICS METRICS
# --------------------------------------------------

mean_absolute_residual = np.mean(np.abs(residuals))
mean_squared_residual = np.mean(residuals ** 2)
maximum_residual = np.max(np.abs(residuals))
rms_residual = np.sqrt(mean_squared_residual)

print("\n========== PHYSICS AUDIT RESULTS ==========")
print(f"Mean Absolute Residual: {mean_absolute_residual:.8f}")
print(f"Mean Squared Residual:  {mean_squared_residual:.8f}")
print(f"RMS Residual:           {rms_residual:.8f}")
print(f"Maximum Absolute Residual: {maximum_residual:.8f}")

# --------------------------------------------------
# 6. SAVE RESULTS
# --------------------------------------------------

results = pd.DataFrame({
    "x": points[:, 0],
    "y": points[:, 1],
    "z": points[:, 2],
    "t": points[:, 3],
    "predicted_temperature": predictions,
    "physics_residual": residuals
})

results.to_csv(
    OUTPUT_DIR / "physics_residuals.csv",
    index=False
)

metrics = pd.DataFrame([{
    "collocation_points": len(points),
    "mean_absolute_residual": mean_absolute_residual,
    "mean_squared_residual": mean_squared_residual,
    "rms_residual": rms_residual,
    "maximum_absolute_residual": maximum_residual
}])

metrics.to_csv(
    OUTPUT_DIR / "physics_metrics.csv",
    index=False
)

print("\nPhysics audit results saved in:")
print(OUTPUT_DIR)
print("\n========== AUDIT COMPLETED ==========")
