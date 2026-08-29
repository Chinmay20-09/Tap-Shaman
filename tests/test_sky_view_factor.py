import numpy as np
import pytest
from src.physics.state import CityState
from src.physics.equations.sky_view_factor import calculate_sky_view_factor


def _make_state(**overrides):
    """Helper to create a CityState with defaults for formula 4 testing."""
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
        building_elevation_angles=[],
        azimuthal_segments=[],
    )
    defaults.update(overrides)
    return CityState(**defaults)


class TestSkyViewFactor:
    """Tests for calculate_sky_view_factor."""

    def test_fallback_to_input_svf(self):
        """When no building geometry, svf_computed equals input svf."""
        state = _make_state(svf=np.array([0.7]))
        result = calculate_sky_view_factor(state)
        assert float(result.svf_computed) == pytest.approx(0.7, abs=1e-6)

    def test_open_sky_high_svf(self):
        """No buildings → SVF should be 1.0."""
        state = _make_state(svf=np.array([1.0]))
        result = calculate_sky_view_factor(state)
        assert float(result.svf_computed) == pytest.approx(1.0, abs=1e-6)

    def test_with_building_geometry(self):
        """With building angles, SVF should be less than 1.0."""
        # 4 buildings at 45° elevation, each covering π/4 azimuth
        state = _make_state(
            building_elevation_angles=[np.pi/4, np.pi/4, np.pi/4, np.pi/4],
            azimuthal_segments=[np.pi/2, np.pi/2, np.pi/2, np.pi/2],
        )
        result = calculate_sky_view_factor(state)
        # obstruction = Σ sin²(π/4) * (π/2) / (2π)
        # = 4 * (0.5) * (π/2) / (2π) = 4 * 0.5 * 0.25 = 0.5
        # SVF = 1 - 0.5 = 0.5
        assert float(result.svf_computed) == pytest.approx(0.5, abs=1e-6)

    def test_tall_buildings_low_svf(self):
        """Tall buildings (high elevation angles) should lower SVF."""
        state = _make_state(
            building_elevation_angles=[np.pi/3, np.pi/3],  # 60° each
            azimuthal_segments=[np.pi, np.pi],              # full circle
        )
        result = calculate_sky_view_factor(state)
        # obstruction = 2 * sin²(60°) * π / (2π) = 2 * 0.75 * 0.5 = 0.75
        # SVF = 1 - 0.75 = 0.25
        assert float(result.svf_computed) == pytest.approx(0.25, abs=1e-6)

    def test_no_buildings_full_sky(self):
        """Empty building list should give full sky (SVF = input svf)."""
        state = _make_state(
            svf=np.array([1.0]),
            building_elevation_angles=[],
            azimuthal_segments=[],
        )
        result = calculate_sky_view_factor(state)
        assert float(result.svf_computed) == 1.0

    def test_output_bounded(self):
        """SVF should always be between 0.0 and 1.0."""
        state = _make_state(
            building_elevation_angles=[np.pi/2, np.pi/2, np.pi/2],
            azimuthal_segments=[2*np.pi, 2*np.pi, 2*np.pi],
        )
        result = calculate_sky_view_factor(state)
        assert 0.0 <= float(result.svf_computed) <= 1.0

    def test_mixed_angles(self):
        """Test with different elevation angles for each building."""
        thetas = [np.pi/6, np.pi/4, np.pi/3]  # 30°, 45°, 60°
        d_phis = [np.pi/3, np.pi/3, np.pi/3]
        state = _make_state(
            building_elevation_angles=thetas,
            azimuthal_segments=d_phis,
        )
        result = calculate_sky_view_factor(state)
        # Manual: sin²(30°)*π/3 + sin²(45°)*π/3 + sin²(60°)*π/3
        # = (0.25 + 0.5 + 0.75) * π/3 = 1.5 * π/3 = π/2
        # obstruction = (π/2) / (2π) = 0.25
        # SVF = 1 - 0.25 = 0.75
        assert float(result.svf_computed) == pytest.approx(0.75, abs=1e-6)
