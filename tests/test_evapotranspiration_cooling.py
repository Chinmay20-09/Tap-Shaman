import numpy as np
import pytest
from src.physics.state import CityState
from src.physics.equations.evapotranspiration_cooling import calculate_evapotranspiration_cooling
from src.physics.constants import RHO_A, CP


def _val(arr):
    """Extract a scalar from a 1-element numpy array."""
    return arr.item() if hasattr(arr, 'item') else float(arr)


def _make_state(**overrides):
    """Helper to create a CityState with defaults for formula 2 testing."""
    defaults = dict(
        solar_radiation=np.array([950.0]),
        degradation_factor=np.array([0.5]),
        lst_k=np.array([310.0]),
        lai=np.array([2.0]),
        delta=np.array([0.25]),
        net_radiation=np.array([600.0]),
        ground_heat_flux=np.array([200.0]),
        vpd=np.array([3.0]),
        aerodynamic_resistance=np.array([50.0]),
        svf=np.array([0.5]),
        albedo=np.array([0.25]),
        latent_heat_flux=200.0,
        mixing_layer_height=np.array([1000.0]),
        exposure_timeframe=np.array([3600.0]),
    )
    defaults.update(overrides)
    return CityState(**defaults)


class TestEvapotranspirationCooling:
    """Tests for calculate_evapotranspiration_cooling."""

    def test_positive_latent_heat_cools(self):
        """Positive latent heat flux should produce positive ΔT (cooling)."""
        state = _make_state(latent_heat_flux=200.0)
        result = calculate_evapotranspiration_cooling(state)
        assert _val(result.delta_t_et) > 0

    def test_zero_latent_heat_no_cooling(self):
        """Zero latent heat flux should produce zero ΔT."""
        state = _make_state(latent_heat_flux=0.0)
        result = calculate_evapotranspiration_cooling(state)
        assert _val(result.delta_t_et) == pytest.approx(0.0, abs=1e-10)

    def test_higher_latent_heat_more_cooling(self):
        """Higher latent heat flux should produce more cooling."""
        low = _make_state(latent_heat_flux=100.0)
        high = _make_state(latent_heat_flux=400.0)
        r_low = calculate_evapotranspiration_cooling(low)
        r_high = calculate_evapotranspiration_cooling(high)
        assert _val(r_high.delta_t_et) > _val(r_low.delta_t_et)

    def test_lower_mixing_layer_more_cooling(self):
        """Lower mixing layer height should produce more cooling (less dilution)."""
        shallow = _make_state(mixing_layer_height=np.array([500.0]))
        deep = _make_state(mixing_layer_height=np.array([2000.0]))
        r_shallow = calculate_evapotranspiration_cooling(shallow)
        r_deep = calculate_evapotranspiration_cooling(deep)
        assert _val(r_shallow.delta_t_et) > _val(r_deep.delta_t_et)

    def test_longer_exposure_more_cooling(self):
        """Longer exposure timeframe should produce more cooling."""
        short = _make_state(exposure_timeframe=np.array([1800.0]))
        long = _make_state(exposure_timeframe=np.array([7200.0]))
        r_short = calculate_evapotranspiration_cooling(short)
        r_long = calculate_evapotranspiration_cooling(long)
        assert _val(r_long.delta_t_et) > _val(r_short.delta_t_et)

    def test_output_clamped(self):
        """Output should be clamped to [0, 5] °C."""
        state = _make_state(
            latent_heat_flux=1000.0,
            mixing_layer_height=np.array([100.0]),
            exposure_timeframe=np.array([86400.0]),  # 24 hours
        )
        result = calculate_evapotranspiration_cooling(state)
        assert 0.0 <= _val(result.delta_t_et) <= 5.0

    def test_manual_calculation(self):
        """Verify against manual unit calculation."""
        le = 200.0  # W/m²
        za = 1000.0  # m
        dt = 3600.0  # seconds
        expected = (le / (RHO_A * CP * za)) * dt
        state = _make_state(latent_heat_flux=le, mixing_layer_height=np.array([za]),
                           exposure_timeframe=np.array([dt]))
        result = calculate_evapotranspiration_cooling(state)
        assert _val(result.delta_t_et) == pytest.approx(expected, rel=1e-6)

    def test_vectorized_grid_input(self):
        """Should handle multi-pixel grid arrays."""
        state = CityState(
            solar_radiation=np.array([900.0, 950.0, 800.0]),
            degradation_factor=np.array([0.0, 0.5, 0.9]),
            lst_k=np.array([293.0, 310.0, 320.0]),
            lai=np.array([2.0, 1.0, 0.5]),
            delta=np.array([0.1, 0.2, 0.25]),
            net_radiation=np.array([500.0, 600.0, 400.0]),
            ground_heat_flux=np.array([100.0, 200.0, 300.0]),
            vpd=np.array([1.0, 2.5, 3.5]),
            aerodynamic_resistance=np.array([100.0, 60.0, 40.0]),
            latent_heat_flux=np.array([300.0, 150.0, 0.0]),
            mixing_layer_height=np.array([800.0, 1000.0, 1200.0]),
            exposure_timeframe=np.array([3600.0, 3600.0, 3600.0]),
        )
        result = calculate_evapotranspiration_cooling(state)
        assert result.delta_t_et.shape == (3,)
        assert np.all(np.isfinite(result.delta_t_et))

    def test_mixing_layer_minimum_enforced(self):
        """Mixing layer height below 100m should be clamped to 100m."""
        # Use a small latent heat so result isn't clamped to 5.0
        state = _make_state(latent_heat_flux=50.0, mixing_layer_height=np.array([50.0]))
        result = calculate_evapotranspiration_cooling(state)
        # With za=100 (clamped): ΔT = 50 / (1.204 * 1005 * 100) * 3600
        expected = (50.0 / (RHO_A * CP * 100.0)) * 3600.0
        assert _val(result.delta_t_et) == pytest.approx(expected, rel=1e-6)
