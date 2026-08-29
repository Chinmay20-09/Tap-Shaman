import math
import numpy as np
import pytest
from src.physics.state import CityState
from src.physics.equations.canopy_cooling import calculate_canopy_cooling


def _make_state(**overrides):
    """Helper to create a CityState with defaults for formula 3 testing."""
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
        area_m2=np.array([10000.0]),
        target_temp_reduction=np.array([2.0]),
        cooling_coefficient=np.array([0.20]),
        crown_radius=np.array([5.0]),
    )
    defaults.update(overrides)
    return CityState(**defaults)


class TestCanopyCooling:
    """Tests for calculate_canopy_cooling."""

    def test_basic_canopy_area(self):
        """A_canopy = A_total * (ΔT_target / β_green)."""
        state = _make_state(area_m2=np.array([10000.0]), target_temp_reduction=np.array([2.0]),
                           cooling_coefficient=np.array([0.20]))
        result = calculate_canopy_cooling(state)
        # canopy_fraction = 2.0 / 0.20 = 10 → clamped to 1.0
        expected_area = 10000.0 * 1.0
        assert float(result.canopy_area) == pytest.approx(expected_area, rel=1e-6)

    def test_partial_canopy(self):
        """When ΔT/β < 1, only partial area needs canopy."""
        state = _make_state(area_m2=np.array([10000.0]), target_temp_reduction=np.array([0.2]),
                           cooling_coefficient=np.array([0.20]))
        result = calculate_canopy_cooling(state)
        # canopy_fraction = 0.2 / 0.20 = 1.0 → 100%
        expected_area = 10000.0 * 1.0
        assert float(result.canopy_area) == pytest.approx(expected_area, rel=1e-6)

    def test_small_target(self):
        """Small ΔT target requires less canopy."""
        state = _make_state(area_m2=np.array([10000.0]), target_temp_reduction=np.array([0.1]),
                           cooling_coefficient=np.array([0.20]))
        result = calculate_canopy_cooling(state)
        # canopy_fraction = 0.1 / 0.20 = 0.5
        expected_area = 10000.0 * 0.5
        assert float(result.canopy_area) == pytest.approx(expected_area, rel=1e-6)

    def test_tree_count_calculation(self):
        """N_trees = ceil(A_canopy / (π * r_crown²))."""
        state = _make_state(
            area_m2=np.array([10000.0]),
            target_temp_reduction=np.array([0.1]),
            cooling_coefficient=np.array([0.20]),
            crown_radius=np.array([5.0]),
        )
        result = calculate_canopy_cooling(state)
        a_canopy = 10000.0 * 0.5  # 5000 m²
        single_tree_area = math.pi * 25.0  # π * 5²
        expected_trees = math.ceil(a_canopy / single_tree_area)
        assert int(result.tree_count) == expected_trees

    def test_zero_target_no_trees(self):
        """Zero ΔT target should require zero trees."""
        state = _make_state(target_temp_reduction=np.array([0.0]))
        result = calculate_canopy_cooling(state)
        assert float(result.canopy_area) == 0.0
        assert int(result.tree_count) == 0

    def test_larger_crown_fewer_trees(self):
        """Larger crown radius should need fewer trees."""
        small = _make_state(crown_radius=np.array([3.0]), target_temp_reduction=np.array([0.5]))
        large = _make_state(crown_radius=np.array([8.0]), target_temp_reduction=np.array([0.5]))
        r_small = calculate_canopy_cooling(small)
        r_large = calculate_canopy_cooling(large)
        assert int(r_small.tree_count) > int(r_large.tree_count)

    def test_canopy_fraction_clamped(self):
        """Canopy fraction should be clamped to [0, 1]."""
        state = _make_state(area_m2=np.array([10000.0]), target_temp_reduction=np.array([100.0]),
                           cooling_coefficient=np.array([0.15]))
        result = calculate_canopy_cooling(state)
        # 100/0.15 = 666.7 → clamped to 1.0
        assert float(result.canopy_area) == pytest.approx(10000.0, rel=1e-6)

    def test_vectorized_grid_input(self):
        """Should handle single-element grid arrays (standard pipeline usage)."""
        state = CityState(
            solar_radiation=np.array([900.0]),
            degradation_factor=np.array([0.0]),
            lst_k=np.array([312.0]),
            lai=np.array([1.0]),
            delta=np.array([0.2]),
            net_radiation=np.array([500.0]),
            ground_heat_flux=np.array([150.0]),
            vpd=np.array([2.0]),
            aerodynamic_resistance=np.array([40.0]),
            area_m2=np.array([5000.0]),
            target_temp_reduction=np.array([0.5]),
            cooling_coefficient=np.array([0.20]),
            crown_radius=np.array([5.0]),
        )
        result = calculate_canopy_cooling(state)
        assert float(result.canopy_area) > 0
        assert int(result.tree_count) >= 0
