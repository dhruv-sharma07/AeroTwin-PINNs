
import numpy as np
import pandas as pd

# Number of collocation points
N = 10000

# Generate random coordinates
x = np.random.uniform(0, 1, N)
y = np.random.uniform(0, 1, N)
z = np.random.uniform(0, 1, N)
t = np.random.uniform(0, 10, N)

# Create dataset
collocation_points = pd.DataFrame({
    "x": x,
    "y": y,
    "z": z,
    "t": t
})

# Save as CSV
from pathlib import Path

output_path = Path(__file__).parent / "collocation_points.csv"

collocation_points.to_csv(output_path, index=False)

print("Saved to:", output_path)
print("Total rows:", len(collocation_points))
print("Dataset shape:", collocation_points.shape)

print("Collocation points generated!")
print("Dataset shape:", collocation_points.shape)
print(collocation_points.head())
print("Total rows:", len(collocation_points))
print("Total columns:", len(collocation_points.columns))
print("Dataset shape:", collocation_points.shape)