"""
ClimateShield AI - Streamlit Web Application
AI-Powered Climate Risk Prediction and Supply Chain Early Warning System

Main Home Page
"""

import sys
import os

# Ensure utils module is importable
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from utils.style import apply_custom_style, stat_card, disclaimer

# ===== Page Configuration (must be first Streamlit call) =====
st.set_page_config(
    page_title="ClimateShield AI - Climate Risk Prediction",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styling
apply_custom_style()

# ===== Sidebar =====
with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding: 1rem 0;">
            <div style="font-size: 2.5rem;">🌍</div>
            <h2 style="color: #00d4aa; margin: 0.5rem 0 0 0;">ClimateShield AI</h2>
            <p style="color: #94a3b8; font-size: 0.8rem;">Climate Risk Prediction System</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.divider()
    st.markdown(
        """
        <div style="color: #94a3b8; font-size: 0.85rem; line-height: 1.8;">
            <strong style="color: #00d4aa;">Navigation</strong><br>
            🏠 Home<br>
            🔮 Live Prediction<br>
            📊 Model Performance<br>
            ⚙️ Features & Data<br>
            👥 Team & About
        </div>
        """,
        unsafe_allow_html=True
    )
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

# ===== Hero Section =====
st.markdown('<div class="cs-badge">🚀 AI-Powered Climate Risk Prediction</div>', unsafe_allow_html=True)

st.markdown(
    """
    <h1 class="hero-title">
        ClimateShield AI<br>
        Supply Chain Early Warning System
    </h1>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <p class="hero-subtitle">
        An AI-powered machine learning system that predicts climate-related risks to supply chains
        and provides early warnings for disaster mitigation using Random Forest classification.
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("<br>", unsafe_allow_html=True)

# Hero buttons
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🔮 Try Live Prediction", width='stretch'):
        st.switch_page("pages/1_🔮_Live_Prediction.py")

# ===== Stats Section =====
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("## 📈 Project at a Glance", unsafe_allow_html=False)

s1, s2, s3, s4 = st.columns(4)
with s1:
    stat_card("85.10%", "Model Test Accuracy")
with s2:
    stat_card("5,000", "Synthetic Samples")
with s3:
    stat_card("7", "Input Features")
with s4:
    stat_card("3", "Risk Levels")

# ===== Features Preview =====
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("## 🛠️ System Capabilities", unsafe_allow_html=False)

f1, f2 = st.columns(2)
f3, f4 = st.columns(2)

with f1:
    st.markdown(
        """
        <div class="cs-card">
            <h3>🎯 Risk Prediction</h3>
            <p style="color: #94a3b8; font-size: 0.9rem;">
                Predicts climate risk levels (Low, Medium, High) based on environmental factors
                using a trained Random Forest classifier with probability estimates.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f2:
    st.markdown(
        """
        <div class="cs-card">
            <h3>🔔 Early Warning</h3>
            <p style="color: #94a3b8; font-size: 0.9rem;">
                Provides advance warnings for supply chain disruptions caused by floods,
                cyclones, heatwaves, and other extreme climate events.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f3:
    st.markdown(
        """
        <div class="cs-card">
            <h3>🌡️ Environmental Analytics</h3>
            <p style="color: #94a3b8; font-size: 0.9rem;">
                Analyzes 7 key indicators: temperature, humidity, rainfall, CO2 levels,
                wind speed, season, and geographic region.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f4:
    st.markdown(
        """
        <div class="cs-card">
            <h3>📊 Performance Insights</h3>
            <p style="color: #94a3b8; font-size: 0.9rem;">
                Feature importance analysis reveals key risk factors: season, region,
                humidity, temperature, rainfall, CO2, and wind speed.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

# ===== Tech Stack =====
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("## ⚙️ Built With", unsafe_allow_html=False)

t1, t2, t3, t4 = st.columns(4)
with t1:
    st.markdown("**Python 3.8+**\n\nCore programming language")
with t2:
    st.markdown("**scikit-learn**\n\nRandom Forest classifier")
with t3:
    st.markdown("**Streamlit**\n\nWeb application framework")
with t4:
    st.markdown("**pandas / numpy**\n\nData processing")

# ===== CTA =====
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("## 🚀 Ready to Predict Climate Risk?", unsafe_allow_html=False)
st.markdown(
    "<p style='color: #94a3b8; text-align: center;'>"
    "Try our live prediction demo with real-time model inference."
    "</p>",
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns([1, 1, 1])
with c2:
    if st.button("🔮 Start Prediction", width='stretch', key="cta_predict"):
        st.switch_page("pages/1_🔮_Live_Prediction.py")

# ===== Disclaimer =====
st.markdown("<br><br>", unsafe_allow_html=True)
disclaimer()

# ===== Footer =====
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    """
    <div style="text-align: center; color: #64748b; font-size: 0.85rem; padding: 2rem 0;">
        © 2026 ClimateShield AI | AI/ML Internship Project<br>
        <strong style="color: #00d4aa;">Team:</strong> Mohit Yogesh Hedau & Pranavi Udatha
    </div>
    """,
    unsafe_allow_html=True
)
