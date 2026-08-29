import numpy as np
from src.physics.state import CityState


def calculate_sky_view_factor(state: CityState) -> CityState:
    """
    Measures the open sky visibility from a ground point to evaluate
    urban canyon heat retention.

    Formula:
        SVF = 1 - Σᵢ sin²(θᵢ) · (Δφᵢ / 2π)

    Parameters (from CityState):
        building_elevation_angles: θᵢ — elevation angles of surrounding
                                   buildings/obstacles (radians)
        azimuthal_segments:        Δφᵢ — azimuthal segment angles (radians)
        svf:                       Fallback SVF if no geometry data provided

    The equation computes the fraction of sky visible from a ground point.
    A value of 1.0 means fully open sky; 0.0 means completely enclosed.

    When building_elevation_angles and azimuthal_segments are empty
    (no geometry data), the existing svf input is used as-is.

    Returns:
        CityState with svf_computed updated.
    """
    theta = state.building_elevation_angles
    d_phi = state.azimuthal_segments

    # If we have building geometry data, compute SVF from it
    if isinstance(theta, (list, np.ndarray)) and len(theta) > 0:
        theta_arr = np.asarray(theta, dtype=float)
        d_phi_arr = np.asarray(d_phi, dtype=float)

        # Ensure arrays are the same length
        n = min(len(theta_arr), len(d_phi_arr))
        theta_arr = theta_arr[:n]
        d_phi_arr = d_phi_arr[:n]

        # SVF = 1 - Σ sin²(θᵢ) * Δφᵢ / (2π)
        obstruction = np.sum(np.sin(theta_arr) ** 2 * d_phi_arr) / (2.0 * np.pi)
        svf = 1.0 - obstruction
        state.svf_computed = float(np.clip(svf, 0.0, 1.0))
    else:
        # No geometry data — use the input svf directly
        clipped = np.clip(state.svf, 0.0, 1.0)
        state.svf_computed = clipped.item() if hasattr(clipped, 'item') else float(clipped)

    return state
