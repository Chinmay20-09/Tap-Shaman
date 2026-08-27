import numpy as np
from dataclasses import dataclass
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

    # Outputs (Computed by the physics engine)
    effective_albedo: Union[float, np.ndarray] = 0.0
    absorbed_shortwave: Union[float, np.ndarray] = 0.0
    surface_resistance: Union[float, np.ndarray] = 0.0 # Surface resistance (s/m)
    latent_heat_flux: Union[float, np.ndarray] = 0.0   # Latent heat flux (W/m²)


# ==========================================
# REALISTIC TEST NUMBERS FOR THANE (MAY 2PM)
# ==========================================
# We define a 4-pixel array representing 4 distinct urban zones:
# Pixel 0: Dense Concrete (Wagle Estate)
# Pixel 1: Urban Park (Upvan Lake periphery trees)
# Pixel 2: Fresh Concrete Roof (New high-rise)
# Pixel 3: Deep Urban Canyon (Narrow streets, high density)

def create_thane_test_state() -> CityState:
    return CityState(
        # Solar radiation is uniform across the small grid on a clear day
        solar_radiation = np.array([950.0, 950.0, 950.0, 950.0]),
        
        # Heavy pollution on old roads vs fresh concrete
        degradation_factor = np.array([0.9, 0.1, 0.05, 0.8]),
        
        # LST ranges from 45C (318K) on asphalt to 31C (304K) under trees
        lst_k = np.array([318.15, 304.15, 312.15, 315.15]),
        
        # Leaf Area Index: Zero for roads, high for park
        lai = np.array([0.05, 3.5, 0.0, 0.1]),
        
        # Thermodynamic constants for hot air (approx 35C ambient)
        delta = np.array([0.25, 0.25, 0.25, 0.25]),
        net_radiation = np.array([650.0, 500.0, 600.0, 620.0]),
        
        # Concrete stores massive heat (G), trees store very little
        ground_heat_flux = np.array([250.0, 50.0, 200.0, 220.0]),
        
        # High vapor pressure deficit on a dry summer day
        vpd = np.array([3.5, 2.8, 3.5, 3.2]),
        
        # Wind resistance (lower for open park, higher for dense buildings)
        aerodynamic_resistance = np.array([50.0, 30.0, 45.0, 80.0]),
        
        # Sky View Factor: 1.0 is open sky, 0.2 is a trapped street canyon
        svf = np.array([0.8, 0.9, 1.0, 0.2])
    )

# You can now instantiate this and pass it directly into the physics functions
# state = create_thane_test_state()
# state = calculate_surface_albedo(state)
# state = calculate_latent_heat(state)