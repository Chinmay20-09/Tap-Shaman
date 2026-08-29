"""Tests for MockProvider."""

import pytest
from src.data.contract import CityData, GridData
from src.data.mock_provider import MockProvider
from src.data.provider import DataProvider


class TestMockProvider:
    def test_is_data_provider(self):
        """MockProvider must implement DataProvider."""
        assert issubclass(MockProvider, DataProvider)

    def test_returns_city_data(self, capsys):
        """get_city_data must return a CityData object."""
        provider = MockProvider()
        result = provider.get_city_data("Mumbai")
        assert isinstance(result, CityData)
        assert result.city == "Mumbai"

    def test_mumbai_has_grids(self):
        """Mumbai must contain at least 5 grids."""
        provider = MockProvider()
        data = provider.get_city_data("Mumbai")
        assert len(data.grids) >= 5

    def test_thane_has_grids(self):
        """Thane must contain at least 5 grids."""
        provider = MockProvider()
        data = provider.get_city_data("Thane")
        assert len(data.grids) >= 5

    def test_case_insensitive_lookup(self):
        """City lookup should be case-insensitive."""
        provider = MockProvider()
        lower = provider.get_city_data("mumbai")
        title = provider.get_city_data("Mumbai")
        assert lower.city == title.city
        assert len(lower.grids) == len(title.grids)

    def test_grid_fields_complete(self):
        """Every grid must have all required input fields."""
        provider = MockProvider()
        required = [
            "grid_id", "latitude", "longitude", "area_m2",
            "lst_k", "solar_radiation", "net_radiation", "ground_heat_flux",
            "humidity", "air_temperature_k", "wind_speed", "wind_direction",
            "vpd", "delta", "aerodynamic_resistance",
            "ndvi", "lai", "tree_cover",
            "building_density", "road_density", "population_density",
            "elevation", "slope", "sky_view_factor",
            "albedo", "distance_to_water",
        ]
        for city in ["Mumbai", "Thane"]:
            data = provider.get_city_data(city)
            for grid in data.grids:
                for field in required:
                    assert hasattr(grid, field), f"{grid.grid_id} missing {field}"

    def test_physically_plausible_values(self):
        """Values should be within physically plausible ranges."""
        provider = MockProvider()
        for city in ["Mumbai", "Thane"]:
            data = provider.get_city_data(city)
            for grid in data.grids:
                assert 0.0 <= grid.sky_view_factor <= 1.0, f"{grid.grid_id} svf out of range"
                assert 0.0 <= grid.ndvi <= 1.0, f"{grid.grid_id} ndvi out of range"
                assert grid.lst_k > 250, f"{grid.grid_id} lst_k too low"
                assert grid.lst_k < 350, f"{grid.grid_id} lst_k too high"
                assert grid.solar_radiation > 0
                assert grid.aerodynamic_resistance > 0

    def test_unknown_city_raises_key_error(self):
        """Requesting an unknown city must raise KeyError."""
        provider = MockProvider()
        with pytest.raises(KeyError, match="not found"):
            provider.get_city_data("London")

    def test_deterministic_output(self):
        """Same city call must return identical data every time."""
        provider = MockProvider()
        a = provider.get_city_data("Mumbai")
        b = provider.get_city_data("Mumbai")
        assert a.city == b.city
        assert len(a.grids) == len(b.grids)
        for ga, gb in zip(a.grids, b.grids):
            assert ga.grid_id == gb.grid_id
            assert ga.lst_k == gb.lst_k
