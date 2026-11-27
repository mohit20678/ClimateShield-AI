"""
ClimateShield AI - Premium Design System
Modern, animated, glassmorphism styling for a world-class internship project website.
"""

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined');

/* ===== Animated Background Mesh ===== */
.stApp {
    background: linear-gradient(-45deg, #070b12, #0d1520, #0a0e17, #101c2b) !important;
    background-size: 400% 400% !important;
    animation: gradientShift 18s ease infinite;
}

@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Floating glow orbs */
body::before {
    content: '';
    position: fixed;
    width: 600px;
    height: 600px;
    top: -200px;
    right: -150px;
    background: radial-gradient(circle, rgba(0, 212, 170, 0.13), transparent 70%);
    border-radius: 50%;
    z-index: 0;
    pointer-events: none;
    animation: floatOrb1 16s ease-in-out infinite;
}
body::after {
    content: '';
    position: fixed;
    width: 500px;
    height: 500px;
    bottom: -180px;
    left: -120px;
    background: radial-gradient(circle, rgba(99, 102, 241, 0.12), transparent 70%);
    border-radius: 50%;
    z-index: 0;
    pointer-events: none;
    animation: floatOrb2 20s ease-in-out infinite;
}
@keyframes floatOrb1 {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(-60px, 80px) scale(1.15); }
}
@keyframes floatOrb2 {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(70px, -60px) scale(1.1); }
}

/* ===== Typography ===== */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.02em;
}
p, span, div, li, td, th {
    font-family: 'Inter', sans-serif !important;
}

/* ===== Sidebar ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(13, 20, 32, 0.97), rgba(19, 27, 38, 0.97)) !important;
    border-right: 1px solid rgba(0, 212, 170, 0.25) !important;
    box-shadow: 5px 0 30px rgba(0, 0, 0, 0.4);
}
[data-testid="stSidebar"] h2 {
    text-shadow: 0 0 20px rgba(0, 212, 170, 0.5);
}

/* ===== Hero Title with Animated Shine ===== */
.hero-title {
    font-size: clamp(2.6rem, 6vw, 4.8rem) !important;
    font-weight: 700 !important;
    line-height: 1.08 !important;
    background: linear-gradient(90deg, #ffffff 0%, #00d4aa 25%, #7dd3fc 50%, #00d4aa 75%, #ffffff 100%) !important;
    background-size: 200% auto !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    animation: shine 6s linear infinite;
}
@keyframes shine {
    to { background-position: 200% center; }
}

.hero-subtitle {
    font-size: 1.2rem !important;
    color: #a9b8cc !important;
    max-width: 720px;
    line-height: 1.7 !important;
}

/* ===== Animated Badge ===== */
.cs-badge {
    display: inline-block;
    background: linear-gradient(135deg, rgba(0, 212, 170, 0.18), rgba(99, 102, 241, 0.12));
    border: 1px solid rgba(0, 212, 170, 0.6);
    color: #00d4aa;
    padding: 0.45rem 1.1rem;
    border-radius: 50px;
    font-size: 0.85rem;
    font-weight: 600;
    margin-bottom: 1.5rem;
    box-shadow: 0 0 25px rgba(0, 212, 170, 0.2), inset 0 0 15px rgba(0, 212, 170, 0.05);
    animation: pulseGlow 3s ease-in-out infinite;
}
@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 25px rgba(0, 212, 170, 0.2), inset 0 0 15px rgba(0, 212, 170, 0.05); }
    50% { box-shadow: 0 0 40px rgba(0, 212, 170, 0.4), inset 0 0 20px rgba(0, 212, 170, 0.1); }
}

/* ===== Glassmorphism Cards ===== */
.cs-card {
    background: linear-gradient(135deg, rgba(26, 34, 50, 0.75), rgba(19, 27, 38, 0.55)) !important;
    backdrop-filter: blur(16px);
    border: 1px solid rgba(0, 212, 170, 0.2) !important;
    border-radius: 18px !important;
    padding: 1.6rem !important;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
    position: relative;
    overflow: hidden;
}
.cs-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #00d4aa, #6366f1, transparent);
    opacity: 0;
    transition: opacity 0.4s ease;
}
.cs-card:hover {
    border-color: rgba(0, 212, 170, 0.7) !important;
    transform: translateY(-8px);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45), 0 0 35px rgba(0, 212, 170, 0.18);
}
.cs-card:hover::before { opacity: 1; }
.cs-card h3 {
    color: #00d4aa;
    margin-bottom: 0.6rem;
    font-size: 1.15rem;
}

/* ===== Stat Cards with Animated Accent ===== */
.stat-card {
    background: linear-gradient(135deg, rgba(26, 34, 50, 0.85), rgba(19, 27, 38, 0.65)) !important;
    backdrop-filter: blur(12px);
    border: 1px solid rgba(0, 212, 170, 0.25) !important;
    border-radius: 16px !important;
    padding: 1.6rem 1rem !important;
    text-align: center;
    transition: all 0.4s ease !important;
    position: relative;
    overflow: hidden;
}
.stat-card::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0;
    width: 100%; height: 3px;
    background: linear-gradient(90deg, #00d4aa, #6366f1);
    transform: scaleX(0);
    transform-origin: left;
    transition: transform 0.5s ease;
}
.stat-card:hover {
    border-color: #00d4aa !important;
    transform: translateY(-8px) scale(1.02);
    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4), 0 0 25px rgba(0, 212, 170, 0.2);
}
.stat-card:hover::after { transform: scaleX(1); }
.stat-number {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(135deg, #00d4aa, #7dd3fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.stat-label { color: #94a3b8; font-size: 0.85rem; letter-spacing: 0.02em; }

/* ===== Section Headings with Gradient Underline ===== */
.cs-section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.8rem, 3.5vw, 2.6rem);
    font-weight: 700;
    margin-bottom: 0.5rem;
    background: linear-gradient(90deg, #ffffff, #00d4aa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.cs-section-sub {
    color: #8ea0b8;
    font-size: 1rem;
    margin-bottom: 2rem;
}

/* ===== Numbered Pipeline Steps ===== */
.cs-step {
    background: rgba(26, 34, 50, 0.6);
    border: 1px solid rgba(0, 212, 170, 0.2);
    border-radius: 14px;
    padding: 1.4rem;
    transition: all 0.35s ease;
}
.cs-step:hover {
    border-color: #00d4aa;
    transform: translateY(-5px);
    box-shadow: 0 12px 30px rgba(0, 212, 170, 0.15);
}
.cs-step-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 38px; height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, #00d4aa, #00a896);
    color: #071018;
    font-weight: 800;
    font-size: 1.1rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 0 20px rgba(0, 212, 170, 0.35);
}

/* ===== Risk Badges ===== */
.risk-low { background: rgba(16,185,129,0.15); border: 1px solid #10b981; color: #10b981; padding: 0.5rem 1rem; border-radius: 8px; }
.risk-medium { background: rgba(245,158,11,0.15); border: 1px solid #f59e0b; color: #f59e0b; padding: 0.5rem 1rem; border-radius: 8px; }
.risk-high { background: rgba(239,68,68,0.15); border: 1px solid #ef4444; color: #ef4444; padding: 0.5rem 1rem; border-radius: 8px; }

/* ===== Disclaimer ===== */
.disclaimer {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.1), rgba(239, 68, 68, 0.05));
    border: 1px solid rgba(245, 158, 11, 0.35);
    border-radius: 14px;
    padding: 1.1rem 1.4rem;
    color: #cbd5e1;
    font-size: 0.9rem;
    margin-top: 2rem;
    backdrop-filter: blur(10px);
}

/* ===== Buttons with Shine Sweep ===== */
.stButton > button {
    background: linear-gradient(135deg, #00d4aa 0%, #00a896 50%, #6366f1 100%) !important;
    background-size: 200% auto !important;
    color: #04121a !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.7rem 1.6rem !important;
    transition: all 0.4s ease !important;
    box-shadow: 0 5px 20px rgba(0, 212, 170, 0.25) !important;
    animation: buttonShine 5s linear infinite;
}
@keyframes buttonShine { to { background-position: 200% center; } }
.stButton > button:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 12px 35px rgba(0, 212, 170, 0.5) !important;
}

/* ===== Metrics ===== */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(26,34,50,0.7), rgba(19,27,38,0.5)) !important;
    border: 1px solid rgba(0, 212, 170, 0.25) !important;
    border-radius: 14px !important;
    padding: 1rem !important;
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
}
[data-testid="stMetric"]:hover {
    border-color: #00d4aa !important;
    transform: translateY(-3px);
}
[data-testid="stMetricValue"] {
    color: #00d4aa !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

/* ===== Progress bars ===== */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #00d4aa, #6366f1) !important;
}

/* ===== Dividers ===== */
hr { border-color: rgba(0, 212, 170, 0.25) !important; }

/* ===== Expanders ===== */
.streamlit-expanderHeader {
    background: rgba(26, 34, 50, 0.6) !important;
    border: 1px solid rgba(0, 212, 170, 0.2) !important;
    border-radius: 10px !important;
}

/* ===== Team Cards ===== */
.team-card {
    background: linear-gradient(135deg, rgba(26,34,50,0.8), rgba(19,27,38,0.6)) !important;
    backdrop-filter: blur(14px);
    border: 1px solid rgba(0, 212, 170, 0.22) !important;
    border-radius: 20px !important;
    padding: 2rem !important;
    text-align: center;
    transition: all 0.4s ease !important;
}
.team-card:hover {
    border-color: #00d4aa !important;
    transform: translateY(-8px);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45), 0 0 35px rgba(0, 212, 170, 0.2);
}
.team-avatar {
    width: 88px; height: 88px;
    border-radius: 50%;
    background: linear-gradient(135deg, #00d4aa, #6366f1);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.8rem; font-weight: 800; color: #071018;
    margin: 0 auto 1rem;
    box-shadow: 0 0 35px rgba(0, 212, 170, 0.4);
    animation: avatarFloat 4s ease-in-out infinite;
}
@keyframes avatarFloat {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-6px); }
}

/* ===== Dataframe styling ===== */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(0, 212, 170, 0.2);
    border-radius: 12px;
    overflow: hidden;
}

/* ===== Scrollbar ===== */
::-webkit-scrollbar { width: 9px; height: 9px; }
::-webkit-scrollbar-track { background: #0a0e17; }
::-webkit-scrollbar-thumb { background: linear-gradient(#00d4aa, #6366f1); border-radius: 5px; }
::-webkit-scrollbar-thumb:hover { background: #00d4aa; }

/* ===== Focus ===== */
*:focus-visible { outline: 2px solid #00d4aa; outline-offset: 2px; }

/* ===== Animated Grid Overlay ===== */
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(0, 212, 170, 0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 212, 170, 0.035) 1px, transparent 1px);
    background-size: 55px 55px;
    animation: gridPan 20s linear infinite;
    z-index: 0;
    pointer-events: none;
}
@keyframes gridPan {
    0% { background-position: 0 0; }
    100% { background-position: 55px 55px; }
}

/* ===== Entrance Animations (staggered reveal on load) ===== */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(35px); }
    to { opacity: 1; transform: translateY(0); }
}
.cs-card, .stat-card, .cs-step, .team-card {
    animation: fadeInUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) both;
}
/* Stagger using nth-of-type for visual cascade */
.cs-card:nth-of-type(1) { animation-delay: 0.05s; }
.cs-card:nth-of-type(2) { animation-delay: 0.15s; }
.cs-card:nth-of-type(3) { animation-delay: 0.25s; }
.cs-card:nth-of-type(4) { animation-delay: 0.35s; }
.stat-card:nth-of-type(1) { animation-delay: 0.1s; }
.stat-card:nth-of-type(2) { animation-delay: 0.2s; }
.stat-card:nth-of-type(3) { animation-delay: 0.3s; }
.stat-card:nth-of-type(4) { animation-delay: 0.4s; }
.team-card:nth-of-type(1) { animation-delay: 0.15s; }
.team-card:nth-of-type(2) { animation-delay: 0.3s; }

/* ===== Continuous Breathing Glow on Cards ===== */
@keyframes breatheGlow {
    0%, 100% { box-shadow: 0 0 0 rgba(0, 212, 170, 0); }
    50% { box-shadow: 0 0 22px rgba(0, 212, 170, 0.12); }
}
.cs-card, .team-card { animation: fadeInUp 0.7s both, breatheGlow 5s ease-in-out infinite 1s; }

/* ===== Live Pulsing Dot in Badge ===== */
.cs-badge::before {
    content: '';
    display: inline-block;
    width: 8px; height: 8px;
    margin-right: 8px;
    border-radius: 50%;
    background: #00d4aa;
    box-shadow: 0 0 10px #00d4aa;
    animation: livePulse 1.6s ease-in-out infinite;
}
@keyframes livePulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.35; transform: scale(0.7); }
}

/* ===== Animated Feature Importance Bars ===== */
@keyframes barFill {
    from { transform: scaleX(0); }
    to { transform: scaleX(1); }
}
.fi-bar {
    transform-origin: left;
    animation: barFill 1.2s cubic-bezier(0.16, 1, 0.3, 1) both;
}

/* ===== Animated Gradient Text Shimmer on Section Titles ===== */
.cs-section-title {
    background: linear-gradient(90deg, #ffffff, #00d4aa, #7dd3fc, #00d4aa) !important;
    background-size: 200% auto !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    animation: shine 7s linear infinite !important;
}

/* ===== Rotating conic glow behind hero (subtle) ===== */
@keyframes slowSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0,0,0,0); }

/* ===== Custom Gradient Page Titles ===== */
h1[data-testid="stHeader"], .stTitle {
    background: linear-gradient(90deg, #ffffff, #00d4aa) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
}

/* ===== Polished Sliders ===== */
[data-testid="stSlider"] .stSliderThumb {
    box-shadow: 0 0 14px rgba(0, 212, 170, 0.75) !important;
    border: 2px solid #ffffff !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}
[data-testid="stSlider"] .stSliderThumb:hover {
    transform: scale(1.25) !important;
    box-shadow: 0 0 22px rgba(0, 212, 170, 1) !important;
}
[data-testid="stSlider"] [data-testid="stSliderTrack"] {
    background: rgba(255, 255, 255, 0.08) !important;
}

/* ===== Polished Selectboxes ===== */
[data-testid="stSelectbox"] > div > div {
    border: 1px solid rgba(0, 212, 170, 0.35) !important;
    border-radius: 10px !important;
    transition: all 0.3s ease !important;
}
[data-testid="stSelectbox"] > div > div:hover {
    border-color: #00d4aa !important;
    box-shadow: 0 0 18px rgba(0, 212, 170, 0.2) !important;
}

/* ===== Polished Expanders ===== */
.streamlit-expanderHeader {
    font-weight: 600 !important;
    color: #00d4aa !important;
}

/* ===== Animated Alert Boxes ===== */
[data-testid="stAlert"] {
    border-radius: 12px !important;
    border: 1px solid rgba(0, 212, 170, 0.25) !important;
    animation: fadeInUp 0.6s ease both !important;
}

/* ===== Animated Prediction Result Glow ===== */
@keyframes resultPop {
    0% { opacity: 0; transform: scale(0.94) translateY(20px); }
    60% { opacity: 1; transform: scale(1.02) translateY(0); }
    100% { opacity: 1; transform: scale(1) translateY(0); }
}
.result-card {
    animation: resultPop 0.7s cubic-bezier(0.16, 1, 0.3, 1) both !important;
}
@keyframes iconFloat {
    0%, 100% { transform: translateY(0) scale(1); }
    50% { transform: translateY(-10px) scale(1.08); }
}
.result-icon {
    animation: iconFloat 2.5s ease-in-out infinite !important;
}

/* ===== Metric Value Glow on Hover ===== */
[data-testid="stMetric"]:hover [data-testid="stMetricValue"] {
    text-shadow: 0 0 16px rgba(0, 212, 170, 0.6) !important;
}

/* ===== Fix icon font ligature glitch (keyboard_double text) ===== */
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapseButton"] * {
    font-family: 'Material Symbols Outlined' !important;
}
/* Hide any raw ligature text that leaks through */
.material-symbols-outlined {
    font-family: 'Material Symbols Outlined' !important;
    font-weight: normal;
    font-style: normal;
    line-height: 1;
    letter-spacing: normal;
    text-transform: none;
    white-space: nowrap;
    word-wrap: normal;
    direction: ltr;
}

/* ===== Reduced Motion ===== */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}
</style>
"""


def apply_custom_style():
    """Apply the premium custom CSS styling."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def stat_card(number, label):
    """Render an animated stat card."""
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
    """Render a gradient section title."""
    st.markdown(
        f"""
        <div style="margin-top: 1.5rem;">
            <div class="cs-section-title">{title}</div>
            <div class="cs-section-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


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
