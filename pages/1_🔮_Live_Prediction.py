"""
ClimateShield AI - Live Prediction Page
Interactive climate risk prediction using the trained Random Forest model.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from utils.style import apply_custom_style, disclaimer
from utils.model_utils import (
    predict_risk, get_seasons, get_regions, load_dataset
)

# ===== Page Configuration =====
st.set_page_config(
    page_title="Live Prediction - ClimateShield AI",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_style()

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 🌍 ClimateShield AI")
    st.divider()
    st.markdown("🔮 **Live Prediction**\n\nEnter environmental parameters to assess climate risk.")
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
st.markdown('<div class="cs-badge">🔮 Live Demo</div>', unsafe_allow_html=True)
st.title("Climate Risk Prediction")
st.markdown(
    "<p style='color: #94a3b8;'>"
    "Adjust the environmental parameters below and get an instant risk assessment from the trained model."
    "</p>",
    unsafe_allow_html=True
)

st.markdown("---")

# ===== Prediction Form =====
st.markdown("## 📝 Input Parameters")

col1, col2, col3 = st.columns(3)

with col1:
    temperature = st.slider(
        "🌡️ Temperature (°C)",
        min_value=-10.0, max_value=45.0, value=25.0, step=0.5
    )
    humidity = st.slider(
        "💧 Humidity (%)",
        min_value=20.0, max_value=95.0, value=60.0, step=1.0
    )

with col2:
    rainfall = st.slider(
        "🌧️ Rainfall (mm)",
        min_value=0.0, max_value=300.0, value=80.0, step=5.0
    )
    co2_level = st.slider(
        "📊 CO2 Level (ppm)",
        min_value=400.0, max_value=500.0, value=420.0, step=1.0
    )

with col3:
    wind_speed = st.slider(
        "💨 Wind Speed (m/s)",
        min_value=0.0, max_value=35.0, value=12.0, step=0.5
    )
    season = st.selectbox(
        "🍂 Season",
        options=get_seasons()
    )
    region = st.selectbox(
        "🌍 Region",
        options=get_regions()
    )

st.markdown("<br>", unsafe_allow_html=True)

# ===== Predict Button =====
predict_btn = st.button("🎯 Predict Climate Risk", width='stretch')

if predict_btn:
    with st.spinner("Analyzing climate parameters..."):
        result = predict_risk(
            temperature=temperature,
            humidity=humidity,
            rainfall=rainfall,
            co2_level=co2_level,
            wind_speed=wind_speed,
            season=season,
            region=region
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ===== Result Display =====
    st.markdown("## 📊 Prediction Result")

    risk_colors = {
        "low": "#10b981",
        "medium": "#f59e0b",
        "high": "#ef4444"
    }
    risk_icons = {
        "low": "✅",
        "medium": "⚠️",
        "high": "🚨"
    }
    color = risk_colors[result["risk"]]
    icon = risk_icons[result["risk"]]

    # Main risk badge
    st.markdown(
        f"""
        <div style="
            background: rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.15);
            border: 1px solid {color};
            border-radius: 16px;
            padding: 2rem;
            text-align: center;
            margin: 1rem 0;
        ">
            <div style="font-size: 3rem;">{icon}</div>
            <div style="font-family: 'Space Grotesk', sans-serif; font-size: 2.5rem; font-weight: 700; color: {color};">
                {result['risk'].upper()} RISK
            </div>
            <div style="color: #94a3b8; margin-top: 0.5rem;">
                Climate risk level predicted by the Random Forest model
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ===== Probability Distribution =====
    st.markdown("### 📈 Probability Distribution")
    probs = result["probabilities"]

    pcol1, pcol2, pcol3 = st.columns(3)
    with pcol1:
        st.metric("Low Risk", f"{probs['low']*100:.1f}%")
        st.progress(probs["low"])
    with pcol2:
        st.metric("Medium Risk", f"{probs['medium']*100:.1f}%")
        st.progress(probs["medium"])
    with pcol3:
        st.metric("High Risk", f"{probs['high']*100:.1f}%")
        st.progress(probs["high"])

    # ===== Interactive Gauge Chart =====
    st.markdown("### 🎯 Risk Gauge")
    risk_value = {"low": 0.2, "medium": 0.5, "high": 0.85}[result["risk"]]

    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=risk_value * 100,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Risk Score", "font": {"color": "#94a3b8"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#94a3b8"},
            "bar": {"color": color},
            "steps": [
                {"range": [0, 33], "color": "rgba(16, 185, 129, 0.2)"},
                {"range": [33, 66], "color": "rgba(245, 158, 11, 0.2)"},
                {"range": [66, 100], "color": "rgba(239, 68, 68, 0.2)"},
            ],
            "bordercolor": "#2a3a52",
        },
        number={"font": {"color": color, "size": 40}}
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(t=50, b=20, l=50, r=50)
    )
    st.plotly_chart(fig, width='stretch')

    # ===== Interpretation =====
    st.markdown("### 💡 Interpretation")
    interpretations = {
        "low": "Environmental conditions appear stable. Low risk of climate-related supply chain disruption. Continue routine monitoring.",
        "medium": "Moderate climate risk detected. Consider preventive measures such as alternative supplier identification and inventory buffering.",
        "high": "High climate risk detected. Immediate action recommended: activate contingency plans, reroute shipments, and increase safety stock."
    }
    st.info(interpretations[result["risk"]])

else:
    # ===== Default state =====
    st.markdown("<br>", unsafe_allow_html=True)
    st.info("👆 Adjust the parameters above and click **Predict Climate Risk** to see results.")

    # Show sample scenarios
    st.markdown("### 🎯 Try These Sample Scenarios")
    scenarios = pd.DataFrame({
        "Scenario": ["High-Risk", "Low-Risk", "Medium-Risk"],
        "Temperature": ["38.5°C", "22.0°C", "30.0°C"],
        "Humidity": ["85%", "55%", "70%"],
        "Rainfall": ["250mm", "45mm", "150mm"],
        "Season": ["Summer", "Spring", "Fall"],
        "Region": ["Tropical", "Temperate", "Arid"]
    })
    st.dataframe(scenarios, width='stretch', hide_index=True)

# ===== Disclaimer =====
st.markdown("<br><br>", unsafe_allow_html=True)
disclaimer()
