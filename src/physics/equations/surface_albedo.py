import numpy as np
from src.physics.state import CityState
from src.physics.constants import (
    FRESH_CONCRETE_ALBEDO,
    AGED_CONCRETE_ALBEDO
)

def calculate_surface_albedo(state: CityState) -> CityState:
    """
    Calculates effective surface albedo accounting for material degradation,
    urban canyon radiation trapping, and physical boundary constraints.
    """
    # 1. Vectorized Boundary Enforcement
    # np.clip handles large 2D grid arrays smoothly without failing
    df = np.clip(state.degradation_factor, 0.0, 1.0)

    # 2. Base Material Albedo (Age & Pollution constraint)
    alpha_material = (
        FRESH_CONCRETE_ALBEDO * (1.0 - df) 
        + 
        AGED_CONCRETE_ALBEDO * df
    )

    # 3. Urban Canyon Effect (Radiation Trapping)
    # state.svf should be an array between 0.0 (fully covered) and 1.0 (open sky)
    alpha_canyon = alpha_material * np.exp(-0.8 * (1.0 - state.svf))

    # 4. PINN Boundary Constraint
    # Neural network outputs can't break thermodynamic reality
    alpha_effective = np.clip(alpha_canyon, 0.05, 0.85)

    # 5. Calculate Absorbed Net Shortwave
    absorbed = (1.0 - alpha_effective) * state.solar_radiation

    # Update State Vectors
    state.effective_albedo = alpha_effective
    state.absorbed_shortwave = absorbed

    return state