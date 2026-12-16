<div align="center">

<img src="assets_banner.gif" alt="ClimateShield AI - Live Climate Risk Intelligence" width="100%"/>

<br>

# 🌍 ClimateShield AI

### **AI-Powered Climate Risk Prediction & Supply Chain Early Warning System**

**A complete full-stack web application — real data, real ML, real-time warnings.**

<br>

[![Live Site](https://img.shields.io/badge/●%20LIVE-Vercel-000000?style=for-the-badge&logo=vercel)](https://climateshield-ai-app.vercel.app/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![HTML5](https://img.shields.io/badge/HTML5-Frontend-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org)
[![CSS3](https://img.shields.io/badge/CSS3-Styling-1572B6?style=for-the-badge&logo=css3&logoColor=white)](https://developer.mozilla.org)
[![JavaScript](https://img.shields.io/badge/JavaScript-UI-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-Model-F79320?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![License](https://img.shields.io/badge/Internship-Project%202026-4F46E5?style=for-the-badge)](https://github.com/mohit20678/ClimateShield-AI)

<br>

### 🚀 [👉 LIVE WEBSITE — CLICK HERE 👈](https://climateshield-ai-app.vercel.app/)

<br>

> *"Climate risk, before the disruption."*

</div>

---

## 🎯 What Is ClimateShield AI?

Supply chains — the journey of a product from raw material to customer — are increasingly disrupted by floods, cyclones, heatwaves and extreme rain. Most businesses react **after** the damage. ClimateShield AI turns **real weather data** into **early warnings**, so businesses can act **before** disruption.

It takes seven environmental inputs (temperature, humidity, rainfall, CO₂, wind, season, region) and instantly returns a **Low / Medium / High** risk classification with confidence, a plain-language explanation and practical supply-chain actions.

---

## 👥 Team — Carbon Crunchers

| Member | Role | GitHub |
|--------|------|--------|
| **Mohit Yogesh Hedau** | Machine Learning Lead — model, training pipeline, full-stack deployment | [@mohit20678](https://github.com/mohit20678) |
| **Pranavi Udatha** | Data Science & Documentation — dataset design, reports, testing | [@PranaviUdatha](https://github.com/PranaviUdatha) |

**Program:** AI/ML Internship 2026 · **1M1B Innovation Journey**

---

## 🛠️ 12 Working Features

<div align="center">

<table>
<tr>
<td align="center" width="25%"><img src="https://img.shields.io/badge/1-Live%20Weather-00d4aa?style=for-the-badge&logo=cloud&logoColor=white"/><br/><b>Real Open-Meteo weather</b><br/><sub>Fetched live for 10 major cities and all 28 states</sub></td>
<td align="center" width="25%"><img src="https://img.shields.io/badge/2-India%20Map-00a896?style=for-the-badge&logo=map&logoColor=white"/><br/><b>Glowing neon map</b><br/><sub>Radar sweep + risk markers</sub></td>
<td align="center" width="25%"><img src="https://img.shields.io/badge/3-Explainable%20AI-ff6b57?style=for-the-badge&logo=brain&logoColor=white"/><br/><b>Why this risk?</b><br/><sub>Plain-language reasoning</sub></td>
<td align="center" width="25%"><img src="https://img.shields.io/badge/4-Risk%20Gauge-f5b942?style=for-the-badge&logo=speedometer&logoColor=black"/><br/><b>Animated gauge</b><br/><sub>Sweeps to risk score</sub></td>
</tr>
</table>

</div>



| # | Feature | What it does |
|---|---------|--------------|
| 1 | 🌡️ **Live Weather Integration** | Fetches real current weather for 10 major cities and all 28 states (capital weather) from Open-Meteo and fills every input automatically |
| 2 | 🗺️ **Interactive India Map** | Glowing neon map with real geographic outline, state divisions, radar sweep and risk-coloured clickable city markers |
| 3 | 🧠 **Explainable AI** | Shows which factor drove each prediction, with importance scores and a plain-language "Why this risk?" sentence |
| 4 | 📦 **Supply Chain Actions** | Practical, risk-specific steps — reroute shipments, buffer stock, find alternate suppliers |
| 5 | 🔮 **What-if Simulator** | See how risk changes as temperature rises (Low → Medium → High) |
| 6 | 🚨 **Early Warning Alerts** | Colour-coded alert banner for Low / Medium / High with clear guidance |
| 7 | 📈 **Historical Trends** | Real monthly temperature & rainfall averages from the dataset |
| 8 | 📊 **Live Risk Board** | All 10 cities' current risk, auto-refreshing every 60 seconds |
| 9 | 🏆 **Risk Leaderboard** | Cities ranked by model confidence with animated bars |
| 10 | 🎯 **Risk Gauge** | Animated semicircular dial that sweeps to the risk score |
| 11 | 🕘 **Prediction History** | Last 5 predictions saved in your browser |
| 12 | 🔗 **Share & Export** | Copy a shareable prediction link + download results as CSV |

**Plus:** Model Fidelity breakdown (real per-class F1 scores) and a **Real Data Proof** section showing unmodified CSV rows and source licence.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | HTML5 · CSS3 · Vanilla JavaScript (no framework) |
| **Backend** | Python · Vercel serverless functions (`http.server` handlers, no web framework) |
| **ML Model** | Random Forest Classifier — 200 trees |
| **Training** | scikit-learn · pandas · NumPy · joblib |
| **Data** | 18,270 real records — Open-Meteo (10,960) + Kaggle Indian Climate Dataset (7,310), both CC BY 4.0 |
| **Hosting** | Vercel — frontend + Python API in one project |
| **Visualisation** | Hand-built SVG map, radar sweep, risk gauge, animated charts |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    BROWSER (Frontend)                       │
│  index.html · style.css · app.js · config.js                │
│  Hero · Prediction · Gauge · Map · Board · Trends · Proof   │
└──────────────────────────┬──────────────────────────────────┘
                           │  fetch('/api/...')
┌──────────────────────────▼──────────────────────────────────┐
│              VERCEL Python Functions (/api)                 │
│  predict · weather · cities · riskboard · trends · metrics  │
│  sample · health · info · options                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┴──────────────────┐
        ▼                                     ▼
┌───────────────────┐              ┌────────────────────────┐
│  Trained Model    │              │   Open-Meteo API       │
│  model.joblib     │              │   (real weather data)  │
│  scaler.joblib    │              │   live + historical    │
│  encoders.joblib  │              └────────────────────────┘
└───────────────────┘
```

**Why Python?** Streamlit was removed. The web interface is real HTML/CSS/JS — Streamlit's frontend was replaced by a hand-built UI. GitHub shows **HTML, CSS, JavaScript and Python** in the language bar.

---

## 📊 Real Data & Honest Metrics

| Item | Detail |
|------|--------|
| **Source** | Open-Meteo Historical Archive API + Kaggle Indian Climate Dataset (2024–2025) |
| **Licence** | CC BY 4.0 for both sources |
| **Records** | 18,270 real daily observations (10,960 Open-Meteo + 7,310 Kaggle) |
| **Coverage** | 10 major cities + all 28 states selectable · model trained on 2022–2025 |
| **Features** | Temperature, humidity, rainfall, CO₂, wind speed, season, region |
| **Live data** | Current weather + hourly and 7-day forecast from Open-Meteo, with source and timestamp |
| **Rule fidelity** | **100%** on 3,654 held-out real records |
| **Per-class F1** | High 1.00 · Low 1.00 · Medium 1.00 |

> ⚠️ **Honest note:** Risk labels are transparent threshold rules applied to **real observed weather** — not disaster records. The 100% measures how well the model reproduces those rules; it is not proof of predicting real disasters. Held-out set: every 5th record (a systematic 80/20 split) with the model refit on the other 80% before measuring — never a random split. Forecast risk applies the same rule to Open-Meteo forecast weather. CO₂ is a fixed annual mean (NOAA 2024), not a live city input. No real-world disruption outcomes or carbon-emission savings are claimed. This is an internship prototype.

---

## 📁 Project Structure

```
ClimateShield-AI/
├── index.html              # Frontend HTML
├── style.css               # Signature gold/coral visual identity
├── app.js                  # Frontend logic (all 12 features)
├── config.js               # API base URL (/api on Vercel)
├── vercel.json             # Vercel functions + rewrites
├── api/
│   ├── predict.py          # Risk prediction + explanation + what-if
│   ├── weather.py          # Live Open-Meteo weather + hourly/7-day forecast
│   ├── riskboard.py        # All 10 cities at once
│   ├── cities.py           # Map coordinates
│   ├── trends.py           # Historical monthly averages
│   ├── metrics.py          # Rule-fidelity metrics on held-out data
│   ├── sample.py           # Raw CSV rows as proof
│   ├── health.py, info.py, options.py, shared.py
│   ├── data/climate_risk_combined.csv
│   └── models/             # model.joblib, scaler.joblib, encoders.joblib
├── tools/
│   ├── dev_server.py       # Local site + API (python tools/dev_server.py)
│   ├── build_combined.py   # Dataset builder
│   └── train_combined.py   # Model training
└── README.md
```

---

## 🚀 Run Locally

```bash
git clone https://github.com/mohit20678/ClimateShield-AI.git
cd ClimateShield-AI

pip install -r api/requirements.txt

# Serve the site and the /api endpoints together
python tools/dev_server.py
# Open http://localhost:3000
```

`tools/dev_server.py` routes `/api/weather`, `/api/predict` and the rest to the
matching `api/*.py` handler, so local behaviour matches Vercel.

---

## 🚀 Deploy

Deployed on **Vercel** — connect the GitHub repo and Vercel auto-detects `vercel.json`. Every `git push` updates the live site automatically.

---

## 🧰 Development Support

Gemini and Claude were used strictly as **development-support tools** — brainstorming, concept clarification, debugging guidance and documentation refinement. The website was designed and built **manually by the team**. The deployed application uses no generative-AI service; all predictions come from the locally trained Random Forest model.

---

<div align="center">

**© 2026 ClimateShield AI · Carbon Crunchers · AI/ML Internship Project**

[![Live](https://img.shields.io/badge/Visit-Live%20Website-000000?style=for-the-badge&logo=vercel)](https://climateshield-ai-app.vercel.app/)

</div>
