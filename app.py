"""
ClimateShield AI - Streamlit Web Application
AI-Powered Climate Risk Prediction and Supply Chain Early Warning System

Main Home Page - Premium Edition
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from utils.style import apply_custom_style, stat_card, section_title, disclaimer

# ===== Page Configuration =====
st.set_page_config(
    page_title="ClimateShield AI - Climate Risk Prediction",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_style()

# ===== Sidebar =====
with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding: 1.2rem 0;">
            <div style="font-size: 2.8rem; filter: drop-shadow(0 0 12px rgba(0,212,170,0.6));">🌍</div>
            <h2 style="color: #00d4aa; margin: 0.5rem 0 0 0; font-size: 1.5rem;">ClimateShield AI</h2>
            <p style="color: #94a3b8; font-size: 0.78rem; letter-spacing: 0.05em;">CLIMATE RISK INTELLIGENCE</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.divider()
    st.markdown(
        """
        <div style="color: #94a3b8; font-size: 0.85rem; line-height: 2.1;">
            <strong style="color: #00d4aa; font-size: 0.8rem; letter-spacing: 0.1em;">EXPLORE</strong><br>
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
        <div style="color: #64748b; font-size: 0.75rem; line-height: 1.7;">
            <strong style="color: #00d4aa;">AI/ML INTERNSHIP PROJECT</strong><br>
            Cohort 2026<br><br>
            Mohit Yogesh Hedau<br>
            Pranavi Udatha
        </div>
        """,
        unsafe_allow_html=True
    )

# ===== Hero Section =====
st.markdown('<div class="cs-badge">🚀 AI-POWERED CLIMATE RISK PREDICTION</div>', unsafe_allow_html=True)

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
        An intelligent machine learning platform that predicts climate-related risks to global supply chains,
        transforms environmental data into early warnings, and empowers businesses to act before disruption strikes.
        Built with a Random Forest classifier on 5,000 environmental samples.
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("<br>", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 1.4, 1])
with col2:
    if st.button("🔮 Launch Live Prediction", use_container_width=True):
        st.switch_page("pages/1_🔮_Live_Prediction.py")

# ===== Stats Section =====
st.markdown("<br><br>", unsafe_allow_html=True)
section_title(
    "📈 Project at a Glance",
    "Measured performance of the trained prototype on synthetic demonstration data"
)

s1, s2, s3, s4 = st.columns(4)
with s1:
    stat_card("85.10%", "Model Test Accuracy")
with s2:
    stat_card("5,000", "Synthetic Samples")
with s3:
    stat_card("7", "Input Features")
with s4:
    stat_card("3", "Risk Levels")

# ===== Problem & Solution =====
st.markdown("<br><br>", unsafe_allow_html=True)
section_title("🎯 The Problem We Solve", "Why climate risk prediction matters for supply chains")

p1, p2 = st.columns(2)
with p1:
    st.markdown(
        """
        <div class="cs-card" style="border-color: rgba(239,68,68,0.3) !important;">
            <h3 style="color: #ef4444 !important;">⚠️ The Challenge</h3>
            <p style="color: #a9b8cc; line-height: 1.8; font-size: 0.92rem;">
                Climate change is disrupting global supply chains at an accelerating pace. Floods, cyclones,
                heatwaves and shifting seasonal patterns create uncertainty in:
            </p>
            <ul style="color: #94a3b8; line-height: 2; font-size: 0.9rem; margin-top: 0.8rem;">
                <li>▸ Agricultural production & raw material availability</li>
                <li>▸ Transportation routes and delivery timelines</li>
                <li>▸ Supplier reliability and inventory planning</li>
                <li>▸ Manufacturing continuity and cost stability</li>
            </ul>
            <p style="color: #ef4444; font-size: 0.85rem; margin-top: 1rem; font-weight: 600;">
                Reactive responses cost more than proactive preparation.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with p2:
    st.markdown(
        """
        <div class="cs-card" style="border-color: rgba(0,212,170,0.4) !important;">
            <h3>✅ Our Solution</h3>
            <p style="color: #a9b8cc; line-height: 1.8; font-size: 0.92rem;">
                ClimateShield AI converts environmental signals into actionable risk intelligence:
            </p>
            <ul style="color: #94a3b8; line-height: 2; font-size: 0.9rem; margin-top: 0.8rem;">
                <li>▸ Predicts LOW / MEDIUM / HIGH climate risk levels</li>
                <li>▸ Analyzes 7 environmental indicators in real time</li>
                <li>▸ Provides probability estimates for informed decisions</li>
                <li>▸ Enables early warnings before disruption occurs</li>
            </ul>
            <p style="color: #00d4aa; font-size: 0.85rem; margin-top: 1rem; font-weight: 600;">
                Data-driven foresight builds climate-resilient supply chains.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

# ===== How It Works =====
st.markdown("<br><br>", unsafe_allow_html=True)
section_title("⚙️ How It Works", "A four-stage pipeline from raw data to actionable warning")

w1, w2, w3, w4 = st.columns(4)

steps = [
    ("1", "📥", "Data Input", "7 environmental indicators captured: temperature, humidity, rainfall, CO2, wind, season, region."),
    ("2", "🔧", "Preprocessing", "Label encoding for categorical features and StandardScaler normalization."),
    ("3", "🤖", "RF Inference", "150-tree Random Forest classifier evaluates patterns and computes probabilities."),
    ("4", "🔔", "Early Warning", "Risk level and confidence output enables proactive supply chain decisions."),
]

for col, (num, icon, title, desc) in zip([w1, w2, w3, w4], steps):
    with col:
        st.markdown(
            f"""
            <div class="cs-step">
                <div class="cs-step-num">{num}</div>
                <div style="font-size: 1.8rem; margin-bottom: 0.4rem;">{icon}</div>
                <h4 style="color: #f0f4f8; font-size: 1rem; margin-bottom: 0.5rem;">{title}</h4>
                <p style="color: #94a3b8; font-size: 0.82rem; line-height: 1.6;">{desc}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

# ===== System Capabilities =====
st.markdown("<br><br>", unsafe_allow_html=True)
section_title("🛠️ System Capabilities", "Comprehensive features engineered for climate intelligence")

f1, f2 = st.columns(2)
f3, f4 = st.columns(2)

with f1:
    st.markdown(
        """
        <div class="cs-card">
            <h3>🎯 Risk Prediction Engine</h3>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.7;">
                Random Forest classifier with 150 decision trees predicts climate risk levels and
                outputs calibrated probability estimates for each class.
            </p>
            <p style="color: #00d4aa; font-size: 0.8rem; margin-top: 0.8rem;">85.10% test accuracy</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f2:
    st.markdown(
        """
        <div class="cs-card">
            <h3>🔔 Supply Chain Early Warning</h3>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.7;">
                Advance warnings for disruptions from floods, cyclones and extreme heat — enabling
                alternative routing, supplier diversification and inventory buffering.
            </p>
            <p style="color: #00d4aa; font-size: 0.8rem; margin-top: 0.8rem;">Proactive decision support</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f3:
    st.markdown(
        """
        <div class="cs-card">
            <h3>🌡️ Environmental Analytics</h3>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.7;">
                Deep analysis of 7 indicators with interpretable feature importance — revealing
                which climate factors drive risk most strongly.
            </p>
            <p style="color: #00d4aa; font-size: 0.8rem; margin-top: 0.8rem;">Season · Region · Humidity · Temperature</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with f4:
    st.markdown(
        """
        <div class="cs-card">
            <h3>📊 Interactive Intelligence</h3>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.7;">
                Live sliders, probability gauges, confusion matrices and dataset exploration —
                a transparent, hands-on demonstration of the ML pipeline.
            </p>
            <p style="color: #00d4aa; font-size: 0.8rem; margin-top: 0.8rem;">Fully interactive dashboard</p>
        </div>
        """,
        unsafe_allow_html=True
    )

# ===== Feature Importance Highlight =====
st.markdown("<br><br>", unsafe_allow_html=True)
section_title("🔍 What Drives Climate Risk?", "Feature importance discovered by the Random Forest model")

fi_data = [
    ("🍂", "Season", 25.64, "#00d4aa"),
    ("🌍", "Region", 20.89, "#14b8a6"),
    ("💧", "Humidity", 19.36, "#22c55e"),
    ("🌡️", "Temperature", 13.91, "#84cc16"),
    ("🌧️", "Rainfall", 7.96, "#eab308"),
    ("📊", "CO2 Level", 6.37, "#f59e0b"),
    ("💨", "Wind Speed", 5.86, "#f97316"),
]

for icon, name, value, color in fi_data:
    c1, c2, c3 = st.columns([0.5, 2, 1])
    with c1:
        st.markdown(f"<div style='font-size: 1.2rem;'>{icon}</div>", unsafe_allow_html=True)
    with c2:
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; gap: 0.8rem;">
                <span style="color: #e2e8f0; font-size: 0.85rem; width: 110px;">{name}</span>
                <div style="flex: 1; height: 10px; background: rgba(255,255,255,0.06); border-radius: 5px; overflow: hidden;">
                    <div class="fi-bar" style="width: {value}%; height: 100%; background: linear-gradient(90deg, {color}, #00d4aa); border-radius: 5px; box-shadow: 0 0 10px {color};"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with c3:
        st.markdown(
            f"<div style='color: {color}; font-weight: 700; font-family: Space Grotesk; font-size: 0.9rem;'>{value}%</div>",
            unsafe_allow_html=True
        )

# ===== Tech Stack =====
st.markdown("<br><br>", unsafe_allow_html=True)
section_title("🧰 Technology Stack", "Modern tools powering the platform")

t1, t2, t3, t4, t5 = st.columns(5)
with t1:
    st.markdown("**🐍 Python 3.8+**\n\nCore language")
with t2:
    st.markdown("**🤖 scikit-learn**\n\nRandom Forest ML")
with t3:
    st.markdown("**⚡ Streamlit**\n\nWeb framework")
with t4:
    st.markdown("**📊 Plotly**\n\nInteractive charts")
with t5:
    st.markdown("**🐼 pandas/numpy**\n\nData processing")

# ===== Team Teaser =====
st.markdown("<br><br>", unsafe_allow_html=True)
section_title("👥 Built By", "A two-member AI/ML internship team")

tm1, tm2 = st.columns(2)
with tm1:
    st.markdown(
        """
        <div class="team-card">
            <div class="team-avatar">MH</div>
            <h3 style="color: #f0f4f8;">Mohit Yogesh Hedau</h3>
            <p style="color: #00d4aa; font-weight: 600; font-size: 0.85rem;">MACHINE LEARNING LEAD</p>
            <p style="color: #94a3b8; font-size: 0.82rem;">Model development · Training pipeline · Evaluation</p>
            <a href="https://github.com/mohit20678" target="_blank" rel="noopener noreferrer"
               style="display: inline-flex; align-items: center; gap: 0.4rem; margin-top: 1rem;
                      background: rgba(0,212,170,0.12); border: 1px solid rgba(0,212,170,0.5);
                      color: #00d4aa; padding: 0.45rem 0.95rem; border-radius: 8px;
                      font-size: 0.8rem; font-weight: 600; text-decoration: none;">🐙 GitHub Profile</a>
        </div>
        """,
        unsafe_allow_html=True
    )
with tm2:
    st.markdown(
        """
        <div class="team-card">
            <div class="team-avatar">PU</div>
            <h3 style="color: #f0f4f8;">Pranavi Udatha</h3>
            <p style="color: #00d4aa; font-weight: 600; font-size: 0.85rem;">DATA SCIENCE & DOCS</p>
            <p style="color: #94a3b8; font-size: 0.82rem;">Dataset design · Reports · Documentation</p>
            <a href="https://github.com/PranaviUdatha" target="_blank" rel="noopener noreferrer"
               style="display: inline-flex; align-items: center; gap: 0.4rem; margin-top: 1rem;
                      background: rgba(0,212,170,0.12); border: 1px solid rgba(0,212,170,0.5);
                      color: #00d4aa; padding: 0.45rem 0.95rem; border-radius: 8px;
                      font-size: 0.8rem; font-weight: 600; text-decoration: none;">🐙 GitHub Profile</a>
        </div>
        """,
        unsafe_allow_html=True
    )

# ===== CTA =====
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    """
    <div class="cs-card" style="text-align: center; padding: 2.5rem; border-color: rgba(0,212,170,0.4) !important;">
        <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🚀</div>
        <h2 style="background: linear-gradient(90deg, #fff, #00d4aa); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            Ready to Predict Climate Risk?
        </h2>
        <p style="color: #94a3b8; max-width: 550px; margin: 0.8rem auto 1.5rem;">
            Explore the live prediction engine and see how environmental data translates into
            actionable supply chain intelligence in seconds.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns([1, 1.4, 1])
with c2:
    if st.button("🔮 Start Live Prediction", use_container_width=True, key="cta_predict"):
        st.switch_page("pages/1_🔮_Live_Prediction.py")

# ===== Disclaimer & Footer =====
st.markdown("<br><br>", unsafe_allow_html=True)
disclaimer()

st.markdown(
    """
    <div style="text-align: center; color: #64748b; font-size: 0.82rem; padding: 2rem 0;">
        © 2026 ClimateShield AI · AI/ML Internship Project · Mohit Yogesh Hedau & Pranavi Udatha<br>
        <span style="color: #00d4aa;">🌍 Protecting supply chains from climate uncertainty, one prediction at a time.</span>
    </div>
    """,
    unsafe_allow_html=True
)
