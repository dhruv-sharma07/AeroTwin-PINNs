
import numpy as np
import pandas as pd
from pathlib import Path

# Reproducible random values
np.random.seed(42)

# Number of mock sensor readings
N = 100

# Generate sensor coordinates and time
x = np.random.uniform(0, 1, N)
y = np.random.uniform(0, 1, N)
z = np.random.uniform(0, 1, N)
t = np.random.uniform(0, 10, N)

# Generate illustrative mock temperatures
noise = np.random.normal(0, 2, N)

temperature = (
    500
    + 60 * (1 - x)
    + 15 * y
    - 10 * z
    + 2 * t
    + noise
)

# Create dataset
sensor_data = pd.DataFrame({
    "x": x,
    "y": y,
    "z": z,
    "t": t,
    "temperature": temperature
})

# Save inside Data folder
output_path = Path(__file__).parent / "sensor_data.csv"
sensor_data.to_csv(output_path, index=False)

print("Sensor dataset generated!")
print("Saved to:", output_path)
print("Dataset shape:", sensor_data.shape)
print(sensor_data.head())
