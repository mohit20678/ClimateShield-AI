<div align="center">

# 🌍 ClimateShield AI

### **Live Weather & Future Supply-Chain Risk — for any village, town or city**

**Open the page → it finds your current location, shows today's weather, CPCB air quality, precautions for health, transport and logistics, a 24-hour curve, a 7-day forecast and a simple risk check, and updates itself every 5 minutes. You can also search any place.**

[![Live Site](https://img.shields.io/badge/●%20LIVE-Vercel-000000?style=for-the-badge&logo=vercel)](https://climateshield-ai-app.vercel.app/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![HTML5](https://img.shields.io/badge/HTML5-Frontend-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-Styling-1572B6?style=for-the-badge&logo=css3&logoColor=white)](https://developer.mozilla.org/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-UI-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/docs/Web/JavaScript)
[![Google Weather](https://img.shields.io/badge/Weather-Google%20Weather-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://developers.google.com/maps/documentation/weather)

**Live site:** https://climateshield-ai-app.vercel.app/

</div>

---

## What the page shows

| Section | What you get |
|---|---|
| **Auto-location on open** | With no place in the URL, the page asks the browser for the visitor's current location first and shows “Your location”. If location is blocked or unanswered, it falls back to the default place with a short note; a late “Allow” still switches to the visitor's location unless they already searched. `?place=...` or `?lat=..&lon=..` in the URL skips the location request. |
| **Search** | Type any village, town, city or address, tap a quick-pick chip, or use the “Use my location” button. The selected place is saved in the URL so you can share or bookmark it. |
| **Current weather** | Big temperature, condition icon, feels-like, today's high/low, humidity, rain chance, wind speed and direction, gusts, clouds, pressure, UV, visibility, sunrise and sunset. Shows **“Updated 12:22:08 PM local time”** (exact place-local time of the latest refresh, with seconds) and a live countdown (“Auto-updates every 5 minutes · next update in m:ss”). |
| **Auto-refresh** | Every 5 minutes the page silently fetches fresh data for the selected place (no blank screen, no scroll jump, no replayed animations), pauses while the tab is hidden and catches up when it is visible again. If a refresh fails, the last good weather stays on screen with a soft note and it retries 5 minutes later. |
| **Refresh now button** | Next to the countdown, **Refresh now** fetches a brand-new reading immediately. It sends `&fresh=1`, which skips both the server and edge caches and asks Google for current conditions again, shows “Refreshing…” with a spinning icon while loading, moves “Updated … local time” to the current place-local clock time, restarts the 5-minute countdown, and works for whatever place is shown (searched, chip, or “Your location”). If it fails, the last data stays on screen and the button becomes clickable again. |
| **Air quality & precautions** | A CPCB National AQI card (0–500) calculated from CAMS modelled pollution data: big AQI number, category, main pollutant, coloured scale, pollutant tiles with 24-hour (or 8-hour) averages and sub-indices, the official CPCB health effect, and a clear note that this is a model value, not a CPCB station reading. Beside it, three precaution cards — **Health**, **Transport**, **Logistics** — built from the current weather, the next 24 hours and the AQI. If the air-quality service is unavailable, the card says so and the precautions still work from weather data only. |
| **Next 24 hours** | An interactive SVG temperature curve with rain-chance bars, risk-coloured dots, plus a scrollable 24-hour strip. |
| **7-day forecast** | Seven daily cards with icon, condition, high/low, rain chance, wind and a temperature range bar. |
| **Future risk** | An alert banner, a **Next 24 hours** card, a **Next 7 days** card and seven day-by-day risk cards. Each card gives a plain reason and one practical action. |
| **How risk works** | The full rule table is shown on the page so anyone can check the result by hand. |

The footer source line reads **“Source: Includes weather data from Google”** linked to Google's Weather API docs, a **Google Maps** link (`translate="no"`), the time of the Google reading, and the auto-update interval. A second footer line credits air quality: **CAMS (Copernicus) via Open-Meteo**, with the CPCB AQI method.

### Why “right now” matches the Google app

The big temperature is Google's `currentConditions` reading exactly as returned — no blending or interpolation. Google updates that reading every few minutes, so “right now” is genuinely current. The card shows **“Updated &lt;h:mm:ss AM/PM&gt; local time”** (the exact place-local time of the refresh, auto or manual) and the source line shows **“Reading &lt;h:mm AM/PM&gt;”** (Google's own reading time). Clicking **Refresh now** immediately shows the ongoing local time and asks Google again.

Place names are turned into coordinates with the **Google Geocoding API v4** (same key). Google's Weather API itself only accepts latitude/longitude, so this step is needed for the search box and quick-pick chips. For the visitor's GPS position, no geocoding is used and the name stays “Your location”.

---

## Live weather source

Weather data comes from the **Google Weather API** (Google Maps Platform):

- `GET https://weather.googleapis.com/v1/currentConditions:lookup` — the live reading shown as the big temperature
- `GET https://weather.googleapis.com/v1/forecast/hours:lookup?hours=24&pageSize=24` — the next 24 hours
- `GET https://weather.googleapis.com/v1/forecast/days:lookup?days=7&pageSize=7` — the 7-day forecast

Place names are resolved with the **Google Geocoding API v4** (`GET https://geocode.googleapis.com/v4/geocode/address/{address}`). v4 is used because it works with both a billing-enabled key and a no-billing **Maps Demo Key**. All requests are metric and in English.

The API key is stored **only on the server** as the `GOOGLE_WEATHER_API_KEY` environment variable (in Vercel: *Project → Settings → Environment Variables → Production*). It is never sent to the browser and never committed to Git: `.env` and `.env.*` are ignored, and `.env.example` only shows the variable name. The same key is used for Weather and Geocoding, so with a standard key **both APIs must be enabled** in the Google Cloud project.

**No billing? Use a Maps Demo Key.** Google's Maps Demo Key needs no card or billing account (personal Gmail only). It covers the Weather API and Geocoding API v4, with a limit of **100 requests/day per API**, resetting the next day. That is enough for demos and for verifying this site, but a page left open for many hours will reach the limit and show the “request limit reached” message until the next day. For an always-on public site, switch to a standard billing-enabled key (about 9,600 calls/month fits the 10,000 free calls).

Attribution is required by Google's terms and is kept visible on the page: **“Source: Includes weather data from Google”**, a **Google Maps** text link (`translate="no"`), and the risk section notes **“The risk score includes data from Google Maps.”**

### Staying near the free monthly allowance

Google bills each endpoint call separately, so a naive refresh would make **3 calls every 5 minutes**. Short sub-caches keep it to about **1 call per refresh**:

- **Current conditions** — fetched on every refresh (the live temperature must match Google).
- **Hourly forecast** — cached for the rest of the place's local hour, then fetched again so the list always starts at the current hour.
- **Daily forecast** — cached for up to 3 hours, and never kept past the place's local midnight.
- **Geocoding** — cached for 24 hours per warm instance (place → coordinates).

**Cache aligned to the 5-minute refresh:** finished responses are cached in memory for **250 seconds** and at the Vercel edge for **270 seconds** (`Cache-Control: public, max-age=0, s-maxage=270`), so a page refreshing every 5 minutes gets a genuinely new reading while repeat calls inside that window cost nothing. Errors (bad place, missing key, service down) are never cached.

**Manual refresh (`&fresh=1`):** the **Refresh now** button adds `fresh=1`. The server skips the in-memory cache, asks Google for current conditions again, replaces the cached copy, and replies with `Cache-Control: no-store` so the Vercel edge never stores that URL.

**Quota math (Weather API: 10,000 free calls/month on Weather Usage Essentials, then $0.15 per 1,000):**

- **One place open 24/7:** 288 current calls/day ≈ **8,640/month**, plus 24 hourly calls/day ≈ **720/month**, plus up to 8 daily calls/day ≈ **240/month** → about **9,600 calls/month**, inside the 10,000 free allowance. Each **Refresh now** click adds 1 current-conditions call.
- **Two or more always-on places** go past the free tier (≈ 2 × 9,600 = 19,200 calls/month ≈ **$1.38/month** for the extra ~9,200 calls). The page pauses its timer while the tab is hidden, and several visitors viewing the same place within ~4.5 minutes share one response.
- Geocoding is only called when a place name is searched (not for GPS coordinates), and only once per place per warm instance per day.
- **With a Maps Demo Key instead of billing:** the cap is 100 calls/day per API. At 12 current-conditions calls per open hour, roughly 8 open hours in one day stay inside the limit; after that the page shows the limit message until the next day.

---

## Air quality source and method (honest limits)

Air quality comes from the **Open-Meteo Air Quality API** (`https://air-quality-api.open-meteo.com/v1/air-quality`), which serves **CAMS** (Copernicus Atmosphere Monitoring Service) model data. It needs **no API key** and is free for non-commercial use (CC BY 4.0; limits: under 10,000 calls/day, 5,000/hour, 600/minute). Results are cached per place for **30 minutes** on the warm server instance, because the CAMS model updates hourly; **Refresh now** refreshes the weather immediately but reuses the AQI for up to 30 minutes.

**What the AQI number is.** The page calculates India's **National AQI (CPCB)** from the model's hourly pollutant values using the official CPCB sub-index breakpoints (PIB release, 17 October 2014):

- 24-hour rolling averages for **PM2.5, PM10, NO2, SO2** and **NH3**; 8-hour rolling averages for **O3** and **CO** (converted from µg/m³ to mg/m³) — ending at the latest model hour at or before the API's current time.
- Each pollutant gets a sub-index from 0 to 500; the **highest sub-index is the AQI** and that pollutant is shown as the main pollutant. Values above a band's ceiling are capped at 500.
- Categories: Good (0–50), Satisfactory (51–100), Moderate (101–200), Poor (201–300), Very Poor (301–400), Severe (401–500).
- At least **3 pollutants** must have enough hourly data (75% of the averaging window) before an AQI is shown. Ammonia is often missing in the model data and is skipped when absent.
- The full breakdown (each pollutant's average, unit, averaging window and sub-index) is shown on the card so anyone can check the calculation.

**Why this is not "99.9% accurate".** CAMS is a **model on a grid of about 45 km** outside Europe, not a monitor at the street corner. Local CPCB stations measure real air at their exact spot, so on a traffic-heavy road or during a sudden dust or fire event the model value can differ from the nearest station, sometimes by a meaningful amount. The page therefore labels the number **"calculated CPCB AQI"**, states that it is **model-based and indicative, not a CPCB station reading**, and does not claim a fixed accuracy percentage. For official station readings in India, check the CPCB Air Quality Portal.

**Precautions** are plain-language **rules**, not machine learning or medical advice. They combine the AQI category with the current reading and the next 24 hours of the forecast (heat, rain chance and amount, wind/gusts, humidity, UV, visibility/fog) and give a level (Routine / Take care / Act now) for **Health**, **Transport** and **Logistics**. If the air-quality lookup fails or has too little data, the AQI card shows a short "temporarily unavailable" message, weather and risk are unaffected, and the precautions fall back to weather data only.

Attribution is shown on the page and in the footer: air quality data by **CAMS (Copernicus)** via **Open-Meteo**, AQI method **CPCB**.

---

## Future risk: simple, transparent rules

Future risk is **not produced by a trained model or a historical dataset**. It is a small, documented rule set applied to the live forecast. For the next 24 hours, every hour is checked; for the 7-day view, every daily forecast is checked.

| Rule | Elevated (+1 point) | Severe (+2 points) |
|---|---|---|
| **Heat** | 37 °C or more | 42 °C or more |
| **Rain** | 30 mm or more | 100 mm or more |
| **Wind** | 25 km/h or more | 45 km/h or more |
| **Humidity** | above 85% adds +1 | — |

- Wind uses whichever is higher: average wind speed or wind gust.
- Next 24 hours uses hourly temperature, rain amount, wind/gust and humidity.
- Next 7 days uses daily high temperature, daily rain total, wind/gust and humidity.
- Points add up: **0 = Low**, **1 = Medium**, **2 or more = High**.
- The 0–100 score is 25 per point, capped at 100, so it lines up with the level.
- Each risk card shows the triggered reasons and **one** recommended supply-chain action based on the strongest driver (rain → heat → wind → humidity).

**Honest limits:** this is an early-warning check built on a forecast, not a promise that a flood, heatwave or wind event will happen. Forecast accuracy depends on Google Weather, and the thresholds are deliberately simple. Treat it as a heads-up to prepare, not a guarantee. This is not a machine-learning prediction.

---

## API

### `GET /api/weather?place=Basuragadi%2C+Hyderabad%2C+India`

or `GET /api/weather?lat=17.5890&lon=78.4480`

Add `&fresh=1` to any of these for a manual refresh that skips both caches and returns `Cache-Control: no-store` (used by the **Refresh now** button). Without it, responses use the 250 s / 270 s cache described above. The air-quality part has its own 30-minute cache either way (CAMS updates hourly).

Returns JSON with:

| Key | Contents |
|---|---|
| `place` | Resolved name (geocoded address, or “Your location” for coordinates), query, latitude, longitude, timezone |
| `current` | `updated_at` / `updated_label` / `updated_full` (place-local time of this refresh, including seconds, e.g. `12:22:08 PM`), `observed_at` / `observed_label` / `observed_full` (time of Google's current reading), `temperature` (Google's live current-conditions temperature; `temperature_source` is always `current_conditions`), `latest_reading`, feels-like, humidity, rain chance, wind, gusts, clouds, pressure, UV, visibility, sunrise/sunset, today's high/low and `risk` for right now |
| `hourly` | Up to 24 upcoming hourly records (place-local time labels, rain chance, wind, risk level) |
| `daily` | 7 daily records, each with its own `risk` object |
| `air` | `null` when air quality is unavailable; otherwise `aqi`, `category`, `category_key`, `health_effect`, `dominant`, `observed_at` / `observed_label` (local model time), `scale_max`, `pollutants` (each with `label`, `value`, `value_text`, `unit`, `avg_hours`, `sub_index`, `dominant`), `method`, `note`, `source` |
| `precautions` | `air_available` plus `health`, `transport` and `logistics` groups, each with a `level` (`low` / `medium` / `high`), `label` (`Routine` / `Take care` / `Act now`) and plain-language `items` (or `null` if building them failed) |
| `risk.next_24h` | Worst hour in the next 24 hours: level, score, reasons, action, peak time |
| `risk.next_7d` | Worst day in the 7-day forecast: level, score, reasons, action, peak day |
| `risk.overall` | Highest level across now, next 24 hours and next 7 days |
| `risk.rules` | The rule table shown on the page |
| `source` | Provider, attribution text, link, and Google Maps attribution |
| `fetched_at`, `refresh_seconds`, `cached`, `cache_seconds`, `notice` | Freshness and cache details (`refresh_seconds: 300` tells the page how often to auto-refresh) |

Errors return `{ "error": "..." }` with a safe message, never the API key or upstream URL:

| Status | Meaning |
|---|---|
| `400` | Missing / too long / invalid place input, or incomplete / invalid coordinates |
| `404` | Place could not be found by Google Geocoding |
| `429` | Google Weather or Geocoding request limit reached (with a Maps Demo Key this resets the next day) |
| `502` | Upstream service problem or unusable forecast |
| `503` | `GOOGLE_WEATHER_API_KEY` missing, rejected, or Weather / Geocoding API not enabled |
| `504` | Upstream timeout |

Only three Python files live in `api/` (well under the Vercel Hobby limit of 12 functions): `weather.py` (the endpoint), `shared.py` (helpers + rules) and `air_quality.py` (Open-Meteo/CAMS fetch, CPCB AQI calculation, precautions). There are no third-party Python packages.

---

## Project structure

```
ClimateShield_Vercel/
├── index.html            # Page structure: search, weather, air quality + precautions, hourly, 7-day, risk, rules
├── style.css             # Visual identity, responsive layout, AQI scale + precautions, motion, reduced-motion support
├── app.js                # Auto-location on open, 5-min silent auto-refresh, Refresh now button, renders weather/AQI/precautions cards + SVG chart, search/location chips
├── config.js             # window.API_URL = "/api"
├── vercel.json           # Routes /api/weather -> api/weather.py
├── .env.example          # Shows GOOGLE_WEATHER_API_KEY= (no real key)
├── .gitignore            # Ignores .env, .env.*, __pycache__
└── api/
    ├── weather.py        # Google Weather (current + hourly + daily) + Geocoding, sub-caches, 250 s cache + fresh=1 bypass, payload builder, error handling
    ├── shared.py         # Rule engine, attribution constants, JSON/CORS reply helpers
    ├── air_quality.py    # Open-Meteo Air Quality (CAMS) fetch + 30-min cache, CPCB AQI calculation, health/transport/logistics precaution rules
    └── requirements.txt  # Empty: standard library only
```

The app deliberately focuses on one selected place at a time: current weather, air quality and precautions, the next 24 hours, the 7-day forecast and rule-based future risk. There is no historical dataset, no trained model and no extra module (map, multi-city board, stress test, prediction history or export tools) in this version.

---

## Run locally (optional)

The live site is the source of truth; this is only for development.

```bash
# 1. Install the Vercel CLI once
npm install -g vercel

# 2. From this folder, create a local .env (ignored by Git) containing your key
#    GOOGLE_WEATHER_API_KEY=your_key_here

# 3. Start the site + serverless /api function
vercel dev
```

On Windows PowerShell, set the key for the session instead of using a file:

```powershell
$env:GOOGLE_WEATHER_API_KEY = "your_key_here"
vercel dev
```

Without a key the page still loads, and `/api/weather` returns a clear `503` message explaining that the server is missing its Google Weather API key.

### Deploy

1. Get a key from Google — either:
   - **No billing (simplest):** sign in with a personal Google account at [Get a Maps Demo Key](https://console.cloud.google.com/google/maps-hosted/tos?ref=https://developers.google.com/maps/), accept the terms, and copy the key shown. Covers Weather API + Geocoding API v4, 100 requests/day per API.
   - **Standard key:** in the [Google Cloud Console](https://console.cloud.google.com/), create a project with billing enabled, enable **Weather API** and **Geocoding API**, then create an API key.
2. Push this folder to the GitHub repo connected to Vercel (or run `vercel --prod`).
3. In Vercel → project → **Settings → Environment Variables**, add `GOOGLE_WEATHER_API_KEY` for **Production** (and Preview/Development if you use them).
4. Push again or click **Redeploy** so the function picks up the variable.
5. Open https://climateshield-ai-app.vercel.app/ — it loads the visitor's location, or **Basuragadi, Hyderabad, India** when location is blocked.

---

## Built with

- **Google Weather API** — live current conditions, 24-hour and 7-day forecast (Maps Platform; attribution required).
- **Google Geocoding API v4** — turns searched place names into coordinates.
- **Vercel** — static frontend + Python serverless function.
- **Vanilla HTML, CSS and JavaScript** — no frontend framework, no chart library, no PDF library; animations use CSS with `prefers-reduced-motion` support.
- **Python standard library only** — `urllib`, `json`, `gzip`, `datetime`, `zoneinfo`, `http.server`.

## Team

**Carbon Crunchers** — Mohit Yogesh Hedau & Pranavi Udatha · AI/ML Internship Project · 2026.

Development-support tools were used for brainstorming, debugging guidance and documentation refinement. The deployed app uses no generative-AI service; risk cards are produced by the rule table above.

<div align="center">

**Source: Includes weather data from Google** · [Google Maps](https://maps.google.com). Please keep this attribution visible if you reuse or deploy this project.

[![Live](https://img.shields.io/badge/Visit-Live%20Website-000000?style=for-the-badge&logo=vercel)](https://climateshield-ai-app.vercel.app/)

</div>
