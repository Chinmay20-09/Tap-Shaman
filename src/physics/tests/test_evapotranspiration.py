from src.physics.state import CityState
from src.physics.equations.evapotranspiration import calculate_latent_heat

state = CityState(
    solar_radiation=900,
    degradation_factor=0.5,
    lst_k=293.15,
    lai=2.0,
    delta=0.1,
    net_radiation=500,
    ground_heat_flux=100,
    vpd=1.0,
    aerodynamic_resistance=100
)

result = calculate_latent_heat(state)

print("Latent Heat Flux :", result.latent_heat_flux)
