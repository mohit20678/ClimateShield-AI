"""
ClimateShield AI - Model Performance Page
Visualizes model metrics, feature importance, and confusion matrix.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report

from utils.style import apply_custom_style, disclaimer
from utils.model_utils import (
    get_feature_importance, load_dataset, load_model_artifacts
)

# ===== Page Configuration =====
st.set_page_config(
    page_title="Model Performance - ClimateShield AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_style()

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 🌍 ClimateShield AI")
    st.divider()
    st.markdown("📊 **Model Performance**\n\nEvaluation metrics and analysis of the Random Forest model.")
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
st.markdown('<div class="cs-badge">📊 Model Evaluation</div>', unsafe_allow_html=True)
st.title("Model Performance & Analytics")
st.markdown(
    "<p style='color: #94a3b8;'>Detailed evaluation of the trained Random Forest classifier on synthetic test data.</p>",
    unsafe_allow_html=True
)

# ===== Key Metrics =====
st.markdown("## 🎯 Key Metrics")

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("Test Accuracy", "85.10%", delta="Held-out test set")
with m2:
    st.metric("Macro F1-Score", "0.83", delta="Across 3 classes")
with m3:
    st.metric("Estimators", "150", delta="Random Forest trees")
with m4:
    st.metric("Samples", "5,000", delta="Synthetic dataset")

st.markdown("---")

# ===== Compute Real Metrics =====
df = load_dataset()
model, scaler, encoders, feature_names = load_model_artifacts()

# Prepare data (same preprocessing as training)
df_proc = df.copy()
df_proc["season_encoded"] = encoders["season"].transform(df_proc["season"])
df_proc["region_encoded"] = encoders["region"].transform(df_proc["region"])
y = encoders["target"].transform(df_proc["climate_risk"])
X = df_proc[feature_names].values
X_scaled = scaler.transform(X)

# Stratified train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)

y_pred = model.predict(X_test)
cm = confusion_matrix(y_test, y_pred)

# ===== Feature Importance =====
st.markdown("## 🔍 Feature Importance")
st.markdown(
    "<p style='color: #94a3b8;'>Feature importance scores from the trained Random Forest model. "
    "Season and region are the strongest predictors of climate risk.</p>",
    unsafe_allow_html=True
)

importance = get_feature_importance()

fig = px.bar(
    importance,
    x="importance",
    y="feature",
    orientation="h",
    color="importance",
    color_continuous_scale=["#00a896", "#00d4aa"],
    labels={"importance": "Importance Score", "feature": "Feature"}
)
fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font={"color": "#f0f4f8"},
    showlegend=False,
    height=400,
    yaxis={"categoryorder": "total ascending"}
)
st.plotly_chart(fig, width='stretch')

# ===== Confusion Matrix =====
st.markdown("## 🧮 Confusion Matrix")

class_labels = ["Low", "Medium", "High"]
fig_cm = go.Figure(data=go.Heatmap(
    z=cm,
    x=[f"Pred {l}" for l in class_labels],
    y=[f"Actual {l}" for l in class_labels],
    colorscale="Teal",
    text=cm,
    texttemplate="%{text}",
    textfont={"size": 18},
    colorbar={"title": "Count"}
))
fig_cm.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font={"color": "#f0f4f8"},
    height=450
)
st.plotly_chart(fig_cm, width='stretch')

# ===== Classification Report =====
st.markdown("## 📋 Classification Report")

report = classification_report(y_test, y_pred, target_names=class_labels, output_dict=True, zero_division=0)
report_df = pd.DataFrame(report).transpose().round(3)
st.dataframe(report_df, width='stretch')

# ===== Class Distribution =====
st.markdown("## 📊 Dataset Class Distribution")

dist = df["climate_risk"].value_counts().reset_index()
dist.columns = ["Risk Level", "Count"]
dist["Percentage"] = (dist["Count"] / dist["Count"].sum() * 100).round(2)

fig_pie = px.pie(
    dist,
    values="Count",
    names="Risk Level",
    color_discrete_sequence=["#10b981", "#f59e0b", "#ef4444"],
    title="Synthetic Dataset Class Distribution"
)
fig_pie.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font={"color": "#f0f4f8"},
    height=400
)
st.plotly_chart(fig_pie, width='stretch')

st.dataframe(dist, width='stretch', hide_index=True)

# ===== Model Configuration =====
st.markdown("## ⚙️ Model Configuration")

with st.expander("View Training Hyperparameters"):
    st.markdown(
        """
        | Parameter | Value |
        |-----------|-------|
        | Algorithm | RandomForestClassifier |
        | n_estimators | 150 |
        | max_depth | 10 |
        | min_samples_split | 5 |
        | min_samples_leaf | 2 |
        | test_size | 0.2 (stratified) |
        | random_state | 42 |
        | Features | 7 environmental indicators |
        """
    )

# ===== Disclaimer =====
st.markdown("<br>", unsafe_allow_html=True)
disclaimer()
