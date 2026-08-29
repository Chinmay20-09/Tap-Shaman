import numpy as np
from dataclasses import dataclass, field
from typing import Union

@dataclass
class CityState:
    # Inputs (Type-hinted to accept scalar floats or NumPy arrays for grid math)
    solar_radiation: Union[float, np.ndarray]          # W/m²
    degradation_factor: Union[float, np.ndarray]       # 0 -> new concrete, 1 -> old concrete
    lst_k: Union[float, np.ndarray]                    # Land Surface Temperature (K)
    lai: Union[float, np.ndarray]                      # Leaf Area Index
    delta: Union[float, np.ndarray]                    # Slope of saturation vapor pressure curve (kPa/K)
    net_radiation: Union[float, np.ndarray]            # Net radiation (W/m²)
    ground_heat_flux: Union[float, np.ndarray]         # Ground heat flux (W/m²)
    vpd: Union[float, np.ndarray]                      # Vapor pressure deficit (kPa)
    aerodynamic_resistance: Union[float, np.ndarray]   # Aerodynamic resistance (s/m)
    svf: Union[float, np.ndarray] = 1.0                # Sky View Factor (0.0 to 1.0)
    albedo: Union[float, np.ndarray] = 0.2              # Measured surface albedo α1 (0.0–1.0)

    # --- Formula 1: Temperature Reduction from Albedo ---
    target_albedo: Union[float, np.ndarray] = 0.7      # Target high-albedo surface (0.0–1.0)
    cloud_fraction: Union[float, np.ndarray] = 0.0     # Fractional cloud cover (0.0–1.0)

    # --- Formula 2: Evapotranspiration Cooling Effect ---
    mixing_layer_height: Union[float, np.ndarray] = 1000.0  # Mixing layer height za (m)
    exposure_timeframe: Union[float, np.ndarray] = 3600.0   # Exposure time Δt (seconds)

    # --- Formula 3: Canopy Cooling & Tree Count ---
    target_temp_reduction: Union[float, np.ndarray] = 2.0   # Desired ΔT_target (°C)
    cooling_coefficient: Union[float, np.ndarray] = 0.20    # β_green (°C per 1% canopy increase)
    crown_radius: Union[float, np.ndarray] = 5.0            # Average mature canopy radius (m)

    # --- Formula 4: Sky View Factor from Building Geometry ---
    building_elevation_angles: Union[list, np.ndarray] = field(default_factory=list)   # θ_i (radians)
    azimuthal_segments: Union[list, np.ndarray] = field(default_factory=list)          # Δφ_i (radians)

    # --- Formula 5: NDVI to Fractional Vegetation ---
    nir_band: Union[float, np.ndarray] = 0.5        # Near-infrared reflectance (0.0–1.0)
    red_band: Union[float, np.ndarray] = 0.1        # Red band reflectance (0.0–1.0)
    ndvi_min: Union[float, np.ndarray] = -0.2       # NDVI minimum for study area
    ndvi_max: Union[float, np.ndarray] = 0.8         # NDVI maximum for study area
    area_m2: Union[float, np.ndarray] = 10000.0     # Target urban land area (m²)

    # Outputs (Computed by the physics engine)
    effective_albedo: Union[float, np.ndarray] = 0.0
    absorbed_shortwave: Union[float, np.ndarray] = 0.0
    surface_resistance: Union[float, np.ndarray] = 0.0 # Surface resistance (s/m)
    latent_heat_flux: Union[float, np.ndarray] = 0.0   # Latent heat flux (W/m²)
    delta_t_albedo: Union[float, np.ndarray] = 0.0     # Temperature reduction from albedo (°C)
    delta_t_et: Union[float, np.ndarray] = 0.0         # Cooling from evapotranspiration (°C)
    canopy_area: Union[float, np.ndarray] = 0.0        # Required canopy area (m²)
    tree_count: Union[float, np.ndarray] = 0.0         # Required number of trees
    svf_computed: Union[float, np.ndarray] = 0.0       # SVF computed from building geometry
    fractional_vegetation: Union[float, np.ndarray] = 0.0  # P_v from NDVI
