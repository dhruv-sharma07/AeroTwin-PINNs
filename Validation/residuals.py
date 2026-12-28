
def calculate_heat_residual(
    dT_dt,
    dT_dx,
    dT_dy,
    dT_dz,
    d2T_dx2,
    d2T_dy2,
    d2T_dz2,
    density,
    specific_heat,
    conductivity,
    conductivity_slope,
    heat_generation
):
    # Sum of second spatial derivatives
    laplacian = (
        d2T_dx2
        + d2T_dy2
        + d2T_dz2
    )

    # Sum of squared first derivatives
    gradient_squared = (
        dT_dx**2
        + dT_dy**2
        + dT_dz**2
    )

    # Complete variable-conductivity heat equation
    residual = (
        density * specific_heat * dT_dt
        - conductivity * laplacian
        - conductivity_slope * gradient_squared
        - heat_generation
    )

    return residual


if __name__ == "__main__":

    residual = calculate_heat_residual(
        dT_dt=0.000003,
        dT_dx=2.0,
        dT_dy=1.0,
        dT_dz=0.5,
        d2T_dx2=0.1,
        d2T_dy2=0.2,
        d2T_dz2=0.3,
        density=8220,
        specific_heat=420,
        conductivity=16.161,
        conductivity_slope=0.017,
        heat_generation=0
    )

    print("========== RESIDUAL VALIDATION ==========")
    print("Heat Equation Residual:", residual)
    print("========== TEST COMPLETED ==========")
