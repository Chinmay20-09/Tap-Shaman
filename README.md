# 🚀 Project Tap-Shaman: Urban Heat Optimizer

AI-Powered Climate Prescription engine for urban heat mitigation, featuring a physics-based simulation and an ML-driven prediction model for Mumbai's pilot zone.

## Quick Start

**One command to install dependencies and launch the app:**

```bash
make run
```

If you haven't installed dependencies yet, run:

```bash
make install
make run
```

Or without Make:

```bash
pip install -r requirements.txt
streamlit run app/main.py
```

To run tests:

```bash
make test
```

## Project Structure

```
├── app/
│   └── main.py                  # Streamlit dashboard (main entry point)
├── src/
│   ├── data/                    # Data contract layer
│   │   ├── contract.py          #   Input/output dataclasses
│   │   ├── provider.py          #   Abstract DataProvider interface
│   │   └── mock_provider.py     #   Deterministic synthetic data
│   ├── physics/                 # Physics engine
│   │   ├── equations/           #   All physics equations (7 total)
│   │   │   ├── surface_albedo.py
│   │   │   ├── evapotranspiration.py
│   │   │   ├── temperature_reduction_albedo.py
│   │   │   ├── evapotranspiration_cooling.py
│   │   │   ├── canopy_cooling.py
│   │   │   ├── sky_view_factor.py
│   │   │   └── ndvi_fractional_vegetation.py
│   │   ├── constants.py         #   Physical constants
│   │   ├── registry.py          #   Equation registration
│   │   └── state.py             #   CityState dataclass
│   ├── physics_engine.py        # PhysicsEngine facade
│   ├── rf_baseline.py           # Random Forest baseline model
│   ├── gee_auth.py              # Google Earth Engine auth
│   └── gee_extractor.py         # GEE data extraction
├── tests/                       # pytest test suite (80 tests)
├── data/
│   └── processed/               # Trained ML models (rf_model.joblib)
├── notebooks/                   # Jupyter analysis notebooks
├── diagrams/                    # Architecture & formula flow diagrams
│   ├── system_overview.svg      #   Full system architecture
│   ├── formula_pipeline.svg     #   Equation data flow
│   └── data_contract.svg        #   Input/output field reference
├── api-contract.txt             # Data contract for database team
├── FRONTEND_API.md              # API docs for frontend team
├── requirements.txt
└── Makefile
```

## Features

- **3D Thermal Map** — Interactive hexagon-layer visualization of Mumbai's heat zones
- **Manual Sandbox** — Adjust green cover and cool roof sliders to simulate interventions
- **AI Auto-Optimizer** — Constraint solver for optimal cooling strategy
- **Physics Engine** — 7 equations covering heat mitigation analysis
- **ML + Physics Fusion** — Combined predictions from Random Forest and physics models
- **Mitigation Recommendations** — Albedo cooling, EV cooling, tree count, SVF, vegetation cover

## Requirements

- Python 3.9+
- Streamlit
- scikit-learn
- Google Earth Engine (for data extraction)
- pytest (for running tests)

---

## Physics Engine — 7 Equations

The physics engine runs 7 equations in sequence on each grid cell. The first 2 compute baseline heat metrics; the next 5 produce mitigation recommendations.

### Baseline Equations

#### 1. Surface Albedo (`surface_albedo`)
Computes effective albedo accounting for material degradation and urban canyon radiation trapping.

$$\alpha_{\text{eff}} = \alpha_{\text{material}} \cdot e^{-0.8 \cdot (1 - \text{SVF})}$$

**Inputs:** `solar_radiation`, `degradation_factor`, `svf`
**Outputs:** `effective_albedo`, `absorbed_shortwave`

#### 2. Evapotranspiration (`evapotranspiration`)
Penman-Monteith latent heat flux calculation bounded by vegetation density and thermal stress.

**Inputs:** `lai`, `delta`, `net_radiation`, `ground_heat_flux`, `vpd`, `aerodynamic_resistance`, `lst_k`
**Outputs:** `latent_heat_flux`, `surface_resistance`

---

### Mitigation Recommendation Equations

#### 3. Temperature Reduction from Albedo (`temperature_reduction_albedo`)
Estimates surface temperature reduction when replacing dark surfaces with high-albedo materials (cool roofs/pavements).

$$\Delta T_{\text{surface}} = \frac{S \cdot (\alpha_2 - \alpha_1) \cdot (1 - f_c)}{h_c}$$

| Parameter | Field | Description | Default |
|-----------|-------|-------------|---------|
| $S$ | `solar_radiation` | Solar irradiance (W/m²) | — |
| $\alpha_1$ | `albedo` | Initial surface albedo (0–1) | — |
| $\alpha_2$ | `target_albedo` | Target high-albedo surface (0–1) | 0.7 |
| $f_c$ | `cloud_fraction` | Fractional cloud cover (0–1) | 0.0 |
| $h_c$ | *(computed)* | Convective heat transfer coeff (10–25 W/m²K) | — |

**Output:** `delta_t_albedo` (°C) — Positive = cooling, clamped to [-10, 10]

---

#### 4. Evapotranspiration Cooling Effect (`evapotranspiration_cooling`)
Calculates air temperature reduction from latent heat flux (LE) compared to sensible heat flux.

$$\Delta T_{\text{air}} = \frac{LE}{\rho \cdot C_p \cdot z_a} \cdot \Delta t$$

| Parameter | Field | Description | Default |
|-----------|-------|-------------|---------|
| $LE$ | `latent_heat_flux` | Latent heat flux from Eq. 2 (W/m²) | — |
| $\rho$ | *(constant)* | Air density (1.204 kg/m³) | — |
| $C_p$ | *(constant)* | Specific heat of air (1005 J/kg·K) | — |
| $z_a$ | `mixing_layer_height` | Mixing layer height (m) | 1000.0 |
| $\Delta t$ | `exposure_timeframe` | Exposure time (seconds) | 3600.0 |

**Output:** `delta_t_et` (°C) — Air cooling, clamped to [0, 5]

---

#### 5. Canopy Cooling & Tree Count (`canopy_cooling`)
Determines required canopy area and number of trees to achieve a target temperature reduction.

$$A_{\text{canopy}} = A_{\text{total}} \cdot \left( \frac{\Delta T_{\text{target}}}{\beta_{\text{green}}} \right)$$

$$N_{\text{trees}} = \left\lceil \frac{A_{\text{canopy}}}{\pi \cdot r_{\text{crown}}^2} \right\rceil$$

| Parameter | Field | Description | Default |
|-----------|-------|-------------|---------|
| $A_{\text{total}}$ | `area_m2` | Target urban land area (m²) | 10000 |
| $\Delta T_{\text{target}}$ | `target_temp_reduction` | Desired cooling (°C) | 2.0 |
| $\beta_{\text{green}}$ | `cooling_coefficient` | Cooling per 1% canopy (°C) | 0.20 |
| $r_{\text{crown}}$ | `crown_radius` | Avg canopy radius (m) | 5.0 |

**Outputs:** `canopy_area` (m²), `tree_count` (int, ceiling)

---

#### 6. Sky View Factor from Building Geometry (`sky_view_factor`)
Computes open sky visibility from ground level to evaluate urban canyon heat retention.

$$\text{SVF} = 1 - \sum_{i=1}^{N} \sin^2(\theta_i) \cdot \frac{\Delta \phi_i}{2\pi}$$

| Parameter | Field | Description |
|-----------|-------|-------------|
| $\theta_i$ | `building_elevation_angles` | Elevation angle of building $i$ (radians) |
| $\Delta \phi_i$ | `azimuthal_segments` | Azimuthal segment angle (radians) |

**Fallback:** If no building geometry is provided, uses the input `sky_view_factor` directly.
**Output:** `svf_computed` (0–1) — 1.0 = fully open sky, 0.0 = fully enclosed

---

#### 7. NDVI to Fractional Vegetation (`ndvi_fractional_vegetation`)
Converts remote sensing bands to fractional vegetation cover for intervention planning.

$$\text{NDVI} = \frac{\text{NIR} - \text{Red}}{\text{NIR} + \text{Red}}$$

$$P_v = \left( \frac{\text{NDVI} - \text{NDVI}_{\min}}{\text{NDVI}_{\max} - \text{NDVI}_{\min}} \right)^2$$

| Parameter | Field | Description | Default |
|-----------|-------|-------------|---------|
| NIR | `nir_band` | Near-infrared reflectance (0–1) | 0.5 |
| Red | `red_band` | Red band reflectance (0–1) | 0.1 |
| NDVI_min | `ndvi_min` | NDVI minimum for study area | -0.2 |
| NDVI_max | `ndvi_max` | NDVI maximum for study area | 0.8 |

**Output:** `fractional_vegetation` ($P_v$, 0–1)

---

## Data Requirements Summary

### Core Inputs (always required)

| Field | Type | Unit | Range |
|-------|------|------|-------|
| `grid_id` | str | — | unique per city |
| `latitude` | float | degrees | WGS84 |
| `longitude` | float | degrees | WGS84 |
| `area_m2` | float | m² | > 0 |
| `lst_k` | float | K | 250–350 |
| `solar_radiation` | float | W/m² | > 0 |
| `net_radiation` | float | W/m² | — |
| `ground_heat_flux` | float | W/m² | — |
| `humidity` | float | 0–1 | — |
| `air_temperature_k` | float | K | — |
| `wind_speed` | float | m/s | — |
| `wind_direction` | float | degrees | 0–360 |
| `vpd` | float | kPa | ≥ 0 |
| `delta` | float | kPa/K | ≥ 0 |
| `aerodynamic_resistance` | float | s/m | > 0 |
| `ndvi` | float | — | -1.0–1.0 |
| `lai` | float | — | ≥ 0 |
| `tree_cover` | float | 0–1 | — |
| `building_density` | float | 0–1 | — |
| `road_density` | float | 0–1 | — |
| `population_density` | float | people/km² | — |
| `elevation` | float | m | — |
| `slope` | float | degrees | — |
| `sky_view_factor` | float | 0–1 | — |
| `albedo` | float | 0–1 | — |
| `distance_to_water` | float | m | — |
| `degradation_factor` | float | 0–1 | default 0.5 |

### Formula-Specific Inputs (optional, with defaults)

| Field | Formula | Default | Description |
|-------|---------|---------|-------------|
| `target_albedo` | Albedo Cooling | 0.7 | Target cool surface albedo |
| `cloud_fraction` | Albedo Cooling | 0.0 | Cloud cover (0–1) |
| `mixing_layer_height` | EV Cooling | 1000 | Mixing layer height (m) |
| `exposure_timeframe` | EV Cooling | 3600 | Exposure time (seconds) |
| `target_temp_reduction` | Canopy | 2.0 | Desired ΔT (°C) |
| `cooling_coefficient` | Canopy | 0.20 | β_green (°C per 1% canopy) |
| `crown_radius` | Canopy | 5.0 | Avg canopy radius (m) |
| `nir_band` | NDVI | 0.5 | Near-infrared reflectance |
| `red_band` | NDVI | 0.1 | Red band reflectance |
| `ndvi_min` | NDVI | -0.2 | NDVI min for area |
| `ndvi_max` | NDVI | 0.8 | NDVI max for area |

### Outputs

| Field | Formula | Type | Description |
|-------|---------|------|-------------|
| `heat_score` | Core | float | Heat risk (0–1) |
| `surface_temperature_k` | Core | float | Surface temp (K) |
| `albedo` | Core | float | Effective albedo (0–1) |
| `absorbed_radiation` | Core | float | Absorbed SW radiation (W/m²) |
| `latent_heat_flux` | Core | float | Latent heat flux (W/m²) |
| `hotspot` | Core | bool | Heat hotspot flag |
| `delta_t_albedo` | F1 | float | Albedo cooling (°C) |
| `delta_t_et` | F2 | float | EV cooling (°C) |
| `canopy_area` | F3 | float | Required canopy (m²) |
| `tree_count` | F3 | int | Trees needed |
| `svf_computed` | F4 | float | SVF from geometry (0–1) |
| `fractional_vegetation` | F5 | float | Vegetation cover P_v (0–1) |

---

## Architecture

![System Overview](diagrams/system_overview.svg)
![Formula Pipeline](diagrams/formula_pipeline.svg)
![Data Contract](diagrams/data_contract.svg)

## Physics / Data Contract

The physics layer is decoupled from all data sources via a clean contract:

```
Data Provider (your DB/API)
      ↓
CityData (input contract)
      ↓
PhysicsEngine
      ↓
CityState (internal physics state)
      ↓
Physics Registry (auto-discovers equations)
      ↓
7 Physics Equations (see above)
      ↓
GridResult (per-grid output)
      ↓
CityResult (aggregated output)
      ↓
Frontend / Backend
```

**Key rules:**
- `DataProvider` supplies `CityData` — you implement this for your database.
- `PhysicsEngine` consumes `CityData` — it never calls external APIs.
- Physics equations operate on `CityState` — they are pure math, no I/O.
- `PhysicsEngine` returns `CityResult` — the frontend consumes this.
- External APIs belong in data providers, not in physics code.

**To add a new backend:**

```python
from src.data.provider import DataProvider
from src.data.contract import CityData

class BackendAPIProvider(DataProvider):
    def get_city_data(self, city: str) -> CityData:
        # query your DB, convert to CityData
        ...

from src.physics_engine import PhysicsEngine
engine = PhysicsEngine(BackendAPIProvider())
result = engine.analyze_city("Mumbai")
```

See `api-contract.txt` for the full database schema and field specifications.

---

## API

The backend exposes a REST API via FastAPI:

```bash
# Start the server
uvicorn src.backend:app --reload --port 8000

# Interactive docs
open http://localhost:8000/docs
```

Key endpoints:
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/cities/{city}` | Full city analysis with all 7 equations |
| `GET` | `/cities/{city}/grids/{id}` | Single grid analysis |
| `POST` | `/cities/{city}/custom` | What-if simulation with custom parameters |

See `FRONTEND_API.md` for full API documentation.
