"""Physics equation registry.

Equations are registered here so PhysicsEngine can run them dynamically
without hardcoding. New equations (coastal_wind, sky_view_factor, etc.)
can be added without modifying PhysicsEngine.
"""

from typing import Callable
from src.physics.state import CityState

# Registry: name -> equation function
_equations: dict[str, Callable[[CityState], CityState]] = {}


def register_equation(name: str, func: Callable[[CityState], CityState]) -> None:
    """Register a physics equation by name.

    Args:
        name: Unique identifier (e.g. "surface_albedo").
        func: Callable that takes CityState and returns CityState.
    """
    _equations[name] = func


def get_equations() -> dict[str, Callable[[CityState], CityState]]:
    """Return a copy of all registered equations."""
    return dict(_equations)


def run_equations(state: CityState) -> CityState:
    """Run all registered equations in order on the given state."""
    for name, equation in _equations.items():
        state = equation(state)
    return state


# --- Register built-in equations ---
from src.physics.equations.surface_albedo import calculate_surface_albedo  # noqa: E402
from src.physics.equations.evapotranspiration import calculate_latent_heat  # noqa: E402
from src.physics.equations.temperature_reduction_albedo import calculate_temperature_reduction_albedo  # noqa: E402
from src.physics.equations.evapotranspiration_cooling import calculate_evapotranspiration_cooling  # noqa: E402
from src.physics.equations.canopy_cooling import calculate_canopy_cooling  # noqa: E402
from src.physics.equations.sky_view_factor import calculate_sky_view_factor  # noqa: E402
from src.physics.equations.ndvi_fractional_vegetation import calculate_ndvi_fractional_vegetation  # noqa: E402

register_equation("surface_albedo", calculate_surface_albedo)
register_equation("evapotranspiration", calculate_latent_heat)
register_equation("temperature_reduction_albedo", calculate_temperature_reduction_albedo)
register_equation("evapotranspiration_cooling", calculate_evapotranspiration_cooling)
register_equation("canopy_cooling", calculate_canopy_cooling)
register_equation("sky_view_factor", calculate_sky_view_factor)
register_equation("ndvi_fractional_vegetation", calculate_ndvi_fractional_vegetation)
