import numpy as np
from src.physics.state import CityState
from src.physics.constants import (
    RHO_A,
    CP,
    LAMBDA_VAPORIZATION,
)


def calculate_evapotranspiration_cooling(state: CityState) -> CityState:
    """
    Calculates the cooling provided by latent heat flux (LE) from vegetation
    compared to sensible heat flux.

    Formula:
        LE = ET * λ  →  ET = LE / λ
        ΔT_air = (LE / (ρ * Cp * za)) * Δt

    Where:
        LE:  Latent heat flux (W/m²) — from evapotranspiration equation
        λ:   Latent heat of vaporization (~2.45×10⁶ J/kg)
        ρ:   Density of air (~1.2 kg/m³)
        Cp:  Specific heat capacity of air (~1005 J/kg·K)
        za:  Mixing layer height (m)
        Δt:  Exposure timeframe (seconds)

    Parameters (from CityState):
        latent_heat_flux:  LE from Penman-Monteith (W/m²)
        mixing_layer_height: za (m)
        exposure_timeframe: Δt (seconds)

    Returns:
        CityState with delta_t_et updated.
    """
    le = state.latent_heat_flux  # W/m²
    za = np.maximum(state.mixing_layer_height, 100.0)  # minimum 100m to avoid division issues
    dt = np.maximum(state.exposure_timeframe, 1.0)      # minimum 1 second

    # ΔT_air = LE / (ρ * Cp * za) * Δt
    # Units: (W/m²) / (kg/m³ * J/kg·K * m) * s = (J/s·m²) / (J/K·m²) * s = K * s / s = K
    denominator = RHO_A * CP * za
    delta_t = (le / denominator) * dt

    # Clamp to physically plausible range (0 to 5°C cooling)
    state.delta_t_et = np.clip(delta_t, 0.0, 5.0)

    return state
