"""Mock DataProvider with deterministic synthetic data.

Used for testing the physics pipeline before the real backend exists.
All values are physically plausible for Mumbai/Thane in summer.
"""

from src.data.contract import GridData, CityData
from src.data.provider import DataProvider


def _mumbai_grids() -> list[GridData]:
    """Synthetic grid cells representing Mumbai urban zones."""
    return [
        GridData(
            grid_id="MUM-001", latitude=19.0760, longitude=72.8777, area_m2=10000,
            lst_k=318.15, solar_radiation=950, net_radiation=650, ground_heat_flux=250,
            humidity=0.45, air_temperature_k=308.15, wind_speed=3.5, wind_direction=225,
            vpd=3.5, delta=0.25, aerodynamic_resistance=50,
            ndvi=0.05, lai=0.05, tree_cover=0.02,
            building_density=0.85, road_density=0.70, population_density=32000,
            elevation=14, slope=1.0, sky_view_factor=0.3,
            albedo=0.18, distance_to_water=2000, degradation_factor=0.9,
        ),
        GridData(
            grid_id="MUM-002", latitude=19.0596, longitude=72.8295, area_m2=10000,
            lst_k=312.15, solar_radiation=950, net_radiation=600, ground_heat_flux=180,
            humidity=0.50, air_temperature_k=306.15, wind_speed=4.0, wind_direction=210,
            vpd=2.8, delta=0.22, aerodynamic_resistance=45,
            ndvi=0.35, lai=2.0, tree_cover=0.25,
            building_density=0.60, road_density=0.50, population_density=20000,
            elevation=11, slope=0.5, sky_view_factor=0.6,
            albedo=0.25, distance_to_water=800, degradation_factor=0.4,
        ),
        GridData(
            grid_id="MUM-003", latitude=19.1364, longitude=72.9145, area_m2=10000,
            lst_k=308.15, solar_radiation=950, net_radiation=550, ground_heat_flux=120,
            humidity=0.60, air_temperature_k=304.15, wind_speed=5.0, wind_direction=200,
            vpd=2.0, delta=0.18, aerodynamic_resistance=35,
            ndvi=0.60, lai=3.5, tree_cover=0.55,
            building_density=0.30, road_density=0.25, population_density=8000,
            elevation=18, slope=2.0, sky_view_factor=0.85,
            albedo=0.30, distance_to_water=150, degradation_factor=0.1,
        ),
        GridData(
            grid_id="MUM-004", latitude=18.9388, longitude=72.8354, area_m2=10000,
            lst_k=315.15, solar_radiation=950, net_radiation=620, ground_heat_flux=220,
            humidity=0.48, air_temperature_k=307.15, wind_speed=3.0, wind_direction=240,
            vpd=3.2, delta=0.24, aerodynamic_resistance=55,
            ndvi=0.10, lai=0.3, tree_cover=0.08,
            building_density=0.75, road_density=0.65, population_density=28000,
            elevation=8, slope=0.5, sky_view_factor=0.4,
            albedo=0.20, distance_to_water=3000, degradation_factor=0.7,
        ),
        GridData(
            grid_id="MUM-005", latitude=19.0300, longitude=72.8567, area_m2=10000,
            lst_k=320.15, solar_radiation=950, net_radiation=680, ground_heat_flux=280,
            humidity=0.40, air_temperature_k=309.15, wind_speed=2.5, wind_direction=250,
            vpd=4.0, delta=0.28, aerodynamic_resistance=65,
            ndvi=0.02, lai=0.05, tree_cover=0.01,
            building_density=0.90, road_density=0.80, population_density=38000,
            elevation=5, slope=0.2, sky_view_factor=0.25,
            albedo=0.15, distance_to_water=5000, degradation_factor=0.95,
        ),
    ]


def _thane_grids() -> list[GridData]:
    """Synthetic grid cells representing Thane urban zones."""
    return [
        GridData(
            grid_id="THA-001", latitude=19.1960, longitude=72.9630, area_m2=10000,
            lst_k=316.15, solar_radiation=950, net_radiation=630, ground_heat_flux=230,
            humidity=0.47, air_temperature_k=307.15, wind_speed=3.2, wind_direction=220,
            vpd=3.3, delta=0.24, aerodynamic_resistance=52,
            ndvi=0.08, lai=0.1, tree_cover=0.05,
            building_density=0.80, road_density=0.68, population_density=30000,
            elevation=20, slope=1.5, sky_view_factor=0.35,
            albedo=0.19, distance_to_water=1200, degradation_factor=0.85,
        ),
        GridData(
            grid_id="THA-002", latitude=19.2100, longitude=72.9750, area_m2=10000,
            lst_k=310.15, solar_radiation=950, net_radiation=570, ground_heat_flux=140,
            humidity=0.55, air_temperature_k=305.15, wind_speed=4.5, wind_direction=210,
            vpd=2.3, delta=0.20, aerodynamic_resistance=38,
            ndvi=0.45, lai=2.5, tree_cover=0.35,
            building_density=0.45, road_density=0.35, population_density=15000,
            elevation=25, slope=3.0, sky_view_factor=0.75,
            albedo=0.28, distance_to_water=500, degradation_factor=0.2,
        ),
        GridData(
            grid_id="THA-003", latitude=19.1850, longitude=72.9500, area_m2=10000,
            lst_k=319.15, solar_radiation=950, net_radiation=670, ground_heat_flux=260,
            humidity=0.42, air_temperature_k=308.65, wind_speed=2.8, wind_direction=235,
            vpd=3.8, delta=0.27, aerodynamic_resistance=60,
            ndvi=0.03, lai=0.05, tree_cover=0.02,
            building_density=0.88, road_density=0.75, population_density=35000,
            elevation=12, slope=0.8, sky_view_factor=0.28,
            albedo=0.16, distance_to_water=4000, degradation_factor=0.92,
        ),
        GridData(
            grid_id="THA-004", latitude=19.2200, longitude=72.9800, area_m2=10000,
            lst_k=313.15, solar_radiation=950, net_radiation=600, ground_heat_flux=170,
            humidity=0.52, air_temperature_k=306.15, wind_speed=3.8, wind_direction=215,
            vpd=2.6, delta=0.21, aerodynamic_resistance=42,
            ndvi=0.30, lai=1.5, tree_cover=0.20,
            building_density=0.55, road_density=0.45, population_density=18000,
            elevation=22, slope=2.5, sky_view_factor=0.65,
            albedo=0.24, distance_to_water=900, degradation_factor=0.35,
        ),
        GridData(
            grid_id="THA-005", latitude=19.1750, longitude=72.9400, area_m2=10000,
            lst_k=317.15, solar_radiation=950, net_radiation=640, ground_heat_flux=240,
            humidity=0.44, air_temperature_k=307.65, wind_speed=3.0, wind_direction=230,
            vpd=3.5, delta=0.25, aerodynamic_resistance=55,
            ndvi=0.06, lai=0.15, tree_cover=0.04,
            building_density=0.78, road_density=0.62, population_density=27000,
            elevation=15, slope=1.2, sky_view_factor=0.38,
            albedo=0.20, distance_to_water=2500, degradation_factor=0.80,
        ),
    ]


_CITY_DATA: dict[str, list[GridData]] = {
    "mumbai": _mumbai_grids(),
    "thane": _thane_grids(),
}


class MockProvider(DataProvider):
    """Deterministic synthetic data provider for testing."""

    def get_city_data(self, city: str) -> CityData:
        key = city.strip().lower()
        grids = _CITY_DATA.get(key)
        if grids is None:
            raise KeyError(
                f"City '{city}' not found in MockProvider. "
                f"Available: {', '.join(_CITY_DATA.keys())}"
            )
        return CityData(city=city.title(), grids=list(grids))
