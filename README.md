<div align="center">

<img src="assets/hero.svg" alt="ClimateShield AI" width="100%">

[![Open the live app](https://img.shields.io/badge/▶_OPEN_THE_LIVE_APP-f5b942?style=for-the-badge&labelColor=0c0f14)](https://climateshield-ai-app.vercel.app/)

</div>

## ⚡ What you get

| 🌦️ Weather | 💨 Air | 🛡️ Risk | ✅ Action |
|:---:|:---:|:---:|:---:|
| Now, 24 h and 7 days | CPCB AQI (model-based) | Low / Medium / High | Health, transport, logistics |

## 🔄 How it works

<img src="assets/flow.svg" alt="Animated request flowchart" width="100%">

## 🚦 How risk is scored

<img src="assets/risk.svg" alt="Animated risk rules" width="100%">

Simple rules on the live forecast, not a machine-learning prediction.

## 🧰 Built with

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/Vanilla_JS-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Vercel](https://img.shields.io/badge/Vercel-000?style=flat-square&logo=vercel)
![Google Weather](https://img.shields.io/badge/Google_Weather-4285F4?style=flat-square&logo=google&logoColor=white)

<details>
<summary><b>🚀 Run it locally</b></summary>

```bash
npm install -g vercel
# create .env with: GOOGLE_WEATHER_API_KEY=your_key
vercel dev
```
</details>

<details>
<summary><b>🔌 API</b></summary>

```
GET /api/weather?place=Hyderabad
GET /api/weather?lat=17.5993&lon=78.4510
GET /api/weather?lat=17.5993&lon=78.4510&fresh=1   # skip cache
```
</details>

📖 **[Full technical details](docs/DETAILS.md)** (quotas, AQI method, honest limits)

## 👥 Carbon Crunchers

Mohit Yogesh Hedau & Pranavi Udatha · AI/ML Internship Project · 2026

<sub>Includes weather data from Google · <a href="https://maps.google.com">Google Maps</a> · Air quality: CAMS (Copernicus) via Open-Meteo</sub>
