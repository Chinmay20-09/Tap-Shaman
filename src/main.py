"""Tap-Shaman Physics Engine — Single Entry Point.

Usage:
    from src.main import analyze_city, analyze_grid, list_cities

    # Get full city results
    result = analyze_city("Mumbai")

    # Get results for a single grid
    grid = analyze_grid("Mumbai", "MUM-001")

    # List available cities
    cities = list_cities()

    # Or use the engine directly for advanced control
    from src.main import engine
    result = engine.analyze_city("Thane")
"""

from src.data.contract import CityData, CityResult, GridData, GridResult
from src.data.mock_provider import MockProvider
from src.data.provider import DataProvider
from src.physics_engine import PhysicsEngine

# Default engine — swap provider here when backend is ready
provider = MockProvider()
engine = PhysicsEngine(provider)


def analyze_city(city: str) -> CityResult:
    """Run physics analysis for an entire city.

    Args:
        city: City name (e.g. "Mumbai", "Thane").

    Returns:
        CityResult with per-grid results and city-level aggregates.

    Example:
        result = analyze_city("Mumbai")
        print(result.average_heat_score)
        for grid in result.grids:
            print(grid.grid_id, grid.heat_score)
    """
    return engine.analyze_city(city)


def analyze_grid(city: str, grid_id: str) -> GridResult:
    """Run physics analysis for a single grid cell.

    Args:
        city: City name.
        grid_id: Grid identifier (e.g. "MUM-001").

    Returns:
        GridResult for the specified grid.

    Raises:
        KeyError: If the city or grid_id is not found.

    Example:
        grid = analyze_grid("Mumbai", "MUM-003")
        print(f"Albedo: {grid.albedo}, Heat: {grid.heat_score}")
    """
    result = engine.analyze_city(city)
    for g in result.grids:
        if g.grid_id == grid_id:
            return g
    raise KeyError(
        f"Grid '{grid_id}' not found in {city}. "
        f"Available: {[g.grid_id for g in result.grids]}"
    )


def list_cities() -> list[str]:
    """List all cities available from the current data provider.

    Returns:
        List of city names.

    Example:
        for city in list_cities():
            result = analyze_city(city)
            print(f"{city}: {result.hotspot_count} hotspots")
    """
    cities = []
    for name in ["Mumbai", "Thane"]:
        try:
            provider.get_city_data(name)
            cities.append(name)
        except KeyError:
            pass
    return cities


def set_provider(new_provider: DataProvider) -> None:
    """Swap the data provider at runtime.

    Call this to switch from MockProvider to a real backend.

    Example:
        from src.main import set_provider, analyze_city
        from my_backend import DatabaseProvider

        set_provider(DatabaseProvider(conn))
        result = analyze_city("Mumbai")
    """
    global provider, engine
    provider = new_provider
    engine = PhysicsEngine(provider)


# Allow running directly: python -m src.main
if __name__ == "__main__":
    print("=" * 60)
    print("  Tap-Shaman Physics Engine")
    print("=" * 60)

    for city in list_cities():
        print(f"\n--- {city} ---")
        result = analyze_city(city)
        print(f"  Grids: {len(result.grids)}")
        print(f"  Avg Heat Score: {result.average_heat_score}")
        print(f"  Avg Surface Temp: {result.average_surface_temperature_k} K")
        print(f"  Hotspots: {result.hotspot_count}")
        for g in result.grids:
            tag = "[!]" if g.hotspot else "[ok]"
            print(
                f"    {tag} {g.grid_id}: heat={g.heat_score}, "
                f"T={g.surface_temperature_k}K, "
                f"albedo={g.albedo}, LE={g.latent_heat_flux}"
            )

    print("\n" + "=" * 60)
    print("  Done.")
