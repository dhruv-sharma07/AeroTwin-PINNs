
import json
from pathlib import Path


# 1. LOAD MATERIAL PROPERTIES
def load_material_properties():

    file_path = (
        Path(__file__).parent.parent
        / "Data"
        / "material.json"
    )

    with open(file_path, "r") as file:
        material = json.load(file)

    density = material["thermal_properties"]["density"]["value"]

    specific_heat = material["thermal_properties"]["specific_heat"]["value"]

    conductivity_data = material["thermal_properties"]["thermal_conductivity"]

    conductivity_table = conductivity_data["table"]

    valid_range = conductivity_data["validated_interpolation_range"]

    heat_generation = material["model_assumptions"]["heat_generation"]

    return density, specific_heat, conductivity_table, valid_range, heat_generation


# 2. CALCULATE THERMAL CONDUCTIVITY USING INTERPOLATION
def calculate_thermal_conductivity(temperature, table, valid_range):

    min_temp, max_temp = valid_range

    if temperature < min_temp or temperature > max_temp:
        raise ValueError(
            f"Temperature must be between {min_temp} and {max_temp} C"
        )

    for i in range(len(table) - 1):

        T1, k1 = table[i]
        T2, k2 = table[i + 1]

        if T1 <= temperature <= T2:

            conductivity = k1 + (
                (temperature - T1) / (T2 - T1)
            ) * (k2 - k1)

            return conductivity

    raise ValueError("Temperature does not match any conductivity interval")


# 3. CALCULATE CONDUCTIVITY SLOPE
def calculate_conductivity_slope(temperature, table, valid_range):

    min_temp, max_temp = valid_range

    if temperature < min_temp or temperature > max_temp:
        raise ValueError("Temperature outside validated range")

    for i in range(len(table) - 1):

        T1, k1 = table[i]
        T2, k2 = table[i + 1]

        if T1 <= temperature <= T2:

            slope = (k2 - k1) / (T2 - T1)

            return slope

    raise ValueError("Temperature does not match any conductivity interval")
# 4. CALCULATE THERMAL DIFFUSIVITY
def calculate_thermal_diffusivity(density, specific_heat, conductivity):

    alpha = conductivity / (density * specific_heat)

    return alpha


# 5. CALCULATE VARIABLE-CONDUCTIVITY HEAT EQUATION RESIDUAL
def calculate_variable_heat_residual(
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

    laplacian = d2T_dx2 + d2T_dy2 + d2T_dz2

    gradient_squared = (
        dT_dx**2 + dT_dy**2 + dT_dz**2
    )

    conduction = (
        conductivity * laplacian
        + conductivity_slope * gradient_squared
    )

    residual = (
        density * specific_heat * dT_dt
        - conduction
        - heat_generation
    )

    return residual


# 6. INITIAL TEMPERATURE CONDITION
def initial_temperature(x, y, z):

    T0 = 650.0

    return T0


# 7. MAIN PROGRAM
if __name__ == "__main__":

    # Load material properties
    (
        density,
        specific_heat,
        conductivity_table,
        valid_range,
        Q
    ) = load_material_properties()

    print("========== AEROTWIN ==========")

    # Test conductivity
    temperature = 333

    conductivity = calculate_thermal_conductivity(
        temperature,
        conductivity_table,
        valid_range
    )

    slope = calculate_conductivity_slope(
        temperature,
        conductivity_table,
        valid_range
    )

    print("\n--- MATERIAL PROPERTIES ---")
    print("Density:", density, "kg/m3")
    print("Specific Heat:", specific_heat, "J/(kg-K)")
    print("Temperature:", temperature, "C")
    print("Thermal Conductivity:", conductivity, "W/(m-K)")
    print("Conductivity Slope:", slope)

    # Calculate thermal diffusivity
    alpha = calculate_thermal_diffusivity(
        density,
        specific_heat,
        conductivity
    )

    print("\nThermal Diffusivity:", alpha, "m2/s")

    # Test initial temperature
    T_initial = initial_temperature(0.2, 0.3, 0.4)

    print("\n--- INITIAL CONDITION ---")
    print("Initial Temperature:", T_initial, "C")

    # Test heat equation residual
    residual = calculate_variable_heat_residual(
        dT_dt=0.000003,
        dT_dx=2.0,
        dT_dy=1.0,
        dT_dz=0.5,
        d2T_dx2=0.1,
        d2T_dy2=0.2,
        d2T_dz2=0.3,
        density=density,
        specific_heat=specific_heat,
        conductivity=conductivity,
        conductivity_slope=slope,
        heat_generation=Q
    )

    print("\n--- PHYSICS RESIDUAL ---")
    print("Heat Equation Residual:", residual)

    print("\n========== TEST COMPLETED ==========")
