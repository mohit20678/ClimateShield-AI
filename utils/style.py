"""
ClimateShield AI - Premium Design System
Custom styling is stored in assets/css/style.css and injected at runtime.
"""

import os
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_PATH = os.path.join(BASE_DIR, "style.css")


def apply_custom_style():
    """Load and inject the custom CSS stylesheet."""
    try:
        with open(CSS_PATH, "r", encoding="utf-8") as f:
            css = f.read()
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.markdown("<style>/* stylesheet missing */</style>", unsafe_allow_html=True)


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
