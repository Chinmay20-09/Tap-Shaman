# Changelog

All notable changes to the Tap-Shaman project are documented in this file.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [2.0.0] — 2026-08-29

### 🚀 New Features — 5 Mitigation Formulas

Added 5 new physics equations that produce **actionable heat mitigation recommendations**:

#### Formula 3: Temperature Reduction from Albedo (`temperature_reduction_albedo`)
- Estimates surface temperature drop when replacing dark surfaces with high-albedo cool roofs/pavements
- **New input fields:** `target_albedo` (default 0.7), `cloud_fraction` (default 0.0)
- **New output field:** `delta_t_albedo` (°C, clamped to [-10, 10])
- File: `src/physics/equations/temperature_reduction_albedo.py`

#### Formula 4: Evapotranspiration Cooling Effect (`evapotranspiration_cooling`)
- Converts latent heat flux into air temperature reduction over an exposure timeframe
- **New input fields:** `mixing_layer_height` (default 1000m), `exposure_timeframe` (default 3600s)
- **New output field:** `delta_t_et` (°C, clamped to [0, 5])
- File: `src/physics/equations/evapotranspiration_cooling.py`

#### Formula 5: Canopy Cooling & Tree Count (`canopy_cooling`)
- Determines required canopy area and number of trees to achieve a target temperature reduction
- **New input fields:** `target_temp_reduction` (default 2.0°C), `cooling_coefficient` (default 0.20), `crown_radius` (default 5.0m)
- **New output fields:** `canopy_area` (m²), `tree_count` (int, ceiling)
- File: `src/physics/equations/canopy_cooling.py`

#### Formula 6: Sky View Factor from Building Geometry (`sky_view_factor`)
- Computes open sky visibility from ground level using building elevation angles and azimuthal segments
- **New input fields:** `building_elevation_angles` (list, radians), `azimuthal_segments` (list, radians)
- **New output field:** `svf_computed` (0–1)
- Falls back to input `sky_view_factor` when no geometry data is provided
- File: `src/physics/equations/sky_view_factor.py`

#### Formula 7: NDVI to Fractional Vegetation (`ndvi_fractional_vegetation`)
- Converts satellite remote sensing bands (NIR, Red) to fractional vegetation cover
- **New input fields:** `nir_band` (default 0.5), `red_band` (default 0.1), `ndvi_min` (default -0.2), `ndvi_max` (default 0.8)
- **New output field:** `fractional_vegetation` (P_v, 0–1)
- File: `src/physics/equations/ndvi_fractional_vegetation.py`

### 📦 Data Contract Changes

#### `src/data/contract.py` — GridData
Added 11 new optional input fields (all with defaults):
- `target_albedo`, `cloud_fraction` (Formula 3)
- `mixing_layer_height`, `exposure_timeframe` (Formula 4)
- `target_temp_reduction`, `cooling_coefficient`, `crown_radius` (Formula 5)
- `nir_band`, `red_band`, `ndvi_min`, `ndvi_max` (Formula 7)

#### `src/data/contract.py` — GridResult
Added 6 new output fields:
- `delta_t_albedo` — Albedo cooling (°C)
- `delta_t_et` — Evapotranspiration cooling (°C)
- `canopy_area` — Required canopy area (m²)
- `tree_count` — Number of trees needed
- `svf_computed` — Sky View Factor from building geometry
- `fractional_vegetation` — Vegetation cover P_v from NDVI

#### `src/physics/state.py` — CityState
Added 15 new fields (inputs + outputs) to support all 5 new formulas.

#### `src/physics/constants.py`
Added new physical constants:
- `HC_MIN`, `HC_MAX` — Convective heat transfer coefficient bounds
- `LAMBDA_VAPORIZATION` — Latent heat of vaporization (2.45×10⁶ J/kg)
- `DEFAULT_MIXING_LAYER_HEIGHT`, `DEFAULT_EXPOSURE_TIMEFRAME`
- `DEFAULT_COOLING_COEFFICIENT`, `DEFAULT_CROWN_RADIUS`
- `NDVI_MIN_GLOBAL`, `NDVI_MAX_GLOBAL`

### 🔧 Engine Changes

- **`src/physics/registry.py`** — Registered all 5 new equations
- **`src/physics_engine.py`** — Updated `_grid_to_state()` to pass new fields; updated `_state_to_result()` to extract new outputs
- **`src/backend.py`** — Updated FastAPI description (v2.0.0); updated `_grid_data_from_dict()` with new field defaults; updated custom endpoint to pass all new fields and return new outputs

### 🧪 Tests

Added 41 new tests across 5 test files (total: 80 tests, up from 40):

| File | Tests | Coverage |
|------|-------|----------|
| `tests/test_temperature_reduction_albedo.py` | 8 | Cooling direction, cloud cover effect, manual calculation, clamping, vectorized input |
| `tests/test_evapotranspiration_cooling.py` | 10 | Positive/negative LE, mixing layer effect, exposure time, manual calculation, clamping, minimum enforcement |
| `tests/test_canopy_cooling.py` | 8 | Area calculation, tree count, clamping at 100%, zero target, crown radius effect, vectorized input |
| `tests/test_sky_view_factor.py` | 7 | Fallback to input SVF, building geometry calculation, mixed angles, output bounds |
| `tests/test_ndvi_fractional_vegetation.py` | 8 | NDVI calculation, dense/sparse vegetation, water, zero bands, custom range, vectorized input |

### 📚 Documentation

- **`FRONTEND_API.md`** — Updated all response examples with new fields; added new request body parameters with descriptions and defaults; expanded Response Field Reference table
- **`api-contract.txt`** — Added new input fields to GridData spec; added new output fields to GridResult spec; updated database table schema with 12 new columns
- **`README.md`** — Added full documentation of all 7 equations with formulas and parameter tables; added Data Requirements Summary (core inputs, formula-specific inputs, outputs); added Architecture section with embedded SVG diagrams

### 📊 Diagrams

Created `diagrams/` folder with 3 SVG architecture diagrams:
- `system_overview.svg` — Full system architecture (data → physics → equations → output → frontend)
- `formula_pipeline.svg` — Equation data flow with dependency arrows
- `data_contract.svg` — Input/output field reference grouped by formula

### 📓 Notebooks

Created `notebooks/02_physics_formula_tutorial.ipynb`:
- Interactive walkthrough of all 7 equations with sample data
- Visualizations for each formula (bar charts, line plots, sensitivity analysis)
- Full pipeline demo running all equations on a sample Mumbai grid
- Mitigation strategy decision tree

---

## [1.0.0] — 2026-06-26

### Initial Release

#### Core Features
- Streamlit dual-mode dashboard (3D thermal map + manual sandbox)
- Random Forest baseline ML model
- Google Earth Engine data extraction
- Physics engine with 2 baseline equations:
  - Surface Albedo (material degradation + urban canyon radiation trapping)
  - Evapotranspiration (Penman-Monteith with thermal stress limiting)

#### Infrastructure
- FastAPI REST backend with Swagger UI
- Swappable DataProvider interface (MockProvider for testing)
- Data contract layer (GridData, CityData, GridResult, CityResult)
- Equation registry with auto-discovery
- 40 tests across 5 test files

#### Cities
- Mumbai (5 grid cells: dense concrete, urban park, green roof, slum, business district)
- Thane (5 grid cells: Wagle Estate, Upvan periphery, Thane West, Ghodbunder, Naupada)
