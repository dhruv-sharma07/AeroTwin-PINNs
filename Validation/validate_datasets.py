import pandas as pd
import numpy as np
from pathlib import Path

# Locate the Data folder
data_folder = Path(__file__).parent.parent / "Data"

# Load datasets
collocation = pd.read_csv(data_folder / "collocation_points.csv")
sensor = pd.read_csv(data_folder / "sensor_data.csv")

# Expected columns
collocation_columns = ["x", "y", "z", "t"]
sensor_columns = ["x", "y", "z", "t", "temperature"]

print("========== AEROTWIN DATA VALIDATION ==========")

# 1. Check dataset shapes
print("\n--- DATASET SHAPES ---")
print("Collocation:", collocation.shape)
print("Sensor:", sensor.shape)

# 2. Check columns
print("\n--- COLUMN VALIDATION ---")
print("Collocation columns correct:",
      list(collocation.columns) == collocation_columns)

print("Sensor columns correct:",
      list(sensor.columns) == sensor_columns)

# 3. Check missing values
print("\n--- MISSING VALUES ---")
print("Collocation missing values:", collocation.isnull().sum().sum())
print("Sensor missing values:", sensor.isnull().sum().sum())

# 4. Check infinite values
print("\n--- INFINITE VALUES ---")
print("Collocation infinite values:",
      np.isinf(collocation.select_dtypes(include=np.number)).sum().sum())

print("Sensor infinite values:",
      np.isinf(sensor.select_dtypes(include=np.number)).sum().sum())

# 5. Check coordinate and time ranges
print("\n--- RANGE VALIDATION ---")

for column in ["x", "y", "z"]:
    print(f"{column} within [0, 1]:",
          collocation[column].between(0, 1).all())

print("Collocation time within [0, 10]:",
      collocation["t"].between(0, 10).all())

# 6. Sensor temperature summary
print("\n--- SENSOR TEMPERATURE SUMMARY ---")
print(sensor["temperature"].describe())

print("\n========== VALIDATION COMPLETED ==========")
