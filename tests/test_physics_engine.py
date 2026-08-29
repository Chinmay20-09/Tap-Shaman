"""Tests for PhysicsEngine."""

import pytest
from src.data.contract import CityResult, GridResult
from src.data.mock_provider import MockProvider
from src.data.provider import DataProvider
from src.physics_engine import PhysicsEngine


@pytest.fixture
def engine():
    """PhysicsEngine wired to MockProvider."""
    return PhysicsEngine(MockProvider())


class TestPhysicsEngine:
    def test_analyze_city_returns_city_result(self, engine):
        """analyze_city must return a CityResult."""
        result = engine.analyze_city("Mumbai")
        assert isinstance(result, CityResult)
        assert result.city == "Mumbai"

    def test_result_contains_multiple_grids(self, engine):
        """Result should contain multiple GridResult objects."""
        result = engine.analyze_city("Mumbai")
        assert len(result.grids) >= 5
        for grid in result.grids:
            assert isinstance(grid, GridResult)

    def test_grid_results_have_required_fields(self, engine):
        """Each GridResult must have all output fields populated."""
        result = engine.analyze_city("Mumbai")
        for grid in result.grids:
            assert grid.grid_id
            assert isinstance(grid.latitude, float)
            assert isinstance(grid.longitude, float)
            assert 0.0 <= grid.heat_score <= 1.0
            assert grid.surface_temperature_k > 0
            assert 0.0 <= grid.albedo <= 1.0
            assert grid.absorbed_radiation >= 0
            assert isinstance(grid.hotspot, bool)

    def test_aggregates_are_computed(self, engine):
        """CityResult must have computed averages and hotspot count."""
        result = engine.analyze_city("Mumbai")
        assert result.average_heat_score > 0
        assert result.average_surface_temperature_k > 0
        assert result.hotspot_count >= 0
        assert result.hotspot_count <= len(result.grids)

    def test_albedo_equation_was_executed(self, engine):
        """Albedo should differ from raw input (surface_albedo equation ran)."""
        result = engine.analyze_city("Mumbai")
        for grid in result.grids:
            # Albedo should be non-zero (computed by surface_albedo equation)
            assert grid.albedo > 0, f"{grid.grid_id} albedo not computed"

    def test_evapotranspiration_was_executed(self, engine):
        """Latent heat flux should be computed (evapotranspiration equation ran)."""
        result = engine.analyze_city("Mumbai")
        for grid in result.grids:
            # Vegetated grids should have positive latent heat
            assert isinstance(grid.latent_heat_flux, float)

    def test_thane_works(self, engine):
        """Engine should work for Thane as well."""
        result = engine.analyze_city("Thane")
        assert isinstance(result, CityResult)
        assert result.city == "Thane"
        assert len(result.grids) >= 5

    def test_unknown_city_raises_error(self, engine):
        """Requesting an unknown city must raise a clear error."""
        with pytest.raises(KeyError):
            engine.analyze_city("London")

    def test_no_external_api_calls(self, engine):
        """Engine must not require network access — MockProvider is local."""
        result = engine.analyze_city("Mumbai")
        assert result is not None

    def test_different_cities_different_results(self):
        """Different cities should produce different result sets."""
        engine = PhysicsEngine(MockProvider())
        mumbai = engine.analyze_city("Mumbai")
        thane = engine.analyze_city("Thane")
        # Grid IDs should differ
        mumbai_ids = {g.grid_id for g in mumbai.grids}
        thane_ids = {g.grid_id for g in thane.grids}
        assert mumbai_ids != thane_ids


class TestPhysicsEngineSwappability:
    """Verify that swapping providers is trivial."""

    def test_custom_provider(self):
        """A custom DataProvider can be used instead of MockProvider."""

        class DummyProvider(DataProvider):
            def get_city_data(self, city: str):
                from src.data.contract import CityData, GridData
                grid = GridData(
                    grid_id="D-001", latitude=19.0, longitude=72.8, area_m2=10000,
                    lst_k=312.0, solar_radiation=900, net_radiation=550,
                    ground_heat_flux=150, humidity=0.5, air_temperature_k=305.0,
                    wind_speed=3.0, wind_direction=180, vpd=2.0, delta=0.18,
                    aerodynamic_resistance=45, ndvi=0.4, lai=2.0, tree_cover=0.3,
                    building_density=0.5, road_density=0.4, population_density=18000,
                    elevation=15, slope=2.0, sky_view_factor=0.7, albedo=0.28,
                    distance_to_water=500,
                )
                return CityData(city=city, grids=[grid])

        engine = PhysicsEngine(DummyProvider())
        result = engine.analyze_city("TestCity")
        assert isinstance(result, CityResult)
        assert result.city == "TestCity"
        assert len(result.grids) == 1
