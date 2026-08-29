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
