<div align="center">

# 🌍 ClimateShield AI

### Live weather, air-quality insights & climate-risk early warnings

**Turn live environmental data into clear, practical decisions for a selected location.**

<p>
  <a href="https://climateshield-ai-app.vercel.app/"><strong>🚀 Open Live Demo</strong></a>
  &nbsp;·&nbsp;
  <a href="#-how-it-works">How it works</a>
  &nbsp;·&nbsp;
  <a href="#-run-locally">Run locally</a>
</p>

![Workflow animation](assets/climateshield-workflow.gif)

<p>
  <img src="https://img.shields.io/badge/Status-Live-16a085?style=for-the-badge" alt="Live status">
  <img src="https://img.shields.io/badge/Frontend-Vanilla%20JS-f0db4f?style=for-the-badge&logo=javascript&logoColor=222" alt="Vanilla JavaScript">
  <img src="https://img.shields.io/badge/Backend-Python-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Deploy-Vercel-black?style=for-the-badge&logo=vercel" alt="Vercel">
</p>

</div>

---

## ⚡ What does it do?

ClimateShield gives you a live environmental snapshot for **your current location or any place you search**.

| 🌦️ Live conditions | 🌫️ Air quality | ⚠️ Early warnings |
|---|---|---|
| Current weather + 24-hour and 7-day forecasts | Indicative CPCB-style AQI calculated from CAMS model data | Rule-based risk levels with practical next steps |

### At a glance

- 📍 Detects your location or lets you search for a village, town or city.
- 🌡️ Shows current conditions and a 24-hour outlook.
- 📅 Displays a 7-day forecast.
- 🌫️ Calculates an indicative National AQI using pollutant data and CPCB breakpoints.
- 🚚 Gives separate precautions for **Health, Transport and Logistics**.
- 🔄 Refreshes weather data automatically every 5 minutes.
- 🧭 Explains why a risk level was triggered, instead of showing an unexplained score.

> **Important:** Future risk is calculated using a documented threshold-based rule engine. It is not a trained machine-learning forecast, and it cannot guarantee that an event will occur. The AQI is calculated from CAMS model data, not a reading from a nearby CPCB monitoring station.

---

## 🔁 How it works

The flowchart below is rendered by GitHub using Mermaid. It is a readable project flow, not a live data feed.

```mermaid
flowchart TD
    A([📍 Choose a location]) --> B{Location method}
    B -->|Browser GPS| C[Get coordinates]
    B -->|Search a place| D[Google Geocoding API]
    D --> C

    C --> E[Google Weather API]
    E --> F[Current conditions]
    E --> G[24-hour forecast]
    E --> H[7-day forecast]

    C --> I[Open-Meteo Air Quality API]
    I --> J[CAMS pollutant model data]
    J --> K[Calculate indicative CPCB AQI]

    F --> L[Transparent risk rules]
    G --> L
    H --> L
    K --> M[Health · Transport · Logistics precautions]
    L --> N[Risk level + reasons + suggested action]
    M --> O([🌍 ClimateShield dashboard])
    N --> O
```

### What happens behind the scenes?

1. **Choose a place** — use browser location, search, or a shared URL containing coordinates.
2. **Fetch weather** — the backend requests current conditions and forecast data from Google Weather.
3. **Check air quality** — CAMS pollutant data is converted into an indicative AQI using CPCB breakpoints.
4. **Evaluate risk** — transparent thresholds check heat, rain, wind and humidity.
5. **Show useful guidance** — the dashboard displays the risk drivers and practical precautions.

---

## 🧩 Main features

<details>
<summary><strong>🌦️ Live weather dashboard</strong></summary>

- Current temperature and feels-like temperature
- Humidity, rain chance, wind, gusts and cloud cover
- Pressure, UV, visibility, sunrise and sunset
- Interactive next-24-hours temperature curve
- Seven-day forecast cards
- Automatic refresh every five minutes, with a manual refresh option

</details>

<details>
<summary><strong>🌫️ Air quality & precautions</strong></summary>

- Indicative National AQI calculated from CAMS modelled pollutant values
- Pollutant averages and sub-indices
- CPCB category and health-effect information
- Separate precaution cards for Health, Transport and Logistics
- Weather-based precautions remain available if the air-quality service is unavailable

</details>

<details>
<summary><strong>⚠️ Explainable future-risk checks</strong></summary>

The app checks the forecast against these thresholds:

| Factor | Elevated (+1) | Severe (+2) |
|---|---:|---:|
| Temperature | ≥ 37 °C | ≥ 42 °C |
| Rain | ≥ 30 mm | ≥ 100 mm |
| Wind / gust | ≥ 25 km/h | ≥ 45 km/h |
| Humidity | > 85% (+1) | — |

- **0 points:** Low
- **1 point:** Medium
- **2 or more points:** High
- Score = 25 × points, capped at 100.
- The dashboard shows the reasons and a practical action for the strongest risk driver.

</details>

---

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, Vanilla JavaScript |
| Backend | Python serverless functions |
| Hosting | Vercel |
| Weather | Google Weather API |
| Place search | Google Geocoding API v4 |
| Air quality | Open-Meteo Air Quality API (CAMS data) |
| AQI method | CPCB National AQI breakpoints |
| Charts | Custom SVG |
| Python dependencies | Standard library only |

---

## 🚀 Run locally

### 1. Clone the repository

```bash
git clone https://github.com/mohit20678/ClimateShield-AI.git
cd ClimateShield-AI
```

### 2. Install the Vercel CLI

```bash
npm install -g vercel
```

### 3. Configure the API key

Create a local `.env` file:

```env
GOOGLE_WEATHER_API_KEY=your_google_weather_api_key
```

You can also set it for the current PowerShell session:

```powershell
$env:GOOGLE_WEATHER_API_KEY = "your_google_weather_api_key"
```

Enable **Google Weather API** and **Geocoding API** for the key. Never commit your real key to GitHub.

### 4. Start the project

```bash
vercel dev
```

Open the local URL printed by Vercel.

---

## 🔌 API

### `GET /api/weather`

You can request data using a place name:

```text
/api/weather?place=Hyderabad%2C%20India
```

Or coordinates:

```text
/api/weather?lat=17.5993&lon=78.4510
```

Force a fresh current-weather lookup:

```text
/api/weather?lat=17.5993&lon=78.4510&fresh=1
```

The response includes location details, current weather, hourly and daily forecasts, air quality, precautions, risk summaries, source attribution and cache information.

---

## 📁 Project structure

```text
ClimateShield-AI/
├── api/
│   ├── weather.py       # Weather endpoint
│   ├── shared.py        # Shared helpers and risk rules
│   ├── air_quality.py   # CAMS data, AQI and precautions
│   └── requirements.txt
├── assets/
│   └── climateshield-workflow.gif
├── app.js               # Frontend behaviour and rendering
├── index.html           # Dashboard structure
├── style.css            # Styling, responsive layout and motion
├── config.js            # API base URL
├── vercel.json          # Vercel routing
└── .env.example         # Environment variable template
```

---

## 📌 Data sources & limitations

- **Weather and forecasts:** Google Weather API.
- **Place search:** Google Geocoding API v4.
- **Air quality:** CAMS model data delivered through Open-Meteo.
- **AQI:** calculated using CPCB National AQI breakpoints.

The CAMS model is not a street-level monitoring station. Local conditions can differ from the model estimate. Risk levels are forecast-based indicators using simple, visible thresholds—not guarantees or medical advice.

Please retain the visible Google Weather / Google Maps attribution when reusing or deploying this project, and review the providers' terms for your use case.

---

## 👥 Team

**Carbon Crunchers**  
Mohit Yogesh Hedau · Pranavi Udatha  
AI/ML Internship Project · 2026

---

<div align="center">

### 🌱 Explore the live dashboard

**[ClimateShield AI — Open the live app](https://climateshield-ai-app.vercel.app/)**

*Understand the conditions. See the risks. Prepare with clarity.*

</div>
