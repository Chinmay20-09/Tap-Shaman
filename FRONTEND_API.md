# 🚀 Tap-Shaman — Frontend API Reference

> **Base URL:** `http://localhost:8000`  
> **Interactive Docs:** `http://localhost:8000/docs` (Swagger UI)  
> **OpenAPI Schema:** `http://localhost:8000/openapi.json`

---

## Quick Start

```bash
# Start the backend
cd /path/to/tap-shaman
pip install fastapi uvicorn
uvicorn src.backend:app --reload --port 8000

# Verify it works
curl http://localhost:8000/health
```

---

## Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API info & available cities |
| `GET` | `/health` | Health check |
| `GET` | `/cities` | List all available cities |
| `GET` | `/cities/{city}` | Full city analysis (all grids) |
| `GET` | `/cities/{city}/grids/{grid_id}` | Single grid analysis |
| `POST` | `/cities/{city}/custom` | Run physics on custom grid data |

---

## 1. API Info — `GET /`

Returns API metadata and the list of available cities.

**Response:**
```json
{
  "name": "Tap-Shaman Physics Engine",
  "version": "1.0.0",
  "status": "running",
  "available_cities": ["mumbai", "thane"],
  "docs": "/docs"
}
```

---

## 2. Health Check — `GET /health`

Use this for monitoring / liveness probes.

**Response:**
```json
{
  "status": "healthy",
  "uptime_seconds": 42.3,
  "cities_available": 2
}
```

---

## 3. List Cities — `GET /cities`

Returns all cities the engine can analyze.

**Response:**
```json
{
  "cities": [
    { "name": "Mumbai", "key": "mumbai" },
    { "name": "Thane", "key": "thane" }
  ]
}
```

---

## 4. City Analysis — `GET /cities/{city}`

Runs the full physics pipeline for every grid in the city. Returns aggregated metrics plus per-grid details.

**Path Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `city` | string | City name (e.g. `"mumbai"`, `"thane"`) — case-insensitive |

**Response:**
```json
{
  "city": "Mumbai",
  "average_heat_score": 0.566,
  "average_surface_temperature_k": 314.75,
  "hotspot_count": 3,
  "grid_count": 5,
  "grids": [
    {
      "grid_id": "MUM-001",
      "latitude": 19.076,
      "longitude": 72.8777,
      "heat_score": 0.726,
      "surface_temperature_k": 318.15,
      "albedo": 0.2514,
      "absorbed_radiation": 711.48,
      "latent_heat_flux": 187.3,
      "hotspot": true,
      "delta_t_albedo": 8.57,
      "delta_t_et": 0.0015,
      "canopy_area": 10000.0,
      "tree_count": 128,
      "svf_computed": 0.30,
      "fractional_vegetation": 0.0049
    },
    ...
  ]
}
```

**Error (city not found):**
```json
{ "detail": "City 'delhi' not found" }
```

---

## 5. Single Grid — `GET /cities/{city}/grids/{grid_id}`

Run physics for one specific grid cell.

**Path Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `city` | string | City name |
| `grid_id` | string | Grid ID (e.g. `"MUM-001"`, `"THA-003"`) |

**Response:**
```json
{
  "grid_id": "MUM-001",
  "latitude": 19.076,
  "longitude": 72.8777,
  "heat_score": 0.726,
  "surface_temperature_k": 318.15,
  "albedo": 0.2514,
  "absorbed_radiation": 711.48,
  "latent_heat_flux": 187.3,
  "hotspot": true,
  "delta_t_albedo": 8.57,
  "delta_t_et": 0.0015,
  "canopy_area": 10000.0,
  "tree_count": 128,
  "svf_computed": 0.30,
  "fractional_vegetation": 0.0049
}
```

**Error (grid not found):**
```json
{ "detail": "Grid 'MUM-999' not found in Mumbai. Available: ['MUM-001', ...]" }
```

---

## 6. Custom Grid — `POST /cities/{city}/custom`

Run physics on arbitrary grid data without needing the database. Useful for:
- User-drawn polygons on the map
- "What-if" simulations
- Third-party data sources

**Path Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `city` | string | City name (used for context; not a DB lookup) |

**Request Body (JSON):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `latitude` | number | ✅ | — | WGS84 latitude |
| `longitude` | number | ✅ | — | WGS84 longitude |
| `lst_k` | number | ✅ | — | Land Surface Temperature (Kelvin) |
| `grid_id` | string | ❌ | `"CUSTOM-001"` | Your own identifier |
| `area_m2` | number | ❌ | `10000` | Grid area (m²) |
| `solar_radiation` | number | ❌ | `950` | W/m² |
| `net_radiation` | number | ❌ | `650` | W/m² |
| `ground_heat_flux` | number | ❌ | `250` | W/m² |
| `humidity` | number | ❌ | `0.5` | Relative humidity (0–1) |
| `air_temperature_k` | number | ❌ | `308` | Air temp (K) |
| `wind_speed` | number | ❌ | `3.5` | m/s |
| `wind_direction` | number | ❌ | `225` | Degrees (0–360) |
| `vpd` | number | ❌ | `3.0` | Vapor pressure deficit (kPa) |
| `delta` | number | ❌ | `0.25` | Saturation VPD slope (kPa/K) |
| `aerodynamic_resistance` | number | ❌ | `50` | s/m |
| `ndvi` | number | ❌ | `0.1` | NDVI (-1 to 1) |
| `lai` | number | ❌ | `0.5` | Leaf Area Index |
| `tree_cover` | number | ❌ | `0.1` | Tree cover fraction (0–1) |
| `building_density` | number | ❌ | `0.6` | Building density (0–1) |
| `road_density` | number | ❌ | `0.5` | Road density (0–1) |
| `population_density` | number | ❌ | `20000` | People per km² |
| `elevation` | number | ❌ | `10` | Meters |
| `slope` | number | ❌ | `1.0` | Degrees |
| `sky_view_factor` | number | ❌ | `0.5` | Sky View Factor (0–1) |
| `albedo` | number | ❌ | `0.2` | Measured albedo (0–1) |
| `distance_to_water` | number | ❌ | `1000` | Meters |
| `degradation_factor` | number | ❌ | `0.5` | Material age (0=new, 1=old) |
| **Formula 1 — Albedo Cooling** | | | | |
| `target_albedo` | number | ❌ | `0.7` | Target albedo for cool surfaces (0–1) |
| `cloud_fraction` | number | ❌ | `0.0` | Cloud cover fraction (0–1) |
| **Formula 2 — Evapotranspiration Cooling** | | | | |
| `mixing_layer_height` | number | ❌ | `1000` | Mixing layer height za (m) |
| `exposure_timeframe` | number | ❌ | `3600` | Exposure time Δt (seconds) |
| **Formula 3 — Canopy & Tree Count** | | | | |
| `target_temp_reduction` | number | ❌ | `2.0` | Desired cooling ΔT (°C) |
| `cooling_coefficient` | number | ❌ | `0.20` | Green space cooling rate (°C per 1% canopy) |
| `crown_radius` | number | ❌ | `5.0` | Avg tree canopy radius (m) |
| **Formula 5 — NDVI Vegetation** | | | | |
| `nir_band` | number | ❌ | `0.5` | Near-infrared reflectance (0–1) |
| `red_band` | number | ❌ | `0.1` | Red band reflectance (0–1) |
| `ndvi_min` | number | ❌ | `-0.2` | NDVI minimum for study area |
| `ndvi_max` | number | ❌ | `0.8` | NDVI maximum for study area |

**Example Request (basic):**
```bash
curl -X POST http://localhost:8000/cities/mumbai/custom \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 19.08,
    "longitude": 72.88,
    "lst_k": 315,
    "albedo": 0.22,
    "lai": 1.5,
    "building_density": 0.7,
    "sky_view_factor": 0.5
  }'
```

**Example Request (with mitigation parameters):**
```bash
curl -X POST http://localhost:8000/cities/mumbai/custom \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 19.08,
    "longitude": 72.88,
    "lst_k": 315,
    "albedo": 0.22,
    "lai": 1.5,
    "sky_view_factor": 0.5,
    "target_albedo": 0.7,
    "cloud_fraction": 0.1,
    "mixing_layer_height": 800,
    "exposure_timeframe": 3600,
    "target_temp_reduction": 3.0,
    "cooling_coefficient": 0.20,
    "crown_radius": 6.0,
    "nir_band": 0.55,
    "red_band": 0.08
  }'
```

**Response:**
```json
{
  "grid_id": "CUSTOM-001",
  "latitude": 19.08,
  "longitude": 72.88,
  "heat_score": 0.6,
  "surface_temperature_k": 315,
  "albedo": 0.2631,
  "absorbed_radiation": 700.45,
  "latent_heat_flux": 142.8,
  "hotspot": true,
  "delta_t_albedo": 8.57,
  "delta_t_et": 0.0012,
  "canopy_area": 10000.0,
  "tree_count": 128,
  "svf_computed": 0.50,
  "fractional_vegetation": 0.09
}
```

---

## Response Field Reference

### Core Outputs
| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `heat_score` | float | `0.0 – 1.0` | Heat risk score. 0 = safe, 1 = extreme |
| `surface_temperature_k` | float | ~250–350 | Land Surface Temperature (Kelvin) |
| `albedo` | float | `0.05 – 0.85` | Effective surface albedo after physics |
| `absorbed_radiation` | float | W/m² | Shortwave radiation absorbed by surface |
| `latent_heat_flux` | float | W/m² | Cooling from evapotranspiration |
| `hotspot` | bool | `true/false` | `true` if temp > 315K or heat_score > 0.6 |

### Mitigation Recommendation Outputs
| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `delta_t_albedo` | float | `-10.0 – 10.0` | Surface temp reduction from cool surfaces (°C). Positive = cooling |
| `delta_t_et` | float | `0.0 – 5.0` | Air temp reduction from evapotranspiration (°C) |
| `canopy_area` | float | ≥ 0 | Required canopy coverage area (m²) to achieve target cooling |
| `tree_count` | int | ≥ 0 | Number of trees needed (ceiling of canopy_area / single tree area) |
| `svf_computed` | float | `0.0 – 1.0` | Sky View Factor from building geometry. 1.0 = open sky |
| `fractional_vegetation` | float | `0.0 – 1.0` | Fractional vegetation cover P_v from NDVI remote sensing |

---

## Available Grid IDs

### Mumbai
| Grid ID | Zone Type |
|---------|-----------|
| `MUM-001` | Dense concrete urban |
| `MUM-002` | Urban park |
| `MUM-003` | Green roof / vegetation |
| `MUM-004` | Slum / informal settlement |
| `MUM-005` | Business district |

### Thane
| Grid ID | Zone Type |
|---------|-----------|
| `THA-001` | Wagle Estate (industrial) |
| `THA-002` | Upvan periphery (green) |
| `THA-003` | Thane West (dense urban) |
| `THA-004` | Ghodbunder (developing) |
| `THA-005` | Naupada (mixed urban) |

---

## Frontend Integration Guide

### React / Next.js Example

```typescript
const API_BASE = "http://localhost:8000";

// Fetch full city analysis
const res = await fetch(`${API_BASE}/cities/mumbai`);
const data = await res.json();

// data.grids is an array of grid results
data.grids.forEach(grid => {
  console.log(
    grid.grid_id,
    grid.heat_score,
    grid.hotspot,
    // Mitigation recommendations:
    `Albedo cooling: ${grid.delta_t_albedo}°C`,
    `ET cooling: ${grid.delta_t_et}°C`,
    `Trees needed: ${grid.tree_count}`,
  );
});

// Run a custom "what-if" simulation with mitigation parameters
const custom = await fetch(`${API_BASE}/cities/mumbai/custom`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    latitude: 19.08,
    longitude: 72.88,
    lst_k: 310,
    lai: 2.0,
    sky_view_factor: 0.7,
    // Mitigation parameters:
    target_albedo: 0.7,
    cloud_fraction: 0.1,
    mixing_layer_height: 800,
    target_temp_reduction: 3.0,
    crown_radius: 6.0,
    nir_band: 0.55,
    red_band: 0.08,
  }),
});
const result = await custom.json();
// result.tree_count → number of trees needed
// result.delta_t_albedo → cooling from cool roof/pavement
```

### Python Example

```python
import requests

API = "http://localhost:8000"

# City analysis
r = requests.get(f"{API}/cities/mumbai")
for grid in r.json()["grids"]:
    print(
        f"{grid['grid_id']}: heat={grid['heat_score']}, hotspot={grid['hotspot']}, "
        f"albedo_cool={grid['delta_t_albedo']}°C, "
        f"et_cool={grid['delta_t_et']}°C, "
        f"trees={grid['tree_count']}"
    )

# Custom grid with mitigation parameters
r = requests.post(f"{API}/cities/mumbai/custom", json={
    "latitude": 19.08, "longitude": 72.88,
    "lst_k": 312, "albedo": 0.25,
    "target_albedo": 0.7, "cloud_fraction": 0.1,
    "target_temp_reduction": 3.0, "crown_radius": 6.0,
})
result = r.json()
print(f"Trees needed: {result['tree_count']}")
print(f"Canopy area: {result['canopy_area']} m²")
print(f"Albedo cooling: {result['delta_t_albedo']}°C")
```

---

## CORS

The API allows all origins (`*`) in development. For production, update the `allow_origins` list in `src/backend.py`.

---

## Error Codes

| Status | Meaning |
|--------|---------|
| `200` | Success |
| `404` | City or grid not found |
| `422` | Invalid request body (missing required fields) |
| `500` | Internal server error |

---

## Architecture Note

```
Frontend (React/Next.js/Streamlit)
        ↓  HTTP
  FastAPI Backend (src/backend.py)
        ↓
  PhysicsEngine (src/physics_engine.py)
        ↓
  DataProvider (src/data/provider.py)
        ↓
  MockProvider → DB Provider (when ready)
```

The frontend only talks to the HTTP API. The data provider is swappable —
the backend currently uses `MockProvider` but can be swapped to a database
provider without changing any frontend code.
