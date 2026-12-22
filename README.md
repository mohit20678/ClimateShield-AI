<div align="center">

<img src="assets/hero.svg" alt="ClimateShield AI: live weather and early risk" width="100%">

### Live weather, air-quality insights & climate-risk early warnings

**Turn live environmental data into clear, practical decisions for a selected location.**

<p>
  <a href="https://climateshield-ai-app.vercel.app/"><strong>🚀 Open Live Demo</strong></a>
  &nbsp;·&nbsp;
  <a href="#-how-it-works">How it works</a>
  &nbsp;·&nbsp;
  <a href="#-risk-engine">Risk engine</a>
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

## 📑 Contents

[What it does](#-what-does-it-do) · [How it works](#-how-it-works) · [Features](#-main-features) · [Risk engine](#-risk-engine) · [Air quality](#-air-quality-engine) · [Precautions](#-precautions-engine) · [Caching & quota](#-caching--quota) · [Tech stack](#-tech-stack) · [Run locally](#-run-locally) · [Deploy](#-deploy-on-vercel) · [API](#-api) · [Structure](#-project-structure) · [Limitations](#-data-sources--limitations) · [FAQ](#-faq) · [Team](#-team)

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
- 🔗 Keeps the selected place in the URL, so any view can be shared or bookmarked.

> **Important:** Future risk is calculated using a documented threshold-based rule engine. It is not a trained machine-learning forecast, and it cannot guarantee that an event will occur. The AQI is calculated from CAMS model data, not a reading from a nearby CPCB monitoring station.

---

## 🔁 How it works

### Request flow (animated)

Follow the coral dot: it travels the same path a real request takes through the project. This is a looping illustration, not a live data feed.

<img src="assets/flow.svg" alt="Animated request flowchart" width="100%">

### Decision flowchart

The chart below is rendered by GitHub using Mermaid.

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

### One request, step by step

```mermaid
sequenceDiagram
    autonumber
    actor U as You
    participant B as Browser (app.js)
    participant A as /api/weather (Python)
    participant C as Cache
    participant G as Google Weather + Geocoding
    participant O as Open-Meteo (CAMS)

    U->>B: Open page / search a place
    B->>A: GET /api/weather?lat=..&lon=..
    A->>C: Response cached (250 s)?
    alt cache hit
        C-->>A: Reuse payload
    else cache miss or fresh=1
        opt place name given
            A->>G: Geocode place
            G-->>A: lat, lon
        end
        A->>G: Current + hourly + daily
        G-->>A: Weather data
        A->>O: Hourly pollutants
        O-->>A: CAMS values
        A->>A: Risk rules, CPCB AQI, precautions
        A->>C: Store payload
    end
    A-->>B: JSON
    B-->>U: Dashboard, refreshed every 5 min
```

### What happens behind the scenes?

1. **Choose a place** — use browser location, search, or a shared URL containing coordinates.
2. **Fetch weather** — the backend requests current conditions and forecast data from Google Weather.
3. **Check air quality** — CAMS pollutant data is converted into an indicative AQI using CPCB breakpoints.
4. **Evaluate risk** — transparent thresholds check heat, rain, wind and humidity.
5. **Show useful guidance** — the dashboard displays the risk drivers and practical precautions.
6. **Stay fresh** — the page quietly refreshes every 5 minutes and pauses while the tab is hidden.

---

## 🧩 Main features

<details open>
<summary><strong>📍 Location & search</strong></summary>

- With no place in the URL, the page asks the browser for your location first and shows **“Your location”**.
- If location is blocked, it falls back to a default place with a short note. A late “Allow” still switches to your location unless you already searched.
- Search any village, town, city or address, tap a quick-pick chip, or use **Use my location**.
- `?place=...` or `?lat=..&lon=..` in the URL skips the location request.

</details>

<details>
<summary><strong>🌦️ Live weather dashboard</strong></summary>

- Current temperature and feels-like temperature
- Humidity, rain chance, wind, gusts and cloud cover
- Pressure, UV, visibility, sunrise and sunset
- Interactive next-24-hours temperature curve with rain-chance bars and risk-coloured dots
- Seven-day forecast cards with a temperature range bar
- Place-local “Updated …” time (with seconds) and a live countdown to the next update

</details>

<details>
<summary><strong>🔄 Auto-refresh & Refresh now</strong></summary>

- Every 5 minutes the page silently fetches fresh data: no blank screen, no scroll jump, no replayed animations.
- If a refresh fails, the last good weather stays on screen with a soft note and it retries 5 minutes later.
- **Refresh now** sends `&fresh=1`, which skips the server and edge caches and asks Google for current conditions again.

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

- An alert banner, a **Next 24 hours** card, a **Next 7 days** card and seven day-by-day risk cards
- Every card gives plain reasons and one practical action
- The full rule table is shown on the page, so anyone can verify a result by hand

</details>

---

## 🚦 Risk engine

<img src="assets/risk.svg" alt="Animated risk rules" width="100%">

For the next 24 hours every hour is checked. For the 7-day view every daily forecast is checked.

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
- Wind uses whichever is higher: average speed or gust.
- The 24-hour view uses hourly temperature and rain amount. The 7-day view uses the daily high and daily rain total.

```mermaid
flowchart LR
    A[Forecast values] --> B[Heat points]
    A --> C[Rain points]
    A --> D[Wind points]
    A --> E[Humidity point]
    B & C & D & E --> F{Total points}
    F -->|0| G[🟢 Low]
    F -->|1| H[🟡 Medium]
    F -->|2 or more| I[🔴 High]
```

### Worked example

> *Illustrative values, not a real reading.* A forecast hour shows **38 °C**, **0 mm** rain, **30 km/h** gusts and **60%** humidity.

| Driver | Value | Points |
|---|---|---:|
| Heat | 38 °C (≥ 37) | +1 |
| Rain | 0 mm | 0 |
| Wind | 30 km/h (≥ 25) | +1 |
| Humidity | 60% | 0 |
| **Total** | | **2 → 🔴 High, score 50** |

When several drivers fire, the suggested action follows the strongest one. A tie is broken in this order: **rain → heat → wind → humidity**. Here that gives the heat action.

| Main driver | Suggested supply-chain action |
|---|---|
| 🌧️ Rain | Move stock away from flood-prone routes and low-lying storage, and keep a backup route ready. |
| 🔥 Heat | Protect heat-sensitive stock and move loading or deliveries to cooler hours. |
| 💨 Wind | Pause open-road or coastal shipments and secure outdoor loading areas until winds ease. |
| 💧 Humidity | Use dry, sealed storage and moisture-proof packaging for sensitive goods. |

**Honest limits:** this is an early-warning check built on a forecast, not a promise that a flood, heatwave or wind event will happen. Treat it as a heads-up to prepare.

---

## 🌫️ Air quality engine

Air quality comes from the **Open-Meteo Air Quality API**, which serves **CAMS** (Copernicus Atmosphere Monitoring Service) model data. It needs no API key.

```mermaid
flowchart LR
    A[Hourly CAMS pollutants] --> B[Rolling averages]
    B --> C[Sub-index per pollutant, 0 to 500]
    C --> D[Highest sub-index = AQI]
    D --> E[Category + health effect]
```

### Averaging windows

| Pollutant | Average used | Unit |
|---|---|---|
| PM2.5, PM10, NO₂, SO₂, NH₃ | 24-hour rolling | µg/m³ |
| O₃ | 8-hour rolling | µg/m³ |
| CO | 8-hour rolling | mg/m³ (converted from µg/m³) |

At least **3 pollutants** must have enough data (75% of the averaging window) before an AQI is shown. Ammonia is often missing from the model and is skipped when absent. Lead is not available from CAMS and is skipped.

### CPCB breakpoints used

Concentration at each AQI anchor. Values in between are interpolated linearly, and values above the last point are capped at 500.

| Pollutant | AQI 0 | 50 | 100 | 200 | 300 | 400 | 500 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PM2.5 | 0 | 30 | 60 | 90 | 120 | 250 | 500 |
| PM10 | 0 | 50 | 100 | 250 | 350 | 430 | 600 |
| NO₂ | 0 | 40 | 80 | 180 | 280 | 400 | 600 |
| SO₂ | 0 | 40 | 80 | 380 | 800 | 1600 | 2400 |
| CO (mg/m³) | 0 | 1 | 2 | 10 | 17 | 34 | 50 |
| O₃ | 0 | 50 | 100 | 168 | 208 | 748 | 1000 |
| NH₃ | 0 | 200 | 400 | 800 | 1200 | 1800 | 2400 |

*Example:* a 24-hour PM2.5 average of 75 µg/m³ sits halfway between 60 (AQI 100) and 90 (AQI 200), so its sub-index is **150**. If no other pollutant scores higher, the AQI is 150 (Moderate).

### Categories

| AQI | Category | Official health effect |
|---|---|---|
| 0–50 | 🟢 Good | Minimal impact. |
| 51–100 | 🟩 Satisfactory | May cause minor breathing discomfort to sensitive people. |
| 101–200 | 🟨 Moderate | May cause breathing discomfort to people with lung disease such as asthma, and discomfort to people with heart disease, children and older adults. |
| 201–300 | 🟧 Poor | May cause breathing discomfort to people on prolonged exposure, and discomfort to people with heart disease. |
| 301–400 | 🟥 Very Poor | May cause respiratory illness on prolonged exposure; more pronounced in people with lung and heart diseases. |
| 401–500 | 🟫 Severe | May cause respiratory impact even on healthy people, and serious impacts on people with lung or heart disease. |

### Why this is not “99.9% accurate”

CAMS is a **model on a grid of about 45 km** outside Europe, not a monitor at the street corner. On a traffic-heavy road, or during a sudden dust or fire event, the model value can differ from the nearest station. The page labels the number **“calculated CPCB AQI”** and states that it is **model-based and indicative**. For official station readings in India, check the CPCB Air Quality Portal.

---

## ✅ Precautions engine

Precautions are plain-language **rules**, not machine learning and not medical advice. They combine the AQI category, the current reading and the next 24 hours of forecast, and give each group a level: **Routine**, **Take care** or **Act now**.

| Group | Looks at | Example triggers |
|---|---|---|
| 🧑‍⚕️ **Health** | AQI category, feels-like temperature, UV, humidity | AQI Moderate or worse; heat ≥ 37 / 42 °C; UV ≥ 6 / 11; humidity > 85% with heat ≥ 30 °C |
| 🚗 **Transport** | Rain, wind, visibility, AQI | Rain ≥ 30 / 100 mm, or rain chance ≥ 60%; wind ≥ 25 / 45 km/h; visibility < 3 km; AQI ≥ 101 |
| 📦 **Logistics** | Rain, heat, wind, humidity, AQI | Rain ≥ 30 / 100 mm; heat ≥ 37 / 42 °C; wind ≥ 25 / 45 km/h; humidity > 85%; AQI ≥ 101 |

If the air-quality lookup fails or has too little data, the AQI card shows a short “temporarily unavailable” message, weather and risk are unaffected, and the precautions fall back to weather data only.

---

## 💾 Caching & quota

Google bills each endpoint call separately, so a naive refresh would make 3 calls every 5 minutes. Short sub-caches keep it near **1 call per refresh**.

| Data | Cache | Why |
|---|---|---|
| Finished response | 250 s in memory, 270 s at the Vercel edge | One genuinely new reading per 5-minute refresh |
| Current conditions | Fetched on every refresh | The live temperature must match Google |
| Hourly forecast | Rest of the place's local hour | The list always starts at the current hour |
| Daily forecast | Up to 3 h, never past local midnight | Forecast days change at midnight |
| Geocoding | 24 h per warm instance | A place name rarely changes coordinates |
| Air quality | 30 min per place | CAMS updates hourly |

- Errors (bad place, missing key, service down) are never cached.
- **Refresh now** (`&fresh=1`) skips the response caches and replies with `Cache-Control: no-store`.
- One place open 24/7 is about **9,600 weather calls a month**, inside Google's 10,000 free allowance. Two or more always-on places go past it.
- With a **Maps Demo Key** the limit is **100 requests/day per API**. A page left open for many hours reaches it and shows a “request limit reached” message until the next day.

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

Or set it for the current PowerShell session:

```powershell
$env:GOOGLE_WEATHER_API_KEY = "your_google_weather_api_key"
```

Enable **Google Weather API** and **Geocoding API** for the key. Never commit your real key to GitHub.

### 4. Start the project

```bash
vercel dev
```

Open the local URL printed by Vercel. Without a key the page still loads, and `/api/weather` returns a clear `503` message.

---

## ☁️ Deploy on Vercel

1. **Get a key from Google**, either:
   - **No billing:** a personal Google account can get a *Maps Demo Key*, which covers the Weather API and Geocoding API v4 at 100 requests/day per API.
   - **Standard key:** create a Google Cloud project with billing enabled, enable **Weather API** and **Geocoding API**, then create an API key.
2. Push the repository to GitHub and connect it to Vercel (or run `vercel --prod`).
3. In Vercel, open **Settings → Environment Variables** and add `GOOGLE_WEATHER_API_KEY` for **Production**.
4. Redeploy so the function picks up the variable.
5. Open the live URL.

The key lives **only on the server**. It is never sent to the browser, and `.env` files are git-ignored.

---

## 🔌 API

### `GET /api/weather`

By place name:

```text
/api/weather?place=Hyderabad%2C%20India
```

By coordinates:

```text
/api/weather?lat=17.5993&lon=78.4510
```

Force a fresh current-weather lookup:

```text
/api/weather?lat=17.5993&lon=78.4510&fresh=1
```

### Response

| Key | Contents |
|---|---|
| `place` | Resolved name, query, latitude, longitude, timezone |
| `current` | Live reading, feels-like, humidity, rain chance, wind, gusts, clouds, pressure, UV, visibility, sunrise/sunset, today's high/low, update times and `risk` for right now |
| `hourly` | Up to 24 upcoming hours with rain chance, wind and risk level |
| `daily` | 7 daily records, each with its own `risk` object |
| `air` | `null` if unavailable; otherwise `aqi`, `category`, `dominant`, `pollutants`, `health_effect`, `method`, `source` |
| `precautions` | `health`, `transport` and `logistics`, each with a `level`, `label` and plain-language `items` |
| `risk` | `next_24h`, `next_7d`, `overall` and the `rules` table |
| `source` | Provider and attribution details |
| `fetched_at`, `refresh_seconds`, `cached`, `cache_seconds`, `notice` | Freshness and cache details |

### Errors

Errors return `{ "error": "..." }` with a safe message, never the API key or an upstream URL.

| Status | Meaning |
|---|---|
| `400` | Missing, too long or invalid place input, or incomplete coordinates |
| `404` | Place could not be found by Google Geocoding |
| `429` | Google request limit reached (with a Demo Key this resets the next day) |
| `502` | Upstream service problem or unusable forecast |
| `503` | API key missing, rejected, or the Weather / Geocoding API is not enabled |
| `504` | Upstream timeout |

---

## 📁 Project structure

```text
ClimateShield-AI/
├── api/
│   ├── weather.py       # Weather endpoint, sub-caches, payload builder
│   ├── shared.py        # Shared helpers and risk rules
│   ├── air_quality.py   # CAMS data, AQI and precautions
│   └── requirements.txt # Empty: standard library only
├── assets/              # README animations
├── docs/
│   └── DETAILS.md       # Extended technical notes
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
- **Air quality:** CAMS model data delivered through Open-Meteo (CC BY 4.0, free for non-commercial use).
- **AQI:** calculated using CPCB National AQI breakpoints.

The CAMS model is not a street-level monitoring station. Local conditions can differ from the model estimate. Risk levels are forecast-based indicators using simple, visible thresholds, not guarantees or medical advice. The deployed app uses no generative-AI service.

Please retain the visible Google Weather / Google Maps attribution when reusing or deploying this project, and review the providers' terms for your use case.

📖 More detail: [docs/DETAILS.md](docs/DETAILS.md)

---

## ❓ FAQ

<details>
<summary><strong>Is the risk score machine learning?</strong></summary>

No. It is a small, documented rule set applied to the live forecast, so every result can be checked by hand.

</details>

<details>
<summary><strong>Why does the AQI differ from my local station?</strong></summary>

The AQI comes from a model grid of roughly 45 km, not a monitor next to you. Use it as an indicator and check the CPCB portal for official readings.

</details>

<details>
<summary><strong>Why does the page say “request limit reached”?</strong></summary>

A Google Maps Demo Key allows 100 requests/day per API. Use a standard billing-enabled key for an always-on public site.

</details>

<details>
<summary><strong>Can I look up a village instead of a city?</strong></summary>

Yes. Type any village, town, city or address in the search box. Google Geocoding turns it into coordinates.

</details>

<details>
<summary><strong>Is my API key safe?</strong></summary>

Yes. It stays on the server as an environment variable and is never sent to the browser or committed to Git.

</details>

---

## 👥 Team

**Carbon Crunchers**  
Mohit Yogesh Hedau · Pranavi Udatha  
AI/ML Internship Project · 2026

---

<div align="center">

### 🌱 Explore the live dashboard

**[ClimateShield AI — Open the live app](https://climateshield-ai-app.vercel.app/)**

*Understand the conditions. See the risk. Prepare with clarity.*

<sub>Source: Includes weather data from Google · <a href="https://maps.google.com">Google Maps</a> · Air quality: CAMS (Copernicus) via Open-Meteo</sub>

</div>
