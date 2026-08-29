FRESH_CONCRETE_ALBEDO = 0.38
AGED_CONCRETE_ALBEDO = 0.18

MIN_ALBEDO = 0.05
MAX_ALBEDO = 0.85
RHO_A = 1.204  # Air density at 20C (~1.204 kg/m^3)
CP = 1005      # Specific heat of air (~1005 J/kg/K)
GAMMA_PSYCH = 0.066  # Psychrometric constant (~0.066 kPa/K)
RS_MIN = 100     # Minimum stomatal resistance for urban broadleaf (~100 s/m)

# --- Formula 1: Temperature Reduction from Albedo ---
HC_MIN = 10.0   # Convective heat transfer coeff minimum (W/m²K)
HC_MAX = 25.0   # Convective heat transfer coeff maximum (W/m²K)

# --- Formula 2: Evapotranspiration Cooling Effect ---
LAMBDA_VAPORIZATION = 2.45e6  # Latent heat of vaporization (J/kg)
DEFAULT_MIXING_LAYER_HEIGHT = 1000.0  # Default mixing layer height za (m)
DEFAULT_EXPOSURE_TIMEFRAME = 3600.0   # Default exposure time Δt (seconds, 1 hour)

# --- Formula 3: Canopy Cooling & Tree Count ---
DEFAULT_COOLING_COEFFICIENT = 0.20    # β_green: °C per 1% canopy increase
DEFAULT_CROWN_RADIUS = 5.0            # Average mature canopy radius (m)

# --- Formula 5: NDVI to Fractional Vegetation ---
NDVI_MIN_GLOBAL = -0.2   # Global NDVI minimum
NDVI_MAX_GLOBAL = 0.8    # Global NDVI maximum