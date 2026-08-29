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
│   │   ├── equations/           #   Albedo, evapotranspiration
│   │   ├── constants.py         #   Physical constants
│   │   ├── registry.py          #   Equation registration
│   │   └── state.py             #   CityState dataclass
│   ├── physics_engine.py        # PhysicsEngine facade
│   ├── rf_baseline.py           # Random Forest baseline model
│   ├── gee_auth.py              # Google Earth Engine auth
│   └── gee_extractor.py         # GEE data extraction
├── tests/                       # pytest test suite (40 tests)
├── data/
│   └── processed/               # Trained ML models (rf_model.joblib)
├── notebooks/                   # Jupyter analysis notebooks
├── api-contract.txt             # Data contract for database team
├── requirements.txt
└── Makefile
```

## Features

- **3D Thermal Map** — Interactive hexagon-layer visualization of Mumbai's heat zones
- **Manual Sandbox** — Adjust green cover and cool roof sliders to simulate interventions
- **AI Auto-Optimizer** — Constraint solver for optimal cooling strategy
- **Physics Engine** — Surface albedo and latent heat flux calculations
- **ML + Physics Fusion** — Combined predictions from Random Forest and physics models

## Requirements

- Python 3.9+
- Streamlit
- scikit-learn
- Google Earth Engine (for data extraction)
- pytest (for running tests)

---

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
Physics Equations (albedo, evapotranspiration, ...)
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
