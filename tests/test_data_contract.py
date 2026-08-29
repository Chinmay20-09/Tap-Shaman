"""Tests for data contracts (GridData, CityData, GridResult, CityResult)."""

import pytest
from src.data.contract import CityData, CityResult, GridData, GridResult


@pytest.fixture
def sample_grid():
    """A minimal valid GridData."""
    return GridData(
        grid_id="TEST-001", latitude=19.0, longitude=72.8, area_m2=10000,
        lst_k=315.0, solar_radiation=900, net_radiation=600, ground_heat_flux=200,
        humidity=0.5, air_temperature_k=305.0, wind_speed=3.0, wind_direction=180,
        vpd=2.5, delta=0.2, aerodynamic_resistance=50,
        ndvi=0.3, lai=1.5, tree_cover=0.2,
        building_density=0.6, road_density=0.5, population_density=20000,
        elevation=10, slope=1.0, sky_view_factor=0.5,
        albedo=0.25, distance_to_water=1000,
    )


class TestGridData:
    def test_required_fields_present(self, sample_grid):
        """GridData must have all required fields."""
        assert sample_grid.grid_id == "TEST-001"
        assert sample_grid.latitude == 19.0
        assert sample_grid.longitude == 72.8
        assert sample_grid.lst_k == 315.0
        assert sample_grid.solar_radiation == 900
        assert sample_grid.vpd == 2.5
        assert sample_grid.lai == 1.5
        assert sample_grid.sky_view_factor == 0.5
        assert sample_grid.albedo == 0.25

    def test_default_degradation_factor(self, sample_grid):
        """degradation_factor should default to 0.5."""
        assert sample_grid.degradation_factor == 0.5

    def test_explicit_degradation_factor(self):
        """degradation_factor can be set explicitly."""
        grid = GridData(
            grid_id="X", latitude=0, longitude=0, area_m2=1,
            lst_k=300, solar_radiation=800, net_radiation=500,
            ground_heat_flux=150, humidity=0.5, air_temperature_k=300,
            wind_speed=2, wind_direction=0, vpd=1.5, delta=0.15,
            aerodynamic_resistance=60, ndvi=0.1, lai=0.2, tree_cover=0.1,
            building_density=0.7, road_density=0.6, population_density=25000,
            elevation=5, slope=0.5, sky_view_factor=0.4, albedo=0.2,
            distance_to_water=500, degradation_factor=0.9,
        )
        assert grid.degradation_factor == 0.9


class TestCityData:
    def test_city_data_structure(self, sample_grid):
        """CityData contains a city name and a list of grids."""
        city = CityData(city="Mumbai", grids=[sample_grid])
        assert city.city == "Mumbai"
        assert len(city.grids) == 1
        assert city.grids[0].grid_id == "TEST-001"

    def test_empty_grids_default(self):
        """CityData defaults to empty grid list."""
        city = CityData(city="Test")
        assert city.grids == []


class TestGridResult:
    def test_grid_result_fields(self):
        """GridResult must have all required output fields."""
        result = GridResult(
            grid_id="R-001", latitude=19.0, longitude=72.8,
            heat_score=0.72, surface_temperature_k=318.0,
            albedo=0.22, absorbed_radiation=741.0,
            latent_heat_flux=150.0, hotspot=True,
        )
        assert result.heat_score == 0.72
        assert result.hotspot is True
        assert result.latent_heat_flux == 150.0


class TestCityResult:
    def test_city_result_aggregation(self):
        """CityResult should hold multiple GridResults and aggregates."""
        grids = [
            GridResult("G1", 19.0, 72.8, 0.7, 318.0, 0.2, 740.0, 100.0, True),
            GridResult("G2", 19.1, 72.9, 0.4, 310.0, 0.3, 665.0, 200.0, False),
        ]
        city = CityResult(
            city="Mumbai", grids=grids,
            average_heat_score=0.55, average_surface_temperature_k=314.0,
            hotspot_count=1,
        )
        assert len(city.grids) == 2
        assert city.hotspot_count == 1
        assert city.average_heat_score == 0.55
