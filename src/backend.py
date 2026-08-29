"""Tap-Shaman Physics Engine — HTTP Backend (FastAPI).

A single-file REST API that wraps the physics engine so any frontend
(React, Next.js, Streamlit, mobile app) can call it over HTTP.

Run:
    uvicorn src.backend:app --reload --port 8000

Or directly:
    python src/backend.py

Endpoints:
    GET  /                          → API info & available cities
    GET  /cities                    → List available cities
    GET  /cities/{city}             → Full city analysis (all grids)
    GET  /cities/{city}/grids/{id}  → Single grid analysis
    POST /cities/{city}/custom      → Run physics on custom grid data
    GET  /health                    → Health check
    GET  /docs                      → Auto-generated Swagger UI
"""

from __future__ import annotations

import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.data.contract import CityData, CityResult, GridData, GridResult
from src.data.mock_provider import MockProvider
from src.data.provider import DataProvider
from src.physics_engine import PhysicsEngine

# ---------------------------------------------------------------------------
# Provider / Engine setup
# ---------------------------------------------------------------------------

_provider: DataProvider = MockProvider()
_engine: PhysicsEngine = PhysicsEngine(_provider)

_start_time: float = 0.0


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Track uptime."""
    global _start_time
    _start_time = time.time()
    yield


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Tap-Shaman Physics Engine API",
    description=(
        "REST API for the Tap-Shaman urban heat physics engine. "
        "Supply city grid data and get back heat scores, albedo, "
        "latent heat flux, and hotspot classifications."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Wide-open CORS — tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _grid_result_to_dict(r: GridResult) -> dict[str, Any]:
    """Serialize a GridResult to a JSON-friendly dict."""
    return {
        "grid_id": r.grid_id,
        "latitude": r.latitude,
        "longitude": r.longitude,
        "heat_score": r.heat_score,
        "surface_temperature_k": r.surface_temperature_k,
        "albedo": r.albedo,
        "absorbed_radiation": r.absorbed_radiation,
        "latent_heat_flux": r.latent_heat_flux,
        "hotspot": r.hotspot,
    }


def _city_result_to_dict(r: CityResult) -> dict[str, Any]:
    """Serialize a CityResult to a JSON-friendly dict."""
    return {
        "city": r.city,
        "average_heat_score": r.average_heat_score,
        "average_surface_temperature_k": r.average_surface_temperature_k,
        "hotspot_count": r.hotspot_count,
        "grid_count": len(r.grids),
        "grids": [_grid_result_to_dict(g) for g in r.grids],
    }


def _grid_data_from_dict(d: dict[str, Any]) -> GridData:
    """Build a GridData from a JSON dict with sensible defaults."""
    return GridData(
        grid_id=d.get("grid_id", "CUSTOM-001"),
        latitude=d["latitude"],
        longitude=d["longitude"],
        area_m2=d.get("area_m2", 10000),
        lst_k=d["lst_k"],
        solar_radiation=d.get("solar_radiation", 950),
        net_radiation=d.get("net_radiation", 650),
        ground_heat_flux=d.get("ground_heat_flux", 250),
        humidity=d.get("humidity", 0.5),
        air_temperature_k=d.get("air_temperature_k", 308),
        wind_speed=d.get("wind_speed", 3.5),
        wind_direction=d.get("wind_direction", 225),
        vpd=d.get("vpd", 3.0),
        delta=d.get("delta", 0.25),
        aerodynamic_resistance=d.get("aerodynamic_resistance", 50),
        ndvi=d.get("ndvi", 0.1),
        lai=d.get("lai", 0.5),
        tree_cover=d.get("tree_cover", 0.1),
        building_density=d.get("building_density", 0.6),
        road_density=d.get("road_density", 0.5),
        population_density=d.get("population_density", 20000),
        elevation=d.get("elevation", 10),
        slope=d.get("slope", 1.0),
        sky_view_factor=d.get("sky_view_factor", 0.5),
        albedo=d.get("albedo", 0.2),
        distance_to_water=d.get("distance_to_water", 1000),
        degradation_factor=d.get("degradation_factor", 0.5),
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", tags=["info"])
def root() -> dict[str, Any]:
    """API info & available cities."""
    return {
        "name": "Tap-Shaman Physics Engine",
        "version": "1.0.0",
        "status": "running",
        "available_cities": _list_city_keys(),
        "docs": "/docs",
    }


@app.get("/health", tags=["info"])
def health() -> dict[str, Any]:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "uptime_seconds": round(time.time() - _start_time, 1),
        "cities_available": len(_list_city_keys()),
    }


@app.get("/cities", tags=["cities"])
def list_cities() -> dict[str, Any]:
    """List all cities available from the current data provider."""
    return {
        "cities": [
            {"name": c.title(), "key": c}
            for c in _list_city_keys()
        ]
    }


@app.get("/cities/{city}", tags=["cities"])
def get_city(city: str) -> dict[str, Any]:
    """Run the full physics pipeline for a city and return all grid results."""
    try:
        result = _engine.analyze_city(city)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"City '{city}' not found")
    return _city_result_to_dict(result)


@app.get("/cities/{city}/grids/{grid_id}", tags=["grids"])
def get_grid(city: str, grid_id: str) -> dict[str, Any]:
    """Run physics analysis for a single grid cell."""
    try:
        result = _engine.analyze_city(city)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"City '{city}' not found")

    for g in result.grids:
        if g.grid_id == grid_id:
            return _grid_result_to_dict(g)

    available = [g.grid_id for g in result.grids]
    raise HTTPException(
        status_code=404,
        detail=f"Grid '{grid_id}' not found in {city}. Available: {available}",
    )


@app.post("/cities/{city}/custom", tags=["grids"])
def run_custom_grid(city: str, grid: dict[str, Any]) -> dict[str, Any]:
    """Run physics on a custom grid payload without needing a database.

    Send a JSON body with at minimum: latitude, longitude, lst_k.
    All other fields have sensible defaults.
    """
    try:
        grid_data = _grid_data_from_dict(grid)
    except (KeyError, TypeError) as e:
        raise HTTPException(status_code=422, detail=f"Invalid grid data: {e}")

    # Run physics on the single grid
    from src.physics.state import CityState
    from src.physics.registry import run_equations
    import numpy as np

    state = CityState(
        solar_radiation=np.array([grid_data.solar_radiation]),
        degradation_factor=np.array([grid_data.degradation_factor]),
        lst_k=np.array([grid_data.lst_k]),
        lai=np.array([grid_data.lai]),
        delta=np.array([grid_data.delta]),
        net_radiation=np.array([grid_data.net_radiation]),
        ground_heat_flux=np.array([grid_data.ground_heat_flux]),
        vpd=np.array([grid_data.vpd]),
        aerodynamic_resistance=np.array([grid_data.aerodynamic_resistance]),
        svf=np.array([grid_data.sky_view_factor]),
    )
    state = run_equations(state)

    albedo = float(state.effective_albedo[0])
    absorbed = float(state.absorbed_shortwave[0])
    latent = float(state.latent_heat_flux) if not hasattr(state.latent_heat_flux, '__getitem__') else float(state.latent_heat_flux[0])

    temp = grid_data.lst_k
    heat_score = max(0.0, min(1.0, (temp - 300.0) / 25.0))
    hotspot = temp > 315.0 or heat_score > 0.6

    return {
        "grid_id": grid_data.grid_id,
        "latitude": grid_data.latitude,
        "longitude": grid_data.longitude,
        "heat_score": round(heat_score, 4),
        "surface_temperature_k": grid_data.lst_k,
        "albedo": round(albedo, 4),
        "absorbed_radiation": round(absorbed, 2),
        "latent_heat_flux": round(latent, 2),
        "hotspot": hotspot,
    }


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _list_city_keys() -> list[str]:
    """Discover available cities from the provider."""
    cities: list[str] = []
    # MockProvider hardcodes these; a real provider would list from DB
    for name in ["Mumbai", "Thane", "mumbai", "thane"]:
        try:
            _provider.get_city_data(name)
            key = name.lower()
            if key not in cities:
                cities.append(key)
        except KeyError:
            pass
    return cities


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("  Tap-Shaman Physics Engine — Backend API")
    print("  http://localhost:8000/docs  → Swagger UI")
    print("=" * 60)
    uvicorn.run("src.backend:app", host="0.0.0.0", port=8000, reload=True)
