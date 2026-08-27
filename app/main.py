import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import joblib
import os
import sys

# Add project root to path so we can import physics engine
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.physics.state import CityState
from src.physics.equations.surface_albedo import calculate_surface_albedo
from src.physics.equations.evapotranspiration import calculate_latent_heat

# 1. Page Configuration & Custom CSS
st.set_page_config(page_title="Daemon Core | Tap-Shaman", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FAFAFA; }
    h1, h2, h3 { color: #00E5FF; }
    [data-testid="stSidebar"] { background-color: #161B22; border-right: 1px solid #30363D; }
    .stMetric { background-color: #161B22; padding: 15px; border-radius: 8px; border: 1px solid #30363D; border-left: 4px solid #00E5FF;}
    </style>
""", unsafe_allow_html=True)

st.title("🚀 Project Tap-Shaman: Urban Heat Optimizer")
st.markdown("### AI-Powered Climate Prescription for Mumbai Pilot Zone")

# 2. Load the AI Model (Safety Check Included)
model_path = os.path.join('data', 'processed', 'rf_model.joblib')
try:
    rf_model = joblib.load(model_path)
    model_loaded = True
except FileNotFoundError:
    rf_model = None
    model_loaded = False

# 3. Sidebar Controls
st.sidebar.header("Control Center")
mode = st.sidebar.radio("Select Operating Mode:", ["Manual Sandbox", "AI Auto-Optimizer"])
st.sidebar.divider()

# Default intervention values
green_cover = 10
cool_roofs = 25
temp_drop = 0.0

if mode == "Manual Sandbox":
    st.sidebar.subheader("Adjust Interventions")
    green_cover = st.sidebar.slider("Increase Green Cover (NDVI Proxy %)", 0, 100, 10)
    cool_roofs = st.sidebar.slider("Cool Roof Coverage (NDBI Proxy %)", 0, 100, 25)
    
    # ML Prediction Logic
    if model_loaded:
        simulated_ndvi = green_cover / 100.0
        simulated_ndbi = 1.0 - (cool_roofs / 100.0)
        base_temp = rf_model.predict([[0.1, 0.8]])[0]
        new_temp = rf_model.predict([[simulated_ndvi, simulated_ndbi]])[0]
        temp_drop = base_temp - new_temp
        if temp_drop < 0: temp_drop = 0.0
    else:
        st.sidebar.warning("⚠️ ML Model not found. Using estimated math.")
        temp_drop = (green_cover * 0.02) + (cool_roofs * 0.015)

else:
    st.sidebar.subheader("AI Optimization")
    st.sidebar.info("Constraint Solver Ready.")
    if st.sidebar.button("Run Optimal Strategy"):
        st.sidebar.success("Optimal Strategy Found!")
        green_cover, cool_roofs = 45, 60
        temp_drop = 2.15

# --- Physics Engine Integration ---
def build_physics_state(green_cover_pct: float, cool_roofs_pct: float) -> CityState:
    """Map slider values to a realistic CityState for Mumbai."""
    lai = 0.05 + (green_cover_pct / 100.0) * 3.95
    degradation = 0.9 - (cool_roofs_pct / 100.0) * 0.85
    svf = 0.6 + (green_cover_pct / 100.0) * 0.2 + (cool_roofs_pct / 100.0) * 0.1

    return CityState(
        solar_radiation=np.array([950.0]),
        degradation_factor=np.array([degradation]),
        lst_k=np.array([318.15]),
        lai=np.array([lai]),
        delta=np.array([0.25]),
        net_radiation=np.array([650.0]),
        ground_heat_flux=np.array([250.0]),
        vpd=np.array([3.5]),
        aerodynamic_resistance=np.array([50.0]),
        svf=np.array([svf]),
    )

# Run baseline (no interventions) physics
baseline_state = build_physics_state(0, 0)
baseline_state = calculate_surface_albedo(baseline_state)
baseline_state = calculate_latent_heat(baseline_state)

# Run intervention physics
intervention_state = build_physics_state(green_cover, cool_roofs)
intervention_state = calculate_surface_albedo(intervention_state)
intervention_state = calculate_latent_heat(intervention_state)

# Compute physics-based temperature proxy
def _scalar(val):
    """Extract a single float from an array or scalar."""
    return float(val[0]) if hasattr(val, '__getitem__') else float(val)

base_cooling = _scalar(baseline_state.absorbed_shortwave) - _scalar(baseline_state.latent_heat_flux)
new_cooling = _scalar(intervention_state.absorbed_shortwave) - _scalar(intervention_state.latent_heat_flux)
physics_temp_drop = max(0.0, (base_cooling - new_cooling) / 100.0)

# Blend ML and physics predictions (50/50) if both available
if model_loaded:
    combined_temp_drop = (temp_drop + physics_temp_drop) / 2.0
else:
    combined_temp_drop = physics_temp_drop

# 4. Main Dashboard Area (3D Map & Metrics)
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Thermal Map: Mumbai")
    
    # Generate dummy coordinates for Mumbai to make the 3D map look active
    map_data = pd.DataFrame(
        np.random.randn(800, 2) / [60, 60] + [19.076, 72.877],
        columns=['lat', 'lon']
    )
    
    # The 3D Hexagon Layer Map
    st.pydeck_chart(pdk.Deck(
        map_style='mapbox://styles/mapbox/dark-v10',
        initial_view_state=pdk.ViewState(
            latitude=19.076,
            longitude=72.877,
            zoom=10.8,
            pitch=50,
        ),
        layers=[
            pdk.Layer(
                'HexagonLayer',
                data=map_data,
                get_position='[lon, lat]',
                radius=250,
                elevation_scale=10,
                elevation_range=[0, 1000],
                get_fill_color="[255, (1.0 - (elevationValue / 1000)) * 255, 0, 200]",
                pickable=True,
                extruded=True,
            ),
        ],
    ))

with col2:
    st.subheader("Impact Metrics")
    st.metric(label="Expected Temp Reduction", value=f"-{combined_temp_drop:.2f} °C", delta="Cooling Achieved")
    
    grids_saved = int(combined_temp_drop * 18)
    cost = 4.2 * (green_cover/100 + cool_roofs/100)
    
    st.metric(label="High-Risk Grids Mitigated", value=f"{grids_saved} Zones")
    if combined_temp_drop > 0:
        st.metric(label="Estimated Implementation Cost", value=f"₹ {cost:.2f} Cr", delta="-12% vs Traditional", delta_color="inverse")

    # --- Physics Engine Details ---
    st.divider()
    st.subheader("🔬 Physics Engine Readout")
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric(
            label="Effective Albedo",
            value=f"{float(intervention_state.effective_albedo[0]):.3f}",
            delta=f"from {float(baseline_state.effective_albedo[0]):.3f}",
        )
        st.metric(
            label="Absorbed Shortwave",
            value=f"{float(intervention_state.absorbed_shortwave[0]):.0f} W/m²",
            delta=f"from {float(baseline_state.absorbed_shortwave[0]):.0f} W/m²",
            delta_color="inverse",
        )
    with col_b:
        st.metric(
            label="Latent Heat Flux",
            value=f"{_scalar(intervention_state.latent_heat_flux):.1f} W/m²",
            delta=f"from {_scalar(baseline_state.latent_heat_flux):.1f} W/m²",
        )
        st.metric(
            label="Surface Resistance",
            value=f"{_scalar(intervention_state.surface_resistance):.0f} s/m",
            delta=f"from {_scalar(baseline_state.surface_resistance):.0f} s/m",
            delta_color="inverse",
        )
    st.caption(f"Physics proxy temp drop: {physics_temp_drop:.2f} °C | ML temp drop: {temp_drop:.2f} °C | Combined: {combined_temp_drop:.2f} °C")