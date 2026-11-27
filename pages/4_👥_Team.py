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
            <div style="margin-top: 1.5rem;">
                <a href="https://github.com/mohit20678" target="_blank" rel="noopener noreferrer"
                   style="display: inline-flex; align-items: center; gap: 0.5rem;
                          background: rgba(0, 212, 170, 0.12); border: 1px solid rgba(0, 212, 170, 0.5);
                          color: #00d4aa; padding: 0.55rem 1.1rem; border-radius: 8px;
                          font-size: 0.85rem; font-weight: 600; text-decoration: none;
                          transition: all 0.3s ease;">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/>
                    </svg>
                    GitHub Profile
                </a>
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
            <div style="margin-top: 1.5rem;">
                <a href="https://github.com/PranaviUdatha" target="_blank" rel="noopener noreferrer"
                   style="display: inline-flex; align-items: center; gap: 0.5rem;
                          background: rgba(0, 212, 170, 0.12); border: 1px solid rgba(0, 212, 170, 0.5);
                          color: #00d4aa; padding: 0.55rem 1.1rem; border-radius: 8px;
                          font-size: 0.85rem; font-weight: 600; text-decoration: none;
                          transition: all 0.3s ease;">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/>
                    </svg>
                    GitHub Profile
                </a>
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

# ===== Portfolio Download =====
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("## 📄 Project Portfolio")
st.markdown(
    "<p style='color: #94a3b8;'>Download the complete 6-page project portfolio PDF "
    "(following the 1M1B Project to Portfolio format).</p>",
    unsafe_allow_html=True
)

portfolio_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "ClimateShield_AI_Project_Portfolio.pdf"
)
if os.path.exists(portfolio_path):
    with open(portfolio_path, "rb") as pdf_file:
        st.download_button(
            label="⬇️ Download Project Portfolio (PDF)",
            data=pdf_file.read(),
            file_name="ClimateShield_AI_Project_Portfolio.pdf",
            mime="application/pdf",
            width='stretch'
        )
else:
    st.caption("Portfolio PDF will be available shortly.")

# ===== Disclaimer =====
st.markdown("<br><br>", unsafe_allow_html=True)
disclaimer()
