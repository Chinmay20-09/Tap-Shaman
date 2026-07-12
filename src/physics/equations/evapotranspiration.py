import numpy as np
from src.physics.state import CityState
from src.physics.constants import (
    RHO_A,          # Air density at 20C (~1.204 kg/m^3)
    CP,             # Specific heat of air (~1005 J/kg/K)
    GAMMA_PSYCH,    # Psychrometric constant (~0.066 kPa/K)
    RS_MIN          # Minimum stomatal resistance for urban broadleaf (~100 s/m)
)

def calculate_latent_heat(state: CityState) -> CityState:
    """
    Calculates Evapotranspiration (Latent Heat Flux) using the Penman-Monteith 
    equation, bounded by vegetation density and biological thermal stress.
    """
    # 1. Thermal Stress Function (Biological Limit)
    # Stomata begin to close drastically when LST exceeds 35 C (308.15 K)
    # 1.0 = fully open, 0.1 = heavily restricted
    thermal_stress = np.where(state.lst_k > 308.15, 0.1, 1.0)
    
    # 2. Dynamic Surface Resistance (r_s)
    # To prevent division by zero over pure concrete, we enforce a minimum LAI of 0.01
    safe_lai = np.clip(state.lai, 0.01, None)
    
    # Calculate resistance (s/m)
    r_s = RS_MIN / (safe_lai * thermal_stress)
    
    # 3. Penman-Monteith Core Numerator and Denominator
    # state.delta is the slope of the saturation vapor pressure curve
    numerator = (
        state.delta * (state.net_radiation - state.ground_heat_flux) 
        + 
        (RHO_A * CP * state.vpd) / state.aerodynamic_resistance
    )
    
    denominator = state.delta + GAMMA_PSYCH * (1.0 + (r_s / state.aerodynamic_resistance))
    
    # 4. Calculate Raw Latent Heat Flux (W/m^2)
    le_raw = numerator / denominator
    
    # 5. Apply Land Cover Mask
    # If the pixel has no meaningful vegetation (LAI < 0.1), force LE to 0.
    le_effective = np.where(state.lai >= 0.1, le_raw, 0.0)
    
    # Update State Vectors
    state.surface_resistance = r_s
    state.latent_heat_flux = float(np.mean(le_effective))
    
    return state