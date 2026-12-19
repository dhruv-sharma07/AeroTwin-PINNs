
import sys
from pathlib import Path

# Add the main project folder to Python's import path
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))


from Mathematics.physics import (
    load_material_properties,
    calculate_thermal_conductivity,
    calculate_conductivity_slope,
    calculate_thermal_diffusivity,
    calculate_variable_heat_residual
)

from Mathematics.boundary_conditions import (
    calculate_convection_residual,
    calculate_root_residual,
    calculate_boundary_loss
)

print("========== AEROTWIN PHYSICS VALIDATION ==========")

# Load material properties
density, specific_heat, table, valid_range, Q = (
    load_material_properties()
)

# 1. Thermal conductivity interpolation
k = calculate_thermal_conductivity(333, table, valid_range)

assert abs(k - 16.161) < 1e-9
print("[PASS] Thermal conductivity interpolation")

# 2. Conductivity slope
slope = calculate_conductivity_slope(333, table, valid_range)

assert abs(slope - 0.017) < 1e-9
print("[PASS] Conductivity slope")

# 3. Thermal diffusivity
alpha = calculate_thermal_diffusivity(
    density, specific_heat, k
)
assert alpha > 0
print("[PASS] Thermal diffusivity")

# 4. Temperature range protection
try:
    calculate_thermal_conductivity(700, table, valid_range)
    raise AssertionError("Out-of-range temperature was accepted")
except ValueError:
    print("[PASS] Temperature range protection")

# 5. Heat equation zero-residual test
residual = calculate_variable_heat_residual(
    dT_dt=0,
    dT_dx=0,
    dT_dy=0,
    dT_dz=0,
    d2T_dx2=0,
    d2T_dy2=0,
    d2T_dz2=0,
    density=density,
    specific_heat=specific_heat,
    conductivity=k,
    conductivity_slope=slope,
    heat_generation=0
)

assert abs(residual) < 1e-9
print("[PASS] Heat equation zero-residual test")

# 6. Convection boundary test
convection = calculate_convection_residual(
    thermal_conductivity=10,
    temperature_gradient_normal=-2,
    heat_transfer_coefficient=2,
    surface_temperature=310,
    gas_temperature=300
)

assert abs(convection) < 1e-9
print("[PASS] Convection boundary test")

# 7. Fixed-temperature boundary test
root = calculate_root_residual(
    predicted_temperature=450,
    root_temperature=450
)

assert abs(root) < 1e-9
print("[PASS] Fixed-temperature boundary test")

# 8. Combined boundary loss
loss = calculate_boundary_loss(convection, root)

assert abs(loss) < 1e-9
print("[PASS] Combined boundary loss test")

print("\n========== ALL PHYSICS TESTS PASSED ==========")
