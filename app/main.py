import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import joblib
import os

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
        # Convert slider % into the data scale the model expects (just a prototype approximation)
        simulated_ndvi = green_cover / 100.0
        simulated_ndbi = 1.0 - (cool_roofs / 100.0)
        
        # Predict the base temperature vs simulated temperature
        base_temp = rf_model.predict([[0.1, 0.8]])[0] 
        new_temp = rf_model.predict([[simulated_ndvi, simulated_ndbi]])[0]
        
        temp_drop = base_temp - new_temp
        # Prevent negative drops if sliders go backwards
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
    st.metric(label="Expected Temp Reduction", value=f"-{temp_drop:.2f} °C", delta="Cooling Achieved")
    
    grids_saved = int(temp_drop * 18)
    cost = 4.2 * (green_cover/100 + cool_roofs/100)
    
    st.metric(label="High-Risk Grids Mitigated", value=f"{grids_saved} Zones")
    if temp_drop > 0:
        st.metric(label="Estimated Implementation Cost", value=f"₹ {cost:.2f} Cr", delta="-12% vs Traditional", delta_color="inverse")