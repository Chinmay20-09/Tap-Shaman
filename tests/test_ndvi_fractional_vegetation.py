import numpy as np
import pytest
from src.physics.state import CityState
from src.physics.equations.ndvi_fractional_vegetation import calculate_ndvi_fractional_vegetation


def _val(arr):
    """Extract a scalar from a 1-element numpy array."""
    return arr.item() if hasattr(arr, 'item') else float(arr)


def _make_state(**overrides):
    """Helper to create a CityState with defaults for formula 5 testing."""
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
        albedo=np.array([0.25]),
        nir_band=np.array([0.40]),
        red_band=np.array([0.10]),
        ndvi_min=np.array([-0.2]),
        ndvi_max=np.array([0.8]),
    )
    defaults.update(overrides)
    return CityState(**defaults)


class TestNDVIFractionalVegetation:
    """Tests for calculate_ndvi_fractional_vegetation."""

    def test_ndvi_calculation(self):
        """NDVI = (NIR - Red) / (NIR + Red)."""
        state = _make_state(nir_band=np.array([0.50]), red_band=np.array([0.10]))
        result = calculate_ndvi_fractional_vegetation(state)
        expected_ndvi = (0.50 - 0.10) / (0.50 + 0.10)  # 0.6667
        # P_v = ((0.6667 - (-0.2)) / (0.8 - (-0.2)))² = (0.8667 / 1.0)² = 0.7511
        expected_pv = ((expected_ndvi - (-0.2)) / (0.8 - (-0.2))) ** 2
        assert _val(result.fractional_vegetation) == pytest.approx(expected_pv, rel=1e-4)

    def test_dense_vegetation_high_pv(self):
        """High NIR, low Red (dense vegetation) should give high P_v."""
        state = _make_state(nir_band=np.array([0.60]), red_band=np.array([0.05]))
        result = calculate_ndvi_fractional_vegetation(state)
        assert _val(result.fractional_vegetation) > 0.5

    def test_bare_soil_low_pv(self):
        """Similar NIR and Red (bare soil) should give low P_v."""
        state = _make_state(nir_band=np.array([0.20]), red_band=np.array([0.18]))
        result = calculate_ndvi_fractional_vegetation(state)
        assert _val(result.fractional_vegetation) < 0.1

    def test_water_negative_ndvi(self):
        """Water has negative NDVI → low P_v."""
        state = _make_state(nir_band=np.array([0.05]), red_band=np.array([0.10]))
        result = calculate_ndvi_fractional_vegetation(state)
        # NDVI = (0.05 - 0.10) / (0.05 + 0.10) = -0.333
        # P_v = ((-0.333 - (-0.2)) / (0.8 - (-0.2)))² = (-0.133 / 1.0)² = 0.0177
        assert 0.0 <= _val(result.fractional_vegetation) <= 0.1

    def test_output_bounded(self):
        """P_v should always be between 0.0 and 1.0."""
        state = _make_state(nir_band=np.array([0.80]), red_band=np.array([0.02]))
        result = calculate_ndvi_fractional_vegetation(state)
        assert 0.0 <= _val(result.fractional_vegetation) <= 1.0

    def test_zero_bands(self):
        """Both bands zero should give NDVI = 0, P_v depends on range."""
        state = _make_state(nir_band=np.array([0.0]), red_band=np.array([0.0]))
        result = calculate_ndvi_fractional_vegetation(state)
        # NDVI = 0, P_v = ((0 - (-0.2)) / (0.8 - (-0.2)))² = 0.04
        expected = ((0.0 - (-0.2)) / (0.8 - (-0.2))) ** 2
        assert _val(result.fractional_vegetation) == pytest.approx(expected, rel=1e-4)

    def test_custom_ndvi_range(self):
        """Custom NDVI min/max should affect the P_v calculation."""
        state_default = _make_state(nir_band=np.array([0.50]), red_band=np.array([0.10]))
        state_narrow = _make_state(
            nir_band=np.array([0.50]), red_band=np.array([0.10]),
            ndvi_min=np.array([0.0]), ndvi_max=np.array([0.5]),
        )
        r_default = calculate_ndvi_fractional_vegetation(state_default)
        r_narrow = calculate_ndvi_fractional_vegetation(state_narrow)
        # Narrower range → higher P_v for same NDVI
        assert _val(r_narrow.fractional_vegetation) > _val(r_default.fractional_vegetation)

    def test_vectorized_grid_input(self):
        """Should handle multi-pixel grid arrays."""
        state = CityState(
            solar_radiation=np.array([900.0, 950.0, 800.0]),
            degradation_factor=np.array([0.0, 0.5, 0.9]),
            lst_k=np.array([312.0, 315.0, 318.0]),
            lai=np.array([1.0, 1.0, 1.0]),
            delta=np.array([0.2, 0.25, 0.3]),
            net_radiation=np.array([500.0, 600.0, 400.0]),
            ground_heat_flux=np.array([150.0, 200.0, 250.0]),
            vpd=np.array([2.0, 3.0, 4.0]),
            aerodynamic_resistance=np.array([40.0, 50.0, 60.0]),
            nir_band=np.array([0.60, 0.30, 0.10]),
            red_band=np.array([0.05, 0.15, 0.12]),
            ndvi_min=np.array([-0.2]),
            ndvi_max=np.array([0.8]),
        )
        result = calculate_ndvi_fractional_vegetation(state)
        assert result.fractional_vegetation.shape == (3,)
        assert np.all(np.isfinite(result.fractional_vegetation))
        assert np.all(result.fractional_vegetation >= 0.0)
        assert np.all(result.fractional_vegetation <= 1.0)
