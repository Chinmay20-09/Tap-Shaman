import numpy as np
import pytest
from src.physics.state import CityState
from src.physics.equations.surface_albedo import calculate_surface_albedo


def _val(arr):
    """Extract a scalar from a 1-element numpy array."""
    return arr.item() if hasattr(arr, 'item') else float(arr)


@pytest.fixture
def fresh_concrete_state():
    """A fresh concrete surface with no degradation and open sky."""
    return CityState(
        solar_radiation=np.array([950.0]),
        degradation_factor=np.array([0.0]),
        lst_k=np.array([318.15]),
        lai=np.array([0.05]),
        delta=np.array([0.25]),
        net_radiation=np.array([650.0]),
        ground_heat_flux=np.array([250.0]),
        vpd=np.array([3.5]),
        aerodynamic_resistance=np.array([50.0]),
        svf=np.array([1.0]),
    )


@pytest.fixture
def aged_concrete_state():
    """Aged, degraded concrete with low sky view factor."""
    return CityState(
        solar_radiation=np.array([950.0]),
        degradation_factor=np.array([0.9]),
        lst_k=np.array([318.15]),
        lai=np.array([0.05]),
        delta=np.array([0.25]),
        net_radiation=np.array([650.0]),
        ground_heat_flux=np.array([250.0]),
        vpd=np.array([3.5]),
        aerodynamic_resistance=np.array([50.0]),
        svf=np.array([0.3]),
    )


class TestSurfaceAlbedo:
    """Tests for calculate_surface_albedo."""

    def test_albedo_output_bounds(self, fresh_concrete_state):
        """Albedo must stay within [0.05, 0.85] regardless of inputs."""
        result = calculate_surface_albedo(fresh_concrete_state)
        assert 0.05 <= _val(result.effective_albedo) <= 0.85

    def test_fresh_concrete_higher_albedo_than_aged(self, fresh_concrete_state, aged_concrete_state):
        """Fresh concrete should reflect more than aged concrete."""
        fresh = calculate_surface_albedo(fresh_concrete_state)
        aged = calculate_surface_albedo(aged_concrete_state)
        assert _val(fresh.effective_albedo) > _val(aged.effective_albedo)

    def test_absorbed_shortwave_calculation(self, fresh_concrete_state):
        """Absorbed = (1 - albedo) * solar_radiation."""
        result = calculate_surface_albedo(fresh_concrete_state)
        expected = (1.0 - _val(result.effective_albedo)) * 950.0
        assert _val(result.absorbed_shortwave) == pytest.approx(expected, rel=1e-6)

    def test_low_svf_reduces_albedo(self):
        """A low sky view factor (urban canyon) should lower effective albedo."""
        base = dict(
            solar_radiation=np.array([950.0]),
            degradation_factor=np.array([0.0]),
            lst_k=np.array([318.15]),
            lai=np.array([0.05]),
            delta=np.array([0.25]),
            net_radiation=np.array([650.0]),
            ground_heat_flux=np.array([250.0]),
            vpd=np.array([3.5]),
            aerodynamic_resistance=np.array([50.0]),
        )
        canyon = calculate_surface_albedo(CityState(**base, svf=np.array([0.2])))
        open_sky = calculate_surface_albedo(CityState(**base, svf=np.array([1.0])))
        assert _val(canyon.effective_albedo) < _val(open_sky.effective_albedo)

    def test_vectorized_grid_input(self):
        """Function should handle multi-pixel grid arrays."""
        state = CityState(
            solar_radiation=np.array([900.0, 950.0, 800.0]),
            degradation_factor=np.array([0.0, 0.5, 0.9]),
            lst_k=np.array([312.0, 318.0, 320.0]),
            lai=np.array([0.1, 0.5, 0.05]),
            delta=np.array([0.2, 0.25, 0.3]),
            net_radiation=np.array([600.0, 650.0, 550.0]),
            ground_heat_flux=np.array([200.0, 250.0, 280.0]),
            vpd=np.array([3.0, 3.5, 4.0]),
            aerodynamic_resistance=np.array([40.0, 50.0, 60.0]),
            svf=np.array([0.9, 0.5, 0.2]),
        )
        result = calculate_surface_albedo(state)
        assert result.effective_albedo.shape == (3,)
        assert np.all(result.effective_albedo >= 0.05)
        assert np.all(result.effective_albedo <= 0.85)

    def test_degradation_clipping(self):
        """Degradation factor outside [0, 1] should be clipped internally."""
        state = CityState(
            solar_radiation=np.array([900.0]),
            degradation_factor=np.array([1.5]),  # out of range
            lst_k=np.array([315.0]),
            lai=np.array([0.1]),
            delta=np.array([0.25]),
            net_radiation=np.array([600.0]),
            ground_heat_flux=np.array([200.0]),
            vpd=np.array([3.0]),
            aerodynamic_resistance=np.array([50.0]),
            svf=np.array([0.8]),
        )
        result = calculate_surface_albedo(state)
        assert 0.05 <= _val(result.effective_albedo) <= 0.85
