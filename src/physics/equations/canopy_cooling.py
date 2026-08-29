import math
import numpy as np
from src.physics.state import CityState


def _to_scalar(val):
    """Extract a Python scalar from a numpy array or return as-is.
    For multi-element arrays, returns the first element."""
    if hasattr(val, 'item'):
        try:
            return val.item()
        except ValueError:
            # Multi-element array — take first element
            return val.flat[0]
    return float(val)


def calculate_canopy_cooling(state: CityState) -> CityState:
    """
    Determines the target canopy coverage area and required tree quantity
    to achieve a desired temperature reduction through green space.

    Formulas:
        A_canopy = A_total * (ΔT_target / β_green)
        N_trees  = ceil(A_canopy / (π * r_crown²))

    Parameters (from CityState):
        area_m2:               A_total — target urban land area (m²)
        target_temp_reduction: ΔT_target — desired temperature reduction (°C)
        cooling_coefficient:   β_green — empirical cooling coefficient
                               (~0.15–0.25 °C per 1% increase in canopy)
        crown_radius:          r_crown — average mature canopy radius (m)

    Returns:
        CityState with canopy_area and tree_count updated.
    """
    a_total = _to_scalar(np.maximum(state.area_m2, 0.0))
    dt_target = _to_scalar(np.maximum(state.target_temp_reduction, 0.0))
    beta = _to_scalar(np.clip(state.cooling_coefficient, 0.05, 0.50))
    r_crown = _to_scalar(np.maximum(state.crown_radius, 0.5))  # min 0.5m

    # A_canopy = A_total * (ΔT_target / β_green)
    canopy_fraction = dt_target / beta if beta > 0 else 0.0
    canopy_fraction = min(max(canopy_fraction, 0.0), 1.0)  # 0–100%
    a_canopy = a_total * canopy_fraction

    # N_trees = ceil(A_canopy / (π * r_crown²))
    single_tree_area = math.pi * r_crown ** 2
    n_trees = math.ceil(a_canopy / single_tree_area) if single_tree_area > 0 else 0

    state.canopy_area = a_canopy
    state.tree_count = n_trees

    return state
