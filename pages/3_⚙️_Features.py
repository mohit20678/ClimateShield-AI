"""
ClimateShield AI - Features & Data Page
Detailed breakdown of features and dataset.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd

from utils.style import apply_custom_style, disclaimer
from utils.model_utils import load_dataset

# ===== Page Configuration =====
st.set_page_config(
    page_title="Features & Data - ClimateShield AI",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_style()

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 🌍 ClimateShield AI")
    st.divider()
    st.markdown("⚙️ **Features & Data**\n\nExplore the environmental indicators and synthetic dataset.")
    st.divider()
    st.markdown(
        """
        <div style="color: #64748b; font-size: 0.75rem;">
            AI/ML Internship Project 2026<br>
            Mohit Yogesh Hedau & Pranavi Udatha
        </div>
        """,
        unsafe_allow_html=True
    )

# ===== Header =====
st.markdown('<div class="cs-badge">⚙️ Features & Data</div>', unsafe_allow_html=True)
st.title("Features & Dataset Documentation")
st.markdown(
    "<p style='color: #94a3b8;'>Detailed breakdown of the 7 environmental indicators and the synthetic dataset.</p>",
    unsafe_allow_html=True
)

# ===== Feature Cards =====
st.markdown("## 🌡️ Input Features")
st.markdown(
    "<p style='color: #94a3b8;'>The model uses 7 environmental indicators to predict climate risk levels.</p>",
    unsafe_allow_html=True
)

features = [
    ("🌡️", "Temperature", "Average temperature in Celsius", "-10°C to 45°C", "13.91% importance"),
    ("💧", "Humidity", "Relative humidity percentage", "20% to 95%", "19.36% importance"),
    ("🌧️", "Rainfall", "Monthly rainfall in millimeters", "0mm to 300mm", "7.96% importance"),
    ("📊", "CO2 Level", "CO2 concentration in ppm", "400ppm to 500ppm", "6.37% importance"),
    ("💨", "Wind Speed", "Average wind speed in m/s", "0m/s to 35m/s", "5.86% importance"),
    ("🍂", "Season", "Seasonal indicator", "Spring, Summer, Fall, Winter", "25.64% importance"),
    ("🌍", "Region", "Geographic region", "Tropical, Temperate, Arid, Polar", "20.89% importance"),
]

cols = st.columns(2)
for i, (icon, name, desc, range_text, importance) in enumerate(features):
    with cols[i % 2]:
        st.markdown(
            f"""
            <div class="cs-card">
                <div style="font-size: 2rem;">{icon}</div>
                <h3>{name}</h3>
                <p style="color: #94a3b8; font-size: 0.9rem; margin-bottom: 0.5rem;">{desc}</p>
                <p style="color: #00d4aa; font-size: 0.85rem; font-weight: 600;">📏 {range_text}</p>
                <p style="color: #6366f1; font-size: 0.85rem;">📊 {importance}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

st.markdown("---")

# ===== Dataset Preview =====
st.markdown("## 📁 Synthetic Dataset Preview")
st.markdown(
    "<p style='color: #94a3b8;'>The dataset contains 5,000 synthetic samples generated for demonstration purposes.</p>",
    unsafe_allow_html=True
)

df = load_dataset()

# Dataset stats
d1, d2, d3, d4 = st.columns(4)
with d1:
    st.metric("Total Samples", f"{len(df):,}")
with d2:
    st.metric("Features", "7")
with d3:
    st.metric("Classes", "3")
with d4:
    st.metric("Missing Values", str(df.isnull().sum().sum()))

st.markdown("<br>", unsafe_allow_html=True)
st.dataframe(df.head(15), width='stretch')

# ===== Dataset Documentation =====
st.markdown("## 📖 Dataset Details")

with st.expander("Data Generation Procedure"):
    st.markdown(
        """
        1. **Temperature:** Sampled from normal distribution (mean=20°C, std=8°C), clipped to [-10°C, 45°C].
        2. **Humidity:** Sampled from normal distribution (mean=65%, std=15%), clipped to [20%, 95%].
        3. **Rainfall:** Sampled from exponential distribution (scale=50mm), clipped to [0mm, 300mm].
        4. **CO2 Level:** Sampled from normal distribution (mean=420ppm, std=15ppm), clipped to [400ppm, 500ppm].
        5. **Wind Speed:** Sampled from normal distribution (mean=10 m/s, std=5 m/s), clipped to [0 m/s, 35 m/s].
        6. **Season:** Random assignment with probabilities [spring=0.25, summer=0.35, fall=0.25, winter=0.15].
        7. **Region:** Random assignment with probabilities [tropical=0.4, temperate=0.3, arid=0.2, polar=0.1].
        8. **Risk Label:** Computed from a risk score based on temperature, humidity, rainfall, season, and region,
           with added noise (10% chance of class flip) for realism.
        """
    )

with st.expander("Class Distribution"):
    dist = df["climate_risk"].value_counts()
    st.write(dist)

with st.expander("Statistical Summary"):
    st.dataframe(df.describe(), width='stretch')

# ===== Disclaimer =====
st.markdown("<br><br>", unsafe_allow_html=True)
disclaimer()
