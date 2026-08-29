import numpy as np
import pytest
from src.physics.state import CityState
from src.physics.equations.evapotranspiration import calculate_latent_heat


def _val(arr):
    """Extract a scalar from a 1-element numpy array."""
    return arr.item() if hasattr(arr, 'item') else float(arr)


@pytest.fixture
def vegetated_state():
    """A well-vegetated urban surface (park or green roof) at moderate temp."""
    return CityState(
        solar_radiation=np.array([900.0]),
        degradation_factor=np.array([0.5]),
        lst_k=np.array([293.15]),  # 20°C — below thermal stress threshold
        lai=np.array([2.0]),
        delta=np.array([0.1]),
        net_radiation=np.array([500.0]),
        ground_heat_flux=np.array([100.0]),
        vpd=np.array([1.0]),
        aerodynamic_resistance=np.array([100.0]),
    )


@pytest.fixture
def bare_concrete_state():
    """A bare concrete surface with no vegetation."""
    return CityState(
        solar_radiation=np.array([950.0]),
        degradation_factor=np.array([0.8]),
        lst_k=np.array([318.15]),
        lai=np.array([0.05]),  # near zero — no vegetation
        delta=np.array([0.25]),
        net_radiation=np.array([650.0]),
        ground_heat_flux=np.array([250.0]),
        vpd=np.array([3.5]),
        aerodynamic_resistance=np.array([50.0]),
    )


@pytest.fixture
def thermally_stressed_state():
    """Vegetated surface exceeding 35°C — stomata close."""
    return CityState(
        solar_radiation=np.array([950.0]),
        degradation_factor=np.array([0.3]),
        lst_k=np.array([315.0]),  # 41.85°C — above 308.15 K threshold
        lai=np.array([3.0]),
        delta=np.array([0.25]),
        net_radiation=np.array([650.0]),
        ground_heat_flux=np.array([200.0]),
        vpd=np.array([3.0]),
        aerodynamic_resistance=np.array([50.0]),
    )


class TestLatentHeat:
    """Tests for calculate_latent_heat (Penman-Monteith)."""

    def test_vegetated_positive_latent_heat(self, vegetated_state):
        """A vegetated surface should produce a positive latent heat flux."""
        result = calculate_latent_heat(vegetated_state)
        assert float(result.latent_heat_flux) > 0.0

    def test_bare_concrete_zero_latent_heat(self, bare_concrete_state):
        """Bare concrete with LAI < 0.1 should produce zero latent heat."""
        result = calculate_latent_heat(bare_concrete_state)
        assert float(result.latent_heat_flux) == 0.0

    def test_thermal_stress_reduces_flux(self, vegetated_state, thermally_stressed_state):
        """Higher temperature should reduce latent heat due to stomatal closure."""
        cool = calculate_latent_heat(vegetated_state)
        hot = calculate_latent_heat(thermally_stressed_state)
        assert float(cool.latent_heat_flux) > float(hot.latent_heat_flux)

    def test_surface_resistance_positive(self, vegetated_state):
        """Surface resistance should always be positive."""
        result = calculate_latent_heat(vegetated_state)
        assert _val(result.surface_resistance) > 0.0

    def test_surface_resistance_inversely_proportional_to_lai(self):
        """Higher LAI should produce lower surface resistance."""
        base = dict(
            solar_radiation=np.array([900.0]),
            degradation_factor=np.array([0.5]),
            lst_k=np.array([293.15]),
            delta=np.array([0.1]),
            net_radiation=np.array([500.0]),
            ground_heat_flux=np.array([100.0]),
            vpd=np.array([1.0]),
            aerodynamic_resistance=np.array([100.0]),
        )
        low = calculate_latent_heat(CityState(**base, lai=np.array([0.5])))
        high = calculate_latent_heat(CityState(**base, lai=np.array([3.0])))
        assert _val(low.surface_resistance) > _val(high.surface_resistance)

    def test_higher_vpd_increases_flux(self):
        """Higher vapor pressure deficit should increase latent heat flux."""
        base = dict(
            solar_radiation=np.array([900.0]),
            degradation_factor=np.array([0.5]),
            lst_k=np.array([293.15]),
            lai=np.array([2.0]),
            delta=np.array([0.1]),
            net_radiation=np.array([500.0]),
            ground_heat_flux=np.array([100.0]),
            aerodynamic_resistance=np.array([100.0]),
        )
        low = calculate_latent_heat(CityState(**base, vpd=np.array([0.5])))
        high = calculate_latent_heat(CityState(**base, vpd=np.array([2.0])))
        assert float(high.latent_heat_flux) > float(low.latent_heat_flux)

    def test_vectorized_grid_input(self):
        """Function should handle multi-pixel grid arrays."""
        state = CityState(
            solar_radiation=np.array([900.0, 950.0, 800.0]),
            degradation_factor=np.array([0.0, 0.5, 0.9]),
            lst_k=np.array([293.0, 310.0, 320.0]),
            lai=np.array([2.0, 1.0, 0.05]),
            delta=np.array([0.1, 0.2, 0.25]),
            net_radiation=np.array([500.0, 600.0, 400.0]),
            ground_heat_flux=np.array([100.0, 200.0, 300.0]),
            vpd=np.array([1.0, 2.5, 3.5]),
            aerodynamic_resistance=np.array([100.0, 60.0, 40.0]),
        )
        result = calculate_latent_heat(state)
        assert np.isfinite(float(result.latent_heat_flux))
