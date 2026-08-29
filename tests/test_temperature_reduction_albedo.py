import numpy as np
import pytest
from src.physics.state import CityState
from src.physics.equations.temperature_reduction_albedo import calculate_temperature_reduction_albedo


def _val(arr):
    """Extract a scalar from a 1-element numpy array."""
    return arr.item() if hasattr(arr, 'item') else float(arr)


def _make_state(**overrides):
    """Helper to create a CityState with defaults for formula 1 testing."""
    defaults = dict(
        solar_radiation=np.array([950.0]),
        degradation_factor=np.array([0.5]),
        lst_k=np.array([315.0]),
        lai=np.array([1.0]),
        delta=np.array([0.25]),
        net_radiation=np.array([600.0]),
        ground_heat_flux=np.array([200.0]),
        vpd=np.array([3.0]),
        aerodynamic_resistance=np.array([50.0]),
        svf=np.array([0.5]),
        albedo=np.array([0.20]),
        target_albedo=np.array([0.70]),
        cloud_fraction=np.array([0.0]),
    )
    defaults.update(overrides)
    return CityState(**defaults)


class TestTemperatureReductionAlbedo:
    """Tests for calculate_temperature_reduction_albedo."""

    def test_basic_cooling_positive(self):
        """Higher target albedo than current should produce positive ΔT (cooling)."""
        state = _make_state(albedo=np.array([0.20]), target_albedo=np.array([0.70]))
        result = calculate_temperature_reduction_albedo(state)
        assert _val(result.delta_t_albedo) > 0, "Should produce cooling when target > current albedo"

    def test_no_change_zero_delta(self):
        """Same albedo and target should produce zero ΔT."""
        state = _make_state(albedo=np.array([0.30]), target_albedo=np.array([0.30]))
        result = calculate_temperature_reduction_albedo(state)
        assert _val(result.delta_t_albedo) == pytest.approx(0.0, abs=1e-10)

    def test_heating_when_target_lower(self):
        """Lower target albedo than current should produce negative ΔT (heating)."""
        state = _make_state(albedo=np.array([0.50]), target_albedo=np.array([0.20]))
        result = calculate_temperature_reduction_albedo(state)
        assert _val(result.delta_t_albedo) < 0, "Should produce heating when target < current albedo"

    def test_cloud_cover_reduces_cooling(self):
        """Cloud cover should reduce the cooling effect."""
        clear = _make_state(cloud_fraction=np.array([0.0]))
        cloudy = _make_state(cloud_fraction=np.array([0.8]))
        r_clear = calculate_temperature_reduction_albedo(clear)
        r_cloudy = calculate_temperature_reduction_albedo(cloudy)
        assert _val(r_clear.delta_t_albedo) > _val(r_cloudy.delta_t_albedo)

    def test_manual_calculation(self):
        """Verify formula matches manual calculation."""
        S = 950.0
        alpha1 = 0.20
        alpha2 = 0.40  # small difference to stay within clamp
        fc = 0.3
        # hc = 10 + 15 * clip((950-800)/300, 0, 1) = 10 + 15*0.5 = 17.5
        hc = 10.0 + 15.0 * min(max((S - 800.0) / 300.0, 0.0), 1.0)
        expected = S * (alpha2 - alpha1) * (1.0 - fc) / hc
        state = _make_state(solar_radiation=np.array([S]),
                           albedo=np.array([alpha1]), target_albedo=np.array([alpha2]),
                           cloud_fraction=np.array([fc]))
        result = calculate_temperature_reduction_albedo(state)
        assert _val(result.delta_t_albedo) == pytest.approx(expected, rel=1e-4)

    def test_output_clamped(self):
        """Output should be clamped to [-10, 10] °C."""
        # Extreme case: very high solar, huge albedo difference, no clouds
        state = _make_state(
            solar_radiation=np.array([1500.0]),
            albedo=np.array([0.05]),
            target_albedo=np.array([0.85]),
            cloud_fraction=np.array([0.0]),
        )
        result = calculate_temperature_reduction_albedo(state)
        assert -10.0 <= _val(result.delta_t_albedo) <= 10.0

    def test_vectorized_grid_input(self):
        """Should handle multi-pixel grid arrays."""
        state = CityState(
            solar_radiation=np.array([800.0, 950.0, 1100.0]),
            degradation_factor=np.array([0.0, 0.5, 0.9]),
            lst_k=np.array([312.0, 315.0, 318.0]),
            lai=np.array([1.0, 1.0, 1.0]),
            delta=np.array([0.2, 0.25, 0.3]),
            net_radiation=np.array([500.0, 600.0, 700.0]),
            ground_heat_flux=np.array([150.0, 200.0, 250.0]),
            vpd=np.array([2.0, 3.0, 4.0]),
            aerodynamic_resistance=np.array([40.0, 50.0, 60.0]),
            svf=np.array([0.8, 0.5, 0.3]),
            albedo=np.array([0.15, 0.20, 0.25]),
            target_albedo=np.array([0.70, 0.70, 0.70]),
            cloud_fraction=np.array([0.0, 0.2, 0.5]),
        )
        result = calculate_temperature_reduction_albedo(state)
        assert result.delta_t_albedo.shape == (3,)
        assert np.all(np.isfinite(result.delta_t_albedo))

    def test_albedo_attribute_used(self):
        """Should use state.albedo as the initial albedo (α1)."""
        state = _make_state(albedo=np.array([0.15]), target_albedo=np.array([0.75]))
        result = calculate_temperature_reduction_albedo(state)
        # Manual calculation: ΔT = 950 * (0.75 - 0.15) * 1.0 / hc
        # hc depends on S, but the key is the albedo difference drives the result
        assert _val(result.delta_t_albedo) > 0
