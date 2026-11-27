"""
ClimateShield AI - Team & About Page
Team member profiles and project information.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from utils.style import apply_custom_style, disclaimer

# ===== Page Configuration =====
st.set_page_config(
    page_title="Team & About - ClimateShield AI",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_style()

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 🌍 ClimateShield AI")
    st.divider()
    st.markdown("👥 **Team & About**\n\nMeet the team and learn about the project.")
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
st.markdown('<div class="cs-badge">👥 Team & About</div>', unsafe_allow_html=True)
st.title("Meet the Team")
st.markdown(
    "<p style='color: #94a3b8;'>The people behind ClimateShield AI.</p>",
    unsafe_allow_html=True
)

# ===== Team Members =====
st.markdown("<br>", unsafe_allow_html=True)

t1, t2 = st.columns(2)

with t1:
    st.markdown(
        """
        <div class="team-card">
            <div class="team-avatar">MH</div>
            <h2 style="color: #f0f4f8; margin-bottom: 0.25rem;">Mohit Yogesh Hedau</h2>
            <p style="color: #00d4aa; font-weight: 600; margin-bottom: 1rem;">Machine Learning Lead</p>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.7;">
                Designed and implemented the Random Forest classifier, training pipeline,
                feature engineering, and model evaluation. Developed the prediction
                scripts and ensured end-to-end workflow functionality.
            </p>
            <div style="margin-top: 1.5rem; color: #6366f1; font-size: 0.85rem;">
                <strong>Key Contributions:</strong><br>
                • ML model development<br>
                • Training pipeline<br>
                • Feature importance analysis<br>
                • Prediction API
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with t2:
    st.markdown(
        """
        <div class="team-card">
            <div class="team-avatar">PU</div>
            <h2 style="color: #f0f4f8; margin-bottom: 0.25rem;">Pranavi Udatha</h2>
            <p style="color: #00d4aa; font-weight: 600; margin-bottom: 1rem;">Data Science & Documentation</p>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.7;">
                Designed the synthetic data generation methodology, created comprehensive
                dataset documentation, authored project reports, and prepared the
                testing and results documentation for internship submission.
            </p>
            <div style="margin-top: 1.5rem; color: #6366f1; font-size: 0.85rem;">
                <strong>Key Contributions:</strong><br>
                • Dataset generation design<br>
                • Project report writing<br>
                • Dataset documentation<br>
                • Testing reports
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ===== About Project =====
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("## 📖 About ClimateShield AI")
st.markdown(
    """
    <div class="cs-card">
        <h3>🎯 Project Goal</h3>
        <p style="color: #94a3b8; line-height: 1.8;">
            ClimateShield AI is an AI-powered climate risk prediction and supply chain early warning system.
            The project applies machine learning to predict climate-related risks (Low, Medium, High) based on
            environmental factors, enabling businesses to take proactive measures against climate-related
            supply chain disruptions.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="cs-card">
        <h3>🌍 Climate Action Contribution</h3>
        <p style="color: #94a3b8; line-height: 1.8;">
            The system contributes to climate action by applying Artificial Intelligence for climate risk
            prediction, flood and cyclone hazard analysis, supplier risk assessment, and early warnings.
            By enabling data-driven decision-making for supply chain management, the system supports
            climate-resilient operations and sustainability planning.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ===== Project Details Table =====
st.markdown("## 📋 Project Details")

details = {
    "Project Name": "ClimateShield AI - AI-Powered Climate Risk Prediction and Supply Chain Early Warning System",
    "Team Members": "Mohit Yogesh Hedau, Pranavi Udatha",
    "Program": "AI/ML Internship Project 2026",
    "Focus Area": "Climate Action & Supply Chain Resilience",
    "ML Algorithm": "Random Forest Classifier",
    "Dataset": "5,000 synthetic samples",
    "Model Accuracy": "85.10% (on synthetic test data)",
    "Tech Stack": "Python, scikit-learn, pandas, numpy, Streamlit"
}

for key, value in details.items():
    st.markdown(f"**{key}:** {value}")

# ===== Disclaimer =====
st.markdown("<br><br>", unsafe_allow_html=True)
disclaimer()
