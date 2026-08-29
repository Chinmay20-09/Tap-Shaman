import numpy as np
from src.physics.state import CityState


def _to_scalar(val):
    """Extract a Python scalar from a numpy array or return as-is."""
    if hasattr(val, 'item'):
        return val.item()
    return float(val)


def calculate_ndvi_fractional_vegetation(state: CityState) -> CityState:
    """
    Converts remote sensing NDVI to fractional vegetation cover (P_v),
    used to estimate vegetation density prior to recommending intervention.

    Formulas:
        NDVI = (NIR - Red) / (NIR + Red)
        P_v  = ((NDVI - NDVI_min) / (NDVI_max - NDVI_min))²

    Parameters (from CityState):
        nir_band:  Near-infrared reflectance (0.0–1.0)
        red_band:  Red band reflectance (0.0–1.0)
        ndvi_min:  NDVI minimum for the study area
        ndvi_max:  NDVI maximum for the study area

    Returns:
        CityState with fractional_vegetation (P_v) updated.
    """
    nir = np.clip(state.nir_band, 0.0, 1.0)
    red = np.clip(state.red_band, 0.0, 1.0)
    ndvi_min = _to_scalar(state.ndvi_min)
    ndvi_max = _to_scalar(state.ndvi_max)

    # NDVI = (NIR - Red) / (NIR + Red)
    denominator = nir + red
    # Avoid division by zero — if both bands are zero, NDVI is 0
    with np.errstate(divide='ignore', invalid='ignore'):
        ndvi_raw = np.where(denominator > 0, (nir - red) / denominator, 0.0)
    ndvi = np.nan_to_num(ndvi_raw, nan=0.0)
    ndvi = np.clip(ndvi, -1.0, 1.0)

    # P_v = ((NDVI - NDVI_min) / (NDVI_max - NDVI_min))²
    ndvi_range = ndvi_max - ndvi_min
    if ndvi_range > 0:
        pv = ((ndvi - ndvi_min) / ndvi_range) ** 2
    else:
        pv = np.zeros_like(ndvi)

    state.fractional_vegetation = np.clip(pv, 0.0, 1.0)

    return state
