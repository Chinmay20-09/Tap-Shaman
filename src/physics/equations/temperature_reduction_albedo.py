import numpy as np
from src.physics.state import CityState
from src.physics.constants import HC_MIN, HC_MAX


def calculate_temperature_reduction_albedo(state: CityState) -> CityState:
    """
    Estimates the reduction in surface temperature when replacing dark surfaces
    with high-albedo materials (cool roofs/pavements).

    Formula:
        ΔT_surface = (S * (1 - α1) - S * (1 - α2)) * (1 - fc) / hc
                   = S * (α2 - α1) * (1 - fc) / hc

    Parameters (from CityState):
        S:              Solar irradiance (W/m²)
        albedo:         Initial surface albedo α1 (0.0–1.0)
        target_albedo:  Target high-albedo surface α2 (0.0–1.0)
        cloud_fraction: Fractional cloud cover fc (0.0–1.0)

    Physical constants:
        hc: Convective heat transfer coefficient (10–25 W/m²K)
            We use a solar-radiation-dependent estimate: higher radiation
            implies stronger convection. Clamped to [HC_MIN, HC_MAX].

    Returns:
        CityState with delta_t_albedo updated.
    """
    S = state.solar_radiation
    alpha1 = state.albedo if hasattr(state, 'albedo') else np.clip(state.effective_albedo, 0.05, 0.85)
    alpha2 = state.target_albedo
    fc = np.clip(state.cloud_fraction, 0.0, 1.0)

    # Estimate convective heat transfer coefficient from solar radiation
    # Higher solar radiation → stronger convection (turbulent mixing)
    # Linear interpolation: 800 W/m² → HC_MIN, 1100 W/m² → HC_MAX
    hc = HC_MIN + (HC_MAX - HC_MIN) * np.clip((S - 800.0) / 300.0, 0.0, 1.0)
    hc = np.clip(hc, HC_MIN, HC_MAX)

    # Temperature reduction: positive means cooling
    # ΔT = S * (α2 - α1) * (1 - fc) / hc
    delta_t = S * (alpha2 - alpha1) * (1.0 - fc) / hc

    # Clamp to physically plausible range (-10 to +10 °C)
    # Negative would mean heating (if target albedo < current albedo)
    state.delta_t_albedo = np.clip(delta_t, -10.0, 10.0)

    return state
