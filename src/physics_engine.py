"""PhysicsEngine — public orchestration layer.

Bridges the DataProvider (data contract) with the physics equations.
The engine never knows where data comes from — it only works with
CityData → CityState → GridResult → CityResult.
"""

import numpy as np
from src.data.contract import CityData, CityResult, GridData, GridResult
from src.data.provider import DataProvider
from src.physics.state import CityState
from src.physics.registry import run_equations


def _grid_to_state(grid: GridData) -> CityState:
    """Convert a GridData input into the CityState format expected by equations."""
    degradation = grid.degradation_factor

    return CityState(
        solar_radiation=np.array([grid.solar_radiation]),
        degradation_factor=np.array([degradation]),
        lst_k=np.array([grid.lst_k]),
        lai=np.array([grid.lai]),
        delta=np.array([grid.delta]),
        net_radiation=np.array([grid.net_radiation]),
        ground_heat_flux=np.array([grid.ground_heat_flux]),
        vpd=np.array([grid.vpd]),
        aerodynamic_resistance=np.array([grid.aerodynamic_resistance]),
        svf=np.array([grid.sky_view_factor]),
        albedo=np.array([grid.albedo]),
        # Formula 1: Temperature Reduction from Albedo
        target_albedo=np.array([grid.target_albedo]),
        cloud_fraction=np.array([grid.cloud_fraction]),
        # Formula 2: Evapotranspiration Cooling Effect
        mixing_layer_height=np.array([grid.mixing_layer_height]),
        exposure_timeframe=np.array([grid.exposure_timeframe]),
        # Formula 3: Canopy Cooling & Tree Count
        target_temp_reduction=np.array([grid.target_temp_reduction]),
        cooling_coefficient=np.array([grid.cooling_coefficient]),
        crown_radius=np.array([grid.crown_radius]),
        area_m2=np.array([grid.area_m2]),
        # Formula 4: Sky View Factor (from building geometry)
        building_elevation_angles=[],
        azimuthal_segments=[],
        # Formula 5: NDVI to Fractional Vegetation
        nir_band=np.array([grid.nir_band]),
        red_band=np.array([grid.red_band]),
        ndvi_min=np.array([grid.ndvi_min]),
        ndvi_max=np.array([grid.ndvi_max]),
    )


def _state_to_result(grid: GridData, state: CityState) -> GridResult:
    """Convert computed CityState back into a GridResult."""
    albedo = float(state.effective_albedo[0]) if hasattr(state.effective_albedo, '__getitem__') else float(state.effective_albedo)
    absorbed = float(state.absorbed_shortwave[0]) if hasattr(state.absorbed_shortwave, '__getitem__') else float(state.absorbed_shortwave)
    latent = float(state.latent_heat_flux) if not hasattr(state.latent_heat_flux, '__getitem__') else float(state.latent_heat_flux[0])

    # Heat score: normalized 0–1 based on temperature relative to a reference
    # 300K = low heat, 325K = extreme heat
    temp = grid.lst_k
    heat_score = max(0.0, min(1.0, (temp - 300.0) / 25.0))

    # Hotspot: surface temp > 315 K (42°C) or heat_score > 0.6
    hotspot = temp > 315.0 or heat_score > 0.6

    # Formula 1: Temperature Reduction from Albedo
    delta_t_albedo = float(state.delta_t_albedo[0]) if hasattr(state.delta_t_albedo, '__getitem__') else float(state.delta_t_albedo)

    # Formula 2: Evapotranspiration Cooling Effect
    delta_t_et = float(state.delta_t_et[0]) if hasattr(state.delta_t_et, '__getitem__') else float(state.delta_t_et)

    # Formula 3: Canopy Cooling & Tree Count
    canopy_area = float(state.canopy_area[0]) if hasattr(state.canopy_area, '__getitem__') else float(state.canopy_area)
    tree_count = int(state.tree_count[0]) if hasattr(state.tree_count, '__getitem__') else int(state.tree_count)

    # Formula 4: Sky View Factor
    svf_computed = float(state.svf_computed[0]) if hasattr(state.svf_computed, '__getitem__') else float(state.svf_computed)

    # Formula 5: NDVI to Fractional Vegetation
    fractional_veg = float(state.fractional_vegetation[0]) if hasattr(state.fractional_vegetation, '__getitem__') else float(state.fractional_vegetation)

    return GridResult(
        grid_id=grid.grid_id,
        latitude=grid.latitude,
        longitude=grid.longitude,
        heat_score=round(heat_score, 4),
        surface_temperature_k=grid.lst_k,
        albedo=round(albedo, 4),
        absorbed_radiation=round(absorbed, 2),
        latent_heat_flux=round(latent, 2),
        hotspot=hotspot,
        delta_t_albedo=round(delta_t_albedo, 4),
        delta_t_et=round(delta_t_et, 4),
        canopy_area=round(canopy_area, 2),
        tree_count=tree_count,
        svf_computed=round(svf_computed, 4),
        fractional_vegetation=round(fractional_veg, 4),
    )


class PhysicsEngine:
    """Orchestrates the physics pipeline: DataProvider → CityState → equations → results.

    Usage:
        provider = MockProvider()
        engine = PhysicsEngine(provider)
        result = engine.analyze_city("Mumbai")
    """

    def __init__(self, data_provider: DataProvider):
        self._provider = data_provider

    def analyze_city(self, city: str) -> CityResult:
        """Run the full physics pipeline for a city.

        Args:
            city: City name.

        Returns:
            CityResult with per-grid results and city-level aggregates.

        Raises:
            KeyError: If the city is not available from the provider.
        """
        city_data = self._provider.get_city_data(city)

        grid_results: list[GridResult] = []
        for grid in city_data.grids:
            state = _grid_to_state(grid)
            state = run_equations(state)
            result = _state_to_result(grid, state)
            grid_results.append(result)

        # Aggregate
        n = len(grid_results) if grid_results else 1
        avg_heat = sum(r.heat_score for r in grid_results) / n
        avg_temp = sum(r.surface_temperature_k for r in grid_results) / n
        hotspots = sum(1 for r in grid_results if r.hotspot)

        return CityResult(
            city=city_data.city,
            grids=grid_results,
            average_heat_score=round(avg_heat, 4),
            average_surface_temperature_k=round(avg_temp, 2),
            hotspot_count=hotspots,
        )
