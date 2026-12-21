
import random
from pathlib import Path

try:
    import deepxde as dde  # type: ignore[import-not-found]
except ImportError as exc:
    raise ImportError(
        "DeepXDE is required. Install it with: pip install deepxde"
    ) from exc
import numpy as np
import pandas as pd
import torch

from pinn_physics import (
    heat_equation_pde,
    normalize_inputs,
    temperature_output_transform
)


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

COLLOCATION_FILE = PROJECT_ROOT / "Data" / "collocation_points.csv"
SENSOR_FILE = PROJECT_ROOT / "Data" / "sensor_data.csv"

OUTPUT_DIR = PROJECT_ROOT / "Model" / "week2_results"
OUTPUT_DIR.mkdir(exist_ok=True)

SEED = 42
EPOCHS = 3000
LEARNING_RATE = 0.001

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

print("========== AEROTWIN WEEK 2 PINN TRAINING ==========")


# --------------------------------------------------
# 2. LOAD EXISTING DATASETS
# --------------------------------------------------

collocation_df = pd.read_csv(COLLOCATION_FILE)
sensor_df = pd.read_csv(SENSOR_FILE)

collocation_points = collocation_df[
    ["x", "y", "z", "t"]
].to_numpy(dtype=np.float32)

sensor_inputs = sensor_df[
    ["x", "y", "z", "t"]
].to_numpy(dtype=np.float32)

sensor_temperatures = sensor_df[
    ["temperature"]
].to_numpy(dtype=np.float32)

print("Collocation points:", len(collocation_points))
print("Sensor observations:", len(sensor_inputs))


# --------------------------------------------------
# 3. TRAIN / TEST SPLIT FOR SENSOR DATA
# --------------------------------------------------

indices = np.random.permutation(len(sensor_inputs))

split_index = int(0.8 * len(indices))

train_indices = indices[:split_index]
test_indices = indices[split_index:]

X_train = sensor_inputs[train_indices]
y_train = sensor_temperatures[train_indices]

X_test = sensor_inputs[test_indices]
y_test = sensor_temperatures[test_indices]

print("Sensor training samples:", len(X_train))
print("Sensor testing samples:", len(X_test))


# --------------------------------------------------
# 4. DEFINE SPATIAL AND TIME DOMAINS
# --------------------------------------------------

spatial_domain = dde.geometry.Cuboid(
    [0, 0, 0],
    [1, 1, 1]
)

time_domain = dde.geometry.TimeDomain(0, 10)

geometry = dde.geometry.GeometryXTime(
    spatial_domain,
    time_domain
)


# --------------------------------------------------
# 5. DEFINE SENSOR OBSERVATION CONDITION
# --------------------------------------------------

sensor_condition = dde.icbc.PointSetBC(
    X_train,
    y_train,
    component=0
)


# --------------------------------------------------
# 6. CREATE DEEPXDE PDE DATASET
# --------------------------------------------------

data = dde.data.TimePDE(
    geometry,
    heat_equation_pde,
    [sensor_condition],
    num_domain=0,
    num_boundary=0,
    num_initial=0,
    anchors=collocation_points
)


# --------------------------------------------------
# 7. BUILD NEURAL NETWORK
# --------------------------------------------------

net = dde.nn.FNN(
    [4, 64, 64, 64, 1],
    "tanh",
    "Glorot normal"
)

# Use Week 1 input normalization
net.apply_feature_transform(normalize_inputs)

# Predict temperature in Celsius
net.apply_output_transform(temperature_output_transform)


# --------------------------------------------------
# 8. CREATE PINN MODEL
# --------------------------------------------------

model = dde.Model(data, net)

model.compile(
    "adam",
    lr=LEARNING_RATE,
    loss_weights=[1000, 1]
)


# --------------------------------------------------
# 9. TRAIN THE PINN
# --------------------------------------------------

print("\nStarting PINN training...")

losshistory, train_state = model.train(
    iterations=EPOCHS,
    display_every=250
)


# --------------------------------------------------
# 10. EVALUATE ON UNSEEN SENSOR DATA
# --------------------------------------------------

predictions = model.predict(X_test)

mae = np.mean(np.abs(predictions - y_test))

rmse = np.sqrt(
    np.mean((predictions - y_test) ** 2)
)

ss_res = np.sum((y_test - predictions) ** 2)

ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)

r2 = 1 - (ss_res / ss_tot)

print("\n========== SENSOR EVALUATION ==========")
print(f"MAE:  {mae:.4f} C")
print(f"RMSE: {rmse:.4f} C")
print(f"R2:   {r2:.4f}")


# --------------------------------------------------
# 11. SAVE TRAINED MODEL
# --------------------------------------------------

model_path = OUTPUT_DIR / "aerotwin_week2"

model.save(str(model_path))

np.save(
    OUTPUT_DIR / "sensor_predictions.npy",
    predictions
)

np.save(
    OUTPUT_DIR / "sensor_actual.npy",
    y_test
)


# --------------------------------------------------
# 12. SAVE EVALUATION METRICS
# --------------------------------------------------

metrics = {
    "epochs": EPOCHS,
    "collocation_points": len(collocation_points),
    "sensor_training_samples": len(X_train),
    "sensor_testing_samples": len(X_test),
    "MAE_C": float(mae),
    "RMSE_C": float(rmse),
    "R2": float(r2),
    "physics_loss_weight": 1000,
    "sensor_loss_weight": 1
}

pd.DataFrame([metrics]).to_csv(
    OUTPUT_DIR / "evaluation_metrics.csv",
    index=False
)

print("\n========== TRAINING COMPLETED ==========")
print("Model and evaluation results saved in:")
print(OUTPUT_DIR)
