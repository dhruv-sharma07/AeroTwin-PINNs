
import json
from pathlib import Path

import deepxde as dde  # type: ignore[reportMissingImports]
import torch


# --------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

NORMALIZATION_FILE = PROJECT_ROOT / "Model" / "normalization.json"
MATERIAL_FILE = PROJECT_ROOT / "Data" / "material.json"

# Demonstration reference scales
LENGTH_SCALE_X = 1.0  # metres
LENGTH_SCALE_Y = 1.0  # metres
LENGTH_SCALE_Z = 1.0  # metres
TIME_SCALE = 1.0      # seconds


# --------------------------------------------------
# 2. LOAD PROJECT DATA
# --------------------------------------------------

with open(NORMALIZATION_FILE, "r") as file:
    normalization = json.load(file)

with open(MATERIAL_FILE, "r") as file:
    material = json.load(file)

INPUT_MEAN = normalization["input_mean"]
INPUT_STD = normalization["input_std"]

thermal_properties = material["thermal_properties"]

DENSITY = thermal_properties["density"]["value"]
SPECIFIC_HEAT = thermal_properties["specific_heat"]["value"]

conductivity_data = thermal_properties["thermal_conductivity"]

VALID_MIN, VALID_MAX = conductivity_data["validated_interpolation_range"]

CONDUCTIVITY_TABLE = conductivity_data["table"]

HEAT_GENERATION = material["model_assumptions"]["heat_generation"]

TEMPERATURE_KNOTS = torch.tensor(
    [row[0] for row in CONDUCTIVITY_TABLE],
    dtype=torch.float32
)

CONDUCTIVITY_VALUES = torch.tensor(
    [row[1] for row in CONDUCTIVITY_TABLE],
    dtype=torch.float32
)


# --------------------------------------------------
# 3. NORMALIZE NETWORK INPUTS
# --------------------------------------------------

def normalize_inputs(inputs):
    mean = torch.tensor(
        INPUT_MEAN,
        dtype=inputs.dtype,
        device=inputs.device
    )

    std = torch.tensor(
        INPUT_STD,
        dtype=inputs.dtype,
        device=inputs.device
    )

    return (inputs - mean) / std


# --------------------------------------------------
# 4. CONVERT NETWORK OUTPUT TO CELSIUS
# --------------------------------------------------

def temperature_output_transform(inputs, outputs):
    return VALID_MIN + (VALID_MAX - VALID_MIN) * torch.sigmoid(outputs)


# --------------------------------------------------
# 5. CALCULATE THERMAL CONDUCTIVITY
# --------------------------------------------------

def calculate_conductivity(temperature):

    knots = TEMPERATURE_KNOTS.to(
        device=temperature.device,
        dtype=temperature.dtype
    )

    values = CONDUCTIVITY_VALUES.to(
        device=temperature.device,
        dtype=temperature.dtype
    )

    indices = torch.bucketize(
        temperature.detach().reshape(-1).contiguous(),
        knots[1:-1]
    )

    indices = indices.clamp(0, len(CONDUCTIVITY_TABLE) - 2)

    t0 = knots[indices]
    t1 = knots[indices + 1]

    k0 = values[indices]
    k1 = values[indices + 1]

    slope = (k1 - k0) / (t1 - t0)

    flat_temperature = temperature.reshape(-1)

    conductivity = k0 + slope * (flat_temperature - t0)

    return (
        conductivity.reshape_as(temperature),
        slope.reshape_as(temperature)
    )


# --------------------------------------------------
# 6. CUSTOM PHYSICS LOSS / HEAT EQUATION RESIDUAL
# --------------------------------------------------

def heat_equation_pde(inputs, outputs):

    # First derivatives
    T_x = dde.grad.jacobian(outputs, inputs, i=0, j=0)
    T_y = dde.grad.jacobian(outputs, inputs, i=0, j=1)
    T_z = dde.grad.jacobian(outputs, inputs, i=0, j=2)
    T_t = dde.grad.jacobian(outputs, inputs, i=0, j=3)

    # Convert derivatives to physical reference scales
    T_x_physical = T_x / LENGTH_SCALE_X
    T_y_physical = T_y / LENGTH_SCALE_Y
    T_z_physical = T_z / LENGTH_SCALE_Z
    T_t_physical = T_t / TIME_SCALE

    # Second spatial derivatives
    T_xx = dde.grad.hessian(
        outputs, inputs, component=0, i=0, j=0
    ) / (LENGTH_SCALE_X ** 2)

    T_yy = dde.grad.hessian(
        outputs, inputs, component=0, i=1, j=1
    ) / (LENGTH_SCALE_Y ** 2)

    T_zz = dde.grad.hessian(
        outputs, inputs, component=0, i=2, j=2
    ) / (LENGTH_SCALE_Z ** 2)

    laplacian = T_xx + T_yy + T_zz

    # Thermal conductivity and its temperature slope
    conductivity, conductivity_slope = calculate_conductivity(
        outputs
    )

    gradient_squared = (
        T_x_physical ** 2
        + T_y_physical ** 2
        + T_z_physical ** 2
    )

    # Variable-conductivity heat equation
    residual = (
        DENSITY * SPECIFIC_HEAT * T_t_physical
        - conductivity * laplacian
        - conductivity_slope * gradient_squared
        - HEAT_GENERATION
    )

    # Normalize residual for numerical stability
    residual_scale = (
        DENSITY * SPECIFIC_HEAT
        * (VALID_MAX - VALID_MIN)
        / TIME_SCALE
    )

    normalized_residual = residual / residual_scale

    return [normalized_residual]


# --------------------------------------------------
# 7. DISPLAY CONFIGURATION
# --------------------------------------------------

if __name__ == "__main__":

    print("========== AEROTWIN WEEK 2 PHYSICS ==========")

    print("DeepXDE version:", dde.__version__)
    print("Backend:", dde.backend.backend_name)

    print("Material:", material["material_name"])
    print("Density:", DENSITY, "kg/m3")
    print("Specific heat:", SPECIFIC_HEAT, "J/(kg-K)")

    print("Conductivity range:", VALID_MIN, "-", VALID_MAX, "C")

    print("Input normalization loaded:", len(INPUT_MEAN), "features")

    print(
        "Reference length scales:",
        LENGTH_SCALE_X,
        LENGTH_SCALE_Y,
        LENGTH_SCALE_Z,
        "metres"
    )

    print("Reference time scale:", TIME_SCALE, "seconds")

    print("Heat equation physics function loaded successfully.")
