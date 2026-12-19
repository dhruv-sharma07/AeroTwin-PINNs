
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "Data" / "sensor_data.csv"
MODEL_FILE = PROJECT_DIR / "Model" / "aerotwin_trained.pth"
SCALER_FILE = PROJECT_DIR / "Model" / "normalization.json"

torch.manual_seed(42)
np.random.seed(42)


class AeroTwinModel(nn.Module):
    def __init__(self):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(4, 64),
            nn.Tanh(),
            nn.Linear(64, 64),
            nn.Tanh(),
            nn.Linear(64, 64),
            nn.Tanh(),
            nn.Linear(64, 64),
            nn.Tanh(),
            nn.Linear(64, 1)
        )

    def forward(self, x):
        return self.network(x)


def main():
    print("========== AEROTWIN MODEL TRAINING ==========")

    data = pd.read_csv(DATA_FILE)

    X = data[["x", "y", "z", "t"]].to_numpy(dtype=np.float32)
    y = data[["temperature"]].to_numpy(dtype=np.float32)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Calculate normalization values using training data only.
    x_mean = X_train.mean(axis=0)
    x_std = X_train.std(axis=0)
    y_mean = float(y_train.mean())
    y_std = float(y_train.std())

    x_std[x_std == 0] = 1.0
    if y_std == 0:
        y_std = 1.0

    X_train_scaled = (X_train - x_mean) / x_std
    X_test_scaled = (X_test - x_mean) / x_std

    y_train_scaled = (y_train - y_mean) / y_std

    X_train_tensor = torch.tensor(X_train_scaled)
    y_train_tensor = torch.tensor(y_train_scaled)

    X_test_tensor = torch.tensor(X_test_scaled)

    model = AeroTwinModel()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    loss_function = nn.MSELoss()

    epochs = 500

    for epoch in range(epochs):
        model.train()

        predictions = model(X_train_tensor)
        loss = loss_function(predictions, y_train_tensor)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if (epoch + 1) % 100 == 0:
            print(
                f"Epoch [{epoch + 1}/{epochs}], "
                f"Training Loss: {loss.item():.6f}"
            )

    # Evaluate on unseen test readings.
    model.eval()

    with torch.no_grad():
        test_predictions_scaled = model(X_test_tensor).numpy()

    test_predictions = test_predictions_scaled * y_std + y_mean

    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)

    torch.save(model.state_dict(), MODEL_FILE)

    normalization = {
        "input_mean": x_mean.tolist(),
        "input_std": x_std.tolist(),
        "temperature_mean": y_mean,
        "temperature_std": y_std
    }

    with open(SCALER_FILE, "w") as file:
        json.dump(normalization, file, indent=4)



    mae = mean_absolute_error(y_test, test_predictions)
    rmse = np.sqrt(mean_squared_error(y_test, test_predictions))
    r2 = r2_score(y_test, test_predictions)

    print("\n========== MODEL EVALUATION ==========")
    print(f"MAE:  {mae:.4f} C")
    print(f"RMSE: {rmse:.4f} C")
    print(f"R2 Score: {r2:.4f}")

    print("\n========== TRAINING COMPLETED ==========")
    print("Training samples:", len(X_train))
    print("Testing samples:", len(X_test))
    print("Model saved:", MODEL_FILE)
    print("Normalization saved:", SCALER_FILE)


if __name__ == "__main__":
    main()
