"""
ClimateShield AI - Python API for Vercel (FastAPI ASGI app).
Vercel loads `app` from this file and serves it at /api/*.
"""

import os
import numpy as np
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(BASE, "models")

model = joblib.load(os.path.join(MODELS, "model.joblib"))
scaler = joblib.load(os.path.join(MODELS, "scaler.joblib"))
encoders = joblib.load(os.path.join(MODELS, "encoders.joblib"))

app = FastAPI(title="ClimateShield AI API", version="2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class PredictIn(BaseModel):
    temperature: float = Field(..., ge=-20, le=60)
    humidity: float = Field(..., ge=0, le=100)
    rainfall: float = Field(..., ge=0, le=600)
    co2_level: float = Field(..., ge=380, le=500)
    wind_speed: float = Field(..., ge=0, le=120)
    season: str
    region: str


@app.get("/api/health")
@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": True}


@app.get("/api/options")
@app.get("/options")
def options():
    return {"seasons": list(encoders["season"].classes_), "regions": list(encoders["region"].classes_)}


@app.get("/api/info")
@app.get("/info")
def info():
    return {
        "model": "Random Forest (200 trees)",
        "data": "18,270 real records: Open-Meteo + Kaggle",
        "classes": list(encoders["target"].classes_),
        "note": "Rule-based labels on real weather. Prototype, not validated on disruptions.",
    }


@app.post("/api/predict")
@app.post("/predict")
def predict(p: PredictIn):
    try:
        s = encoders["season"].transform([p.season])[0]
        r = encoders["region"].transform([p.region])[0]
    except ValueError:
        raise HTTPException(status_code=400, detail="Unknown season or region")

    x = np.array([[p.temperature, p.humidity, p.rainfall, p.co2_level, p.wind_speed, s, r]])
    x = scaler.transform(x)
    pred = model.predict(x)[0]
    probs = model.predict_proba(x)[0]
    labels = list(encoders["target"].classes_)

    return {
        "risk": labels[pred],
        "probabilities": {labels[i]: round(float(probs[i]), 4) for i in range(len(labels))},
        "confidence": round(float(max(probs)), 4),
    }
