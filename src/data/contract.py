"""Data contracts for the Tap-Shaman physics pipeline.

These are pure data structures — no physics, no API calls, no UI logic.
They define what the DataProvider must supply and what PhysicsEngine returns.
"""

from dataclasses import dataclass, field


# ============================================================
# INPUT CONTRACT
# ============================================================

@dataclass
class GridData:
    """Input data for a single urban grid cell.

    This is what the DataProvider must supply for each grid.
    The PhysicsEngine converts this into a CityState for computation.
    """

    # Identity
    grid_id: str
    latitude: float
    longitude: float
    area_m2: float

    # Land Surface Temperature
    lst_k: float                        # Land Surface Temperature (K)

    # Radiation
    solar_radiation: float              # Incoming solar radiation (W/m²)
    net_radiation: float                # Net radiation (W/m²)
    ground_heat_flux: float             # Ground heat flux (W/m²)

    # Atmospheric
    humidity: float                     # Relative humidity (0.0–1.0)
    air_temperature_k: float            # Air temperature (K)
    wind_speed: float                   # Wind speed (m/s)
    wind_direction: float               # Wind direction (degrees, 0–360)
    vpd: float                          # Vapor pressure deficit (kPa)
    delta: float                        # Slope of saturation vapor pressure curve (kPa/K)
    aerodynamic_resistance: float       # Aerodynamic resistance (s/m)

    # Vegetation
    ndvi: float                         # Normalized Difference Vegetation Index (-1.0–1.0)
    lai: float                          # Leaf Area Index
    tree_cover: float                   # Tree cover fraction (0.0–1.0)

    # Urban morphology
    building_density: float             # Building density (0.0–1.0)
    road_density: float                 # Road density (0.0–1.0)
    population_density: float           # People per km²
    elevation: float                    # Elevation (m)
    slope: float                        # Slope (degrees)
    sky_view_factor: float              # Sky View Factor (0.0–1.0)

    # Surface
    albedo: float                       # Measured surface albedo (0.0–1.0)
    distance_to_water: float            # Distance to nearest water body (m)

    # --- Formula 1: Temperature Reduction from Albedo ---
    target_albedo: float = 0.7          # Target high-albedo surface (0.0–1.0)
    cloud_fraction: float = 0.0         # Fractional cloud cover (0.0–1.0)

    # --- Formula 2: Evapotranspiration Cooling Effect ---
    mixing_layer_height: float = 1000.0 # Mixing layer height za (m)
    exposure_timeframe: float = 3600.0  # Exposure time Δt (seconds)

    # --- Formula 3: Canopy Cooling & Tree Count ---
    target_temp_reduction: float = 2.0  # Desired ΔT_target (°C)
    cooling_coefficient: float = 0.20   # β_green (°C per 1% canopy increase)
    crown_radius: float = 5.0           # Average mature canopy radius (m)

    # --- Formula 5: NDVI to Fractional Vegetation ---
    nir_band: float = 0.5              # Near-infrared reflectance (0.0–1.0)
    red_band: float = 0.1              # Red band reflectance (0.0–1.0)
    ndvi_min: float = -0.2             # NDVI minimum for study area
    ndvi_max: float = 0.8              # NDVI maximum for study area

    # Derived / optional
    degradation_factor: float = 0.5     # Material degradation (0.0=new, 1.0=old)


@dataclass
class CityData:
    """Complete input dataset for a city."""
    city: str
    grids: list[GridData] = field(default_factory=list)


# ============================================================
# OUTPUT CONTRACT
# ============================================================

@dataclass
class GridResult:
    """Physics computation result for a single grid cell."""
    grid_id: str
    latitude: float
    longitude: float

    # Core outputs
    heat_score: float                   # Normalized heat risk score
    surface_temperature_k: float        # Predicted surface temperature (K)
    albedo: float                       # Effective albedo
    absorbed_radiation: float           # Absorbed shortwave radiation (W/m²)
    latent_heat_flux: float             # Latent heat flux / evapotranspiration (W/m²)
    hotspot: bool                       # Whether this grid is a heat hotspot

    # Formula 1: Temperature Reduction from Albedo
    delta_t_albedo: float = 0.0         # Surface temp reduction from albedo change (°C)

    # Formula 2: Evapotranspiration Cooling Effect
    delta_t_et: float = 0.0             # Air temp reduction from evapotranspiration (°C)

    # Formula 3: Canopy Cooling & Tree Count
    canopy_area: float = 0.0            # Required canopy area (m²)
    tree_count: int = 0                 # Required number of trees

    # Formula 4: Sky View Factor
    svf_computed: float = 0.0           # SVF computed from building geometry

    # Formula 5: NDVI to Fractional Vegetation
    fractional_vegetation: float = 0.0  # P_v from NDVI


@dataclass
class CityResult:
    """Aggregated physics results for a city."""
    city: str
    grids: list[GridResult] = field(default_factory=list)
    average_heat_score: float = 0.0
    average_surface_temperature_k: float = 0.0
    hotspot_count: int = 0
