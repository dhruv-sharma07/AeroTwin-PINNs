
"""
AeroTwin: Boundary Conditions
Model: Solid turbine blade without internal cooling passages

Boundary conditions:
1. Outer surface: Convective heat transfer
2. Blade root: Fixed temperature
"""


def calculate_convection_residual(
    thermal_conductivity,
    temperature_gradient_normal,
    heat_transfer_coefficient,
    surface_temperature,
    gas_temperature
):
    """
    Calculate the convection boundary residual.

    Equation:
    -k * (dT/dn) = h * (Ts - Tg)
    """

    heat_conduction = (
        -thermal_conductivity * temperature_gradient_normal
    )

    heat_convection = (
        heat_transfer_coefficient
        * (surface_temperature - gas_temperature)
    )

    residual = heat_conduction - heat_convection

    return residual


def calculate_root_residual(
    predicted_temperature,
    root_temperature
):
    """
    Calculate the fixed-temperature boundary residual.

    Equation:
    T = T_root
    """

    residual = predicted_temperature - root_temperature

    return residual


def calculate_boundary_loss(
    convection_residual,
    root_residual
):
    """
    Calculate the combined boundary-condition loss.
    """

    convection_loss = convection_residual ** 2
    root_loss = root_residual ** 2

    total_loss = convection_loss + root_loss

    return total_loss


if __name__ == "__main__":

    # Illustrative test values only.
    # These are NOT confirmed turbine operating conditions.

    k = 16.161
    temperature_gradient = 2.0
    h_gas = 1000.0

    surface_temperature = 500.0
    gas_temperature = 600.0
    root_temperature = 450.0

    predicted_root_temperature = 455.0

    convection_residual = calculate_convection_residual(
        k,
        temperature_gradient,
        h_gas,
        surface_temperature,
        gas_temperature
    )

    root_residual = calculate_root_residual(
        predicted_root_temperature,
        root_temperature
    )

    boundary_loss = calculate_boundary_loss(
        convection_residual,
        root_residual
    )

    print("Convection Boundary Residual:", convection_residual)
    print("Root Boundary Residual:", root_residual)
    print("Total Boundary Loss:", boundary_loss)
