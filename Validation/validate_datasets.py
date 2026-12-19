
import json
import sys
import numpy as np
import pandas as pd
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).parent.parent
DATA_DIR = PROJECT_DIR / "Data"

COLLOCATION_FILE = DATA_DIR / "collocation_points.csv"
SENSOR_FILE = DATA_DIR / "sensor_data.csv"
MATERIAL_FILE = DATA_DIR / "material.json"

# Expected columns
COLLOCATION_COLUMNS = ["x", "y", "z", "t"]
SENSOR_COLUMNS = ["x", "y", "z", "t", "temperature"]

errors = []


def check(condition, success_message, error_message):
    if condition:
        print("[PASS]", success_message)
    else:
        print("[FAIL]", error_message)
        errors.append(error_message)


def validate_dataset(data, expected_columns, name):

    print(f"\n--- {name} VALIDATION ---")

    check(
        not data.empty,
        f"{name} dataset is not empty",
        f"{name} dataset is empty"
    )

    check(
        list(data.columns) == expected_columns,
        f"{name} columns are correct",
        f"{name} columns are incorrect"
    )

    if list(data.columns) != expected_columns:
        return

    # Check numeric values
    numeric_data = data.apply(pd.to_numeric, errors="coerce")

    check(
        not numeric_data.isnull().any().any(),
        f"{name} contains no missing or non-numeric values",
        f"{name} contains missing or non-numeric values"
    )

    check(
        np.isfinite(numeric_data.to_numpy()).all(),
        f"{name} contains no infinite values",
        f"{name} contains infinite values"
    )

    if not np.isfinite(numeric_data.to_numpy()).all():
        return

    # Coordinate validation
    for column in ["x", "y", "z"]:
        check(
            numeric_data[column].between(0, 1).all(),
            f"{name}: {column} is within [0, 1]",
            f"{name}: {column} is outside [0, 1]"
        )

    check(
        numeric_data["t"].between(0, 10).all(),
        f"{name}: time is within [0, 10]",
        f"{name}: time is outside [0, 10]"
    )

    if "temperature" in numeric_data.columns:
        check(
            numeric_data["temperature"].between(
                MIN_TEMPERATURE, MAX_TEMPERATURE
            ).all(),
            "Sensor temperatures are within the validated material range",
            "Sensor temperatures are outside the validated material range"
        )


print("========== AEROTWIN DATA VALIDATION ==========")

# Load material information
try:
    with open(MATERIAL_FILE, "r") as file:
        material = json.load(file)

    temperature_range = material["thermal_properties"][
        "thermal_conductivity"
    ]["validated_interpolation_range"]

    MIN_TEMPERATURE, MAX_TEMPERATURE = temperature_range

    print("\nMaterial:", material["material_name"])
    print("Validated temperature range:",
          MIN_TEMPERATURE, "to", MAX_TEMPERATURE, "C")

except (OSError, json.JSONDecodeError, KeyError) as error:
    print("[FAIL] Could not load material properties:", error)
    sys.exit(1)

# Load datasets
try:
    collocation = pd.read_csv(COLLOCATION_FILE)
    sensor = pd.read_csv(SENSOR_FILE)

except (OSError, pd.errors.ParserError) as error:
    print("[FAIL] Could not load datasets:", error)
    sys.exit(1)

print("\n--- DATASET SHAPES ---")
print("Collocation:", collocation.shape)
print("Sensor:", sensor.shape)

# Validate both datasets
validate_dataset(
    collocation,
    COLLOCATION_COLUMNS,
    "COLLOCATION"
)

validate_dataset(
    sensor,
    SENSOR_COLUMNS,
    "SENSOR"
)

# Final summary
print("\n========== VALIDATION SUMMARY ==========")

if errors:
    print("Validation failed!")
    print("Total errors:", len(errors))

    for error in errors:
        print("-", error)

    sys.exit(1)

print("All dataset validation checks passed!")
print("Total collocation points:", len(collocation))
print("Total sensor readings:", len(sensor))
print("========== VALIDATION COMPLETED ==========")
