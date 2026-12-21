
import torch
import deepxde as dde  # type: ignore[import-not-found]

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from Model.pinn_physics import (
    normalize_inputs,
    temperature_output_transform,
    heat_equation_pde
)

print("========== AUTOGRAD TEST ==========")

# Create a small test neural network
net = dde.nn.FNN(
    [4, 32, 32, 1],
    "tanh",
    "Glorot normal"
)

# Apply Week 1 input normalization
net.apply_feature_transform(normalize_inputs)

# Convert network output to Celsius
net.apply_output_transform(temperature_output_transform)

# Generate 8 demonstration input points
inputs = torch.rand(8, 4)

# Time must be between 0 and 10
inputs[:, 3] *= 10

inputs.requires_grad_(True)

# Predict temperature
outputs = net(inputs)

# Calculate heat equation residual
residual = heat_equation_pde(inputs, outputs)[0]

print("Input shape:", inputs.shape)
print("Prediction shape:", outputs.shape)
print("Residual shape:", residual.shape)

print("Predicted temperatures:")
print(outputs.detach().flatten())

print("Physics residuals:")
print(residual.detach().flatten())

# Check numerical validity
assert torch.isfinite(outputs).all(), "Invalid predictions"
assert torch.isfinite(residual).all(), "Invalid physics residuals"

print("\nPASS: PyTorch autograd derivatives calculated successfully.")
