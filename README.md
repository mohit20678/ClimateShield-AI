# 🌍 ClimateShield AI

**AI-Powered Climate Risk Prediction & Supply Chain Early Warning System**

A complete full-stack web application: real HTML/CSS/JS frontend + Python FastAPI backend, trained on **10,960 real climate records** from Open-Meteo.

> **Live on Vercel** — link added after deployment.

---

## 👥 Team — Carbon Crunchers
- **Mohit Yogesh Hedau** — Machine Learning Lead
- **Pranavi Udatha** — Data Science & Documentation

---

## ✨ What It Does
Enter six real climate conditions (temperature, humidity, rainfall, CO₂, wind, season, region) and get an instant **Low / Medium / High** supply-chain risk signal with confidence and probability bars.

## 🛠️ Tech Stack
| Layer | Technology |
|-------|-----------|
| Frontend | HTML5 · CSS3 · JavaScript |
| Backend | Python · FastAPI (Vercel serverless) |
| Model | Random Forest (200 trees) |
| Data | 10,960 real records — Open-Meteo (10 Indian cities, 2022–2024) |

## 📁 Structure
```
index.html, style.css, app.js, config.js   ← Frontend
api/index.py                                ← Python API (/api/*)
api/models/                                 ← Trained model + scaler + encoders
vercel.json                                 ← Vercel config
```

## ⚠️ Honest Note
Risk labels are transparent threshold rules on observed weather — not validated real-world disruptions. No carbon-emission savings are claimed. Test accuracy: **99.95%** on held-out real data (measures learning the rules).

© 2026 Carbon Crunchers — AI/ML Internship Project
