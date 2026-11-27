"""
ClimateShield AI - Custom Styling
Injects custom CSS for a polished, boombastic dark theme.
"""

import streamlit as st


CUSTOM_CSS = """
<style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global */
    .stApp {
        background: linear-gradient(135deg, #0a0e17 0%, #131b26 100%);
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
    }

    p, span, div {
        font-family: 'Inter', sans-serif !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1420 0%, #131b26 100%) !important;
        border-right: 1px solid #2a3a52;
    }

    [data-testid="stSidebar"] .stMarkdown {
        color: #94a3b8;
    }

    /* Cards */
    .cs-card {
        background: rgba(26, 34, 50, 0.8);
        border: 1px solid #2a3a52;
        border-radius: 16px;
        padding: 1.5rem;
        transition: all 0.3s ease;
        margin-bottom: 1rem;
    }

    .cs-card:hover {
        border-color: #00d4aa;
        transform: translateY(-4px);
        box-shadow: 0 12px 30px rgba(0, 212, 170, 0.15);
    }

    .cs-card h3 {
        color: #00d4aa;
        margin-bottom: 0.5rem;
    }

    /* Hero */
    .hero-title {
        font-size: clamp(2.5rem, 6vw, 4.5rem) !important;
        font-weight: 700 !important;
        background: linear-gradient(135deg, #f0f4f8 0%, #00d4aa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.1 !important;
        margin-bottom: 1rem !important;
    }

    .hero-subtitle {
        font-size: 1.3rem !important;
        color: #94a3b8 !important;
        max-width: 700px;
    }

    /* Badge */
    .cs-badge {
        display: inline-block;
        background: rgba(0, 212, 170, 0.1);
        border: 1px solid #00d4aa;
        color: #00d4aa;
        padding: 0.4rem 1rem;
        border-radius: 50px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 1.5rem;
    }

    /* Stat cards */
    .stat-card {
        background: linear-gradient(135deg, rgba(26, 34, 50, 0.9), rgba(19, 27, 38, 0.9));
        border: 1px solid #2a3a52;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
    }

    .stat-card:hover {
        border-color: #00d4aa;
        transform: translateY(-5px);
    }

    .stat-number {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.2rem;
        font-weight: 700;
        color: #00d4aa;
    }

    .stat-label {
        color: #94a3b8;
        font-size: 0.85rem;
    }

    /* Risk badges */
    .risk-low {
        background: rgba(16, 185, 129, 0.15);
        border: 1px solid #10b981;
        color: #10b981;
        padding: 0.5rem 1rem;
        border-radius: 8px;
    }

    .risk-medium {
        background: rgba(245, 158, 11, 0.15);
        border: 1px solid #f59e0b;
        color: #f59e0b;
        padding: 0.5rem 1rem;
        border-radius: 8px;
    }

    .risk-high {
        background: rgba(239, 68, 68, 0.15);
        border: 1px solid #ef4444;
        color: #ef4444;
        padding: 0.5rem 1rem;
        border-radius: 8px;
    }

    /* Disclaimer box */
    .disclaimer {
        background: rgba(245, 158, 11, 0.08);
        border: 1px solid rgba(245, 158, 11, 0.3);
        border-radius: 10px;
        padding: 1rem 1.25rem;
        color: #cbd5e1;
        font-size: 0.9rem;
        margin-top: 2rem;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #00d4aa 0%, #00a896 100%) !important;
        color: #0a0e17 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 212, 170, 0.4);
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background: rgba(26, 34, 50, 0.6);
        border: 1px solid #2a3a52;
        border-radius: 12px;
        padding: 1rem;
    }

    [data-testid="stMetricValue"] {
        color: #00d4aa !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }

    /* Progress bars */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #00d4aa, #00a896) !important;
    }

    /* Divider */
    hr {
        border-color: #2a3a52 !important;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(26, 34, 50, 0.6) !important;
        border-radius: 8px !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #0a0e17;
    }
    ::-webkit-scrollbar-thumb {
        background: #2a3a52;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #00d4aa;
    }

    /* Team member card */
    .team-card {
        background: rgba(26, 34, 50, 0.8);
        border: 1px solid #2a3a52;
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    .team-card:hover {
        border-color: #00d4aa;
        transform: translateY(-4px);
    }
    .team-avatar {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        background: linear-gradient(135deg, #00d4aa, #6366f1);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.8rem;
        font-weight: 700;
        color: #0a0e17;
        margin: 0 auto 1rem;
    }
</style>
"""


def apply_custom_style():
    """Apply the custom CSS styling."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def stat_card(number, label):
    """Render a stat card."""
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-number">{number}</div>
            <div class="stat-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_title(title, subtitle=""):
    """Render a section title."""
    st.markdown(f"### {title}", unsafe_allow_html=False)
    if subtitle:
        st.caption(subtitle)


def disclaimer():
    """Render the standard disclaimer."""
    st.markdown(
        """
        <div class="disclaimer">
        ⚠️ <strong>Important Notice:</strong> This prototype uses <strong>synthetic demonstration data</strong>
        for internship submission purposes only. The model has not been validated on real-world climate data.
        No carbon-emission savings or measured real-world impact is claimed.
        This system is intended for evaluation and educational purposes only.
        </div>
        """,
        unsafe_allow_html=True
    )
