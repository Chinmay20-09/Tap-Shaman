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
│   └── main.py              # Streamlit dashboard (main entry point)
├── src/
│   ├── physics/             # Physics engine (albedo, evapotranspiration)
│   │   ├── equations/
│   │   ├── constants.py
│   │   └── state.py
│   ├── rf_baseline.py       # Random Forest baseline model
│   ├── gee_auth.py          # Google Earth Engine auth
│   └── gee_extractor.py     # GEE data extraction
├── data/
│   └── processed/           # Trained ML models (rf_model.joblib)
├── tests/                   # pytest test suite
│   ├── test_surface_albedo.py
│   └── test_evapotranspiration.py
├── notebooks/               # Jupyter analysis notebooks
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
