
import torch
import torch.nn as nn


class AeroTwinPINN(nn.Module):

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

    def forward(self, inputs):
        return self.network(inputs)


if __name__ == "__main__":

    # Create model and optimizer
    model = AeroTwinPINN()
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.001
    )

    # Temporary training data
    sample_inputs = torch.rand(5, 4)

    target_temperatures = torch.tensor([
        [500.0],
        [520.0],
        [530.0],
        [510.0],
        [540.0]
    ])

    # Normalize target temperatures
    target_temperatures = (target_temperatures - 500.0) / 50.0

    # Provisional material properties
    density = 8220.0
    specific_heat = 420.0
    conductivity = 16.161
    conductivity_slope = 0.017
    heat_generation = 0.0

    physics_weight = 0.0001
    data_weight = 1.0

    # Training loop
    epochs = 100

    for epoch in range(epochs):

        optimizer.zero_grad()

        # Enable derivatives for PINN
        inputs = sample_inputs.clone().detach().requires_grad_(True)

        # Predict normalized temperature
        predictions = model(inputs)

        # First derivatives
        gradients = torch.autograd.grad(
            outputs=predictions,
            inputs=inputs,
            grad_outputs=torch.ones_like(predictions),
            create_graph=True
        )[0]

        dT_dx = gradients[:, 0]
        dT_dy = gradients[:, 1]
        dT_dz = gradients[:, 2]
        dT_dt = gradients[:, 3]

        # Second derivatives
        d2T_dx2 = torch.autograd.grad(
            dT_dx.sum(), inputs, create_graph=True
        )[0][:, 0]

        d2T_dy2 = torch.autograd.grad(
            dT_dy.sum(), inputs, create_graph=True
        )[0][:, 1]

        d2T_dz2 = torch.autograd.grad(
            dT_dz.sum(), inputs, create_graph=True
        )[0][:, 2]

        # Laplacian
        laplacian = d2T_dx2 + d2T_dy2 + d2T_dz2

        # Gradient squared
        gradient_squared = (
            dT_dx**2 + dT_dy**2 + dT_dz**2
        )

        # Physics residual
        physics_residual = (
            density * specific_heat * dT_dt
            - conductivity * laplacian
            - conductivity_slope * gradient_squared
            - heat_generation
        )

        # Physics loss
        physics_loss = torch.mean(physics_residual ** 2)

        # Data loss
        data_loss = torch.mean(
            (predictions - target_temperatures) ** 2
        )

        # Total loss
        total_loss = (
            physics_weight * physics_loss
            + data_weight * data_loss
        )

        # Backpropagation and weight update
        total_loss.backward()
        optimizer.step()

        # Print progress
        if (epoch + 1) % 10 == 0:
            print(
                f"Epoch [{epoch + 1}/{epochs}] "
                f"Total Loss: {total_loss.item():.6f} "
                f"Physics Loss: {physics_loss.item():.6f} "
                f"Data Loss: {data_loss.item():.6f}"
            )

    print("\n========== TRAINING COMPLETED ==========")

    # Final predictions
    with torch.no_grad():
        final_predictions = model(sample_inputs)

    final_temperatures = final_predictions * 50.0 + 500.0

    print("Final predicted temperatures:")
    print(final_temperatures)

    total_parameters = sum(
        p.numel() for p in model.parameters()
        if p.requires_grad
    )

    print("Trainable parameters:", total_parameters)
    # Save trained model
    torch.save(
        model.state_dict(),
        "Model/aerotwin_trained.pth"
    )

    print("Trained model saved successfully!")


    # Test loading the saved model

    loaded_model = AeroTwinPINN()

    loaded_model.load_state_dict(
        torch.load(
            "Model/aerotwin_trained.pth",
             weights_only=True
        )
  ) 

    loaded_model.eval()

    print("\nSaved model loaded successfully!")
