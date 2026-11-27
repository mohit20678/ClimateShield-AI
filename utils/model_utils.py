"""
ClimateShield AI - Model Utilities
Loads the trained Random Forest model and provides prediction helpers.
"""

import os
import numpy as np
import pandas as pd
import joblib
import streamlit as st

# Base directory (works both locally and on Streamlit Cloud)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "data", "models")
DATA_PATH = os.path.join(BASE_DIR, "data", "climate_risk_dataset.csv")


@st.cache_resource
def load_model_artifacts():
    """Load model, scaler, encoders and feature names (cached)."""
    model = joblib.load(os.path.join(MODEL_DIR, "random_forest_climate_risk.joblib"))
    scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.joblib"))
    encoders = joblib.load(os.path.join(MODEL_DIR, "label_encoders.joblib"))

    with open(os.path.join(MODEL_DIR, "feature_names.txt"), "r") as f:
        feature_names = [line.strip() for line in f.readlines() if line.strip()]

    return model, scaler, encoders, feature_names


@st.cache_data
def load_dataset():
    """Load the synthetic dataset (cached)."""
    return pd.read_csv(DATA_PATH)


def preprocess_input(temperature, humidity, rainfall, co2_level, wind_speed,
                     season, region, encoders, scaler):
    """Preprocess a single input for prediction."""
    season_encoded = encoders["season"].transform([season])[0]
    region_encoded = encoders["region"].transform([region])[0]

    features = np.array([[
        temperature, humidity, rainfall, co2_level, wind_speed,
        season_encoded, region_encoded
    ]])

    features_scaled = scaler.transform(features)
    return features_scaled


def predict_risk(temperature, humidity, rainfall, co2_level, wind_speed,
                 season, region):
    """Predict climate risk level with probability estimates."""
    model, scaler, encoders, _ = load_model_artifacts()
    features_scaled = preprocess_input(
        temperature, humidity, rainfall, co2_level, wind_speed,
        season, region, encoders, scaler
    )

    prediction = model.predict(features_scaled)[0]
    probabilities = model.predict_proba(features_scaled)[0]

    risk_level = {0: "low", 1: "medium", 2: "high"}[prediction]

    return {
        "risk": risk_level,
        "probabilities": {
            "low": float(probabilities[0]),
            "medium": float(probabilities[1]),
            "high": float(probabilities[2]),
        }
    }


def get_feature_importance():
    """Return feature importance as a sorted DataFrame."""
    model, _, _, feature_names = load_model_artifacts()
    importance = pd.DataFrame({
        "feature": feature_names,
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)
    return importance


def get_seasons():
    _, _, encoders, _ = load_model_artifacts()
    return list(encoders["season"].classes_)


def get_regions():
    _, _, encoders, _ = load_model_artifacts()
    return list(encoders["region"].classes_)
