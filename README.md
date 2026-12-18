<div align="center">

# 🌍 ClimateShield AI

### **Live Weather & Future Supply-Chain Risk — for any village, town or city**

**Search a place → see today's weather, a 24-hour curve, a 7-day forecast and a simple risk check for the next 24 hours and next 7 days.**

[![Live Site](https://img.shields.io/badge/●%20LIVE-Vercel-000000?style=for-the-badge&logo=vercel)](https://climateshield-ai-app.vercel.app/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![HTML5](https://img.shields.io/badge/HTML5-Frontend-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-Styling-1572B6?style=for-the-badge&logo=css3&logoColor=white)](https://developer.mozilla.org/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-UI-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/docs/Web/JavaScript)
[![Visual Crossing](https://img.shields.io/badge/Weather-Visual%20Crossing-1f6feb?style=for-the-badge)](https://www.visualcrossing.com/weather-api)

**Live site:** https://climateshield-ai-app.vercel.app/

</div>

---

## What the page shows

| Section | What you get |
|---|---|
| **Search** | Type any village, town, city or address, tap a quick-pick chip, or use your current location. The selected place is saved in the URL (`?place=...`) so you can share or bookmark it. |
| **Current weather** | Big temperature, condition icon, feels-like, today's high/low, humidity, rain chance, wind speed and direction, gusts, clouds, pressure, UV, visibility, sunrise and sunset. |
| **Next 24 hours** | An interactive SVG temperature curve with rain-chance bars, risk-coloured dots, plus a scrollable 24-hour strip. |
| **7-day forecast** | Seven daily cards with icon, condition, high/low, rain chance, wind and a temperature range bar. |
| **Future risk** | An alert banner, a **Next 24 hours** card, a **Next 7 days** card and seven day-by-day risk cards. Each card gives a plain reason and one practical action. |
| **How risk works** | The full rule table is shown on the page so anyone can check the result by hand. |

Every section shows the source line **“Weather data provided by Visual Crossing Weather”** linked to Visual Crossing, plus when the data was fetched, observed and cached.

---

## Live weather source

Weather data comes from the **Visual Crossing Weather API** (Timeline endpoint) on its free plan:

- Free account, no payment details required.
- Forecast up to 15 days, hourly data, metric units.
- 30,000 records per month and 1,000 records per API query on the free plan.
- Attribution is required — kept visible on the page and in this README.

The API key is stored **only on the server** as the `VISUAL_CROSSING_API_KEY` environment variable (in Vercel: *Project → Settings → Environment Variables → Production*). It is never sent to the browser and never committed to Git: `.env` and `.env.*` are ignored, and `.env.example` only shows the variable name.

### Staying inside the free plan

For each fresh place the server makes two Visual Crossing requests:

1. **Current + daily forecast:** current conditions plus daily forecast records in one request (the page shows the first 7 days).
2. **Hourly records:** 48 hours (today + tomorrow at the resolved coordinates) so the next 24 hours are always covered.

Visual Crossing counts each forecast request as a single record result — the API response reports `queryCost: 1` for both requests. Results are cached for **2 hours** both in memory and at the Vercel edge (`Cache-Control: s-maxage=7200`), so a place opened repeatedly refreshes at most 12 times a day. Even under the most conservative count — 16 current/daily records + 48 hourly records = 64 records per fresh lookup — one place refreshing every 2 hours uses about 64 × 12 × 30 ≈ **23,000 records/month**, inside the 30,000-records/month free allowance. Errors (bad place, missing key, service down) are never cached.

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

**Honest limits:** this is an early-warning check built on a forecast, not a promise that a flood, heatwave or wind event will happen. Forecast accuracy depends on Visual Crossing, and the thresholds are deliberately simple. Treat it as a heads-up to prepare, not a guarantee.

---

## API

### `GET /api/weather?place=Basuragadi%2C+Hyderabad%2C+India`

or `GET /api/weather?lat=17.5890&lon=78.4480`

Returns JSON with:

| Key | Contents |
|---|---|
| `place` | Resolved name, query, latitude, longitude, timezone |
| `current` | Current conditions, today's high/low, sunrise/sunset and `risk` for right now |
| `hourly` | Up to 24 upcoming hourly records (place-local time labels, rain chance, wind, risk level) |
| `daily` | 7 daily records, each with its own `risk` object |
| `risk.next_24h` | Worst hour in the next 24 hours: level, score, reasons, action, peak time |
| `risk.next_7d` | Worst day in the 7-day forecast: level, score, reasons, action, peak day |
| `risk.overall` | Highest level across now, next 24 hours and next 7 days |
| `risk.rules` | The rule table shown on the page |
| `source` | Provider, attribution text and link |
| `fetched_at`, `cached`, `cache_seconds`, `notice` | Freshness and cache details |

Errors return `{ "error": "..." }` with a safe message, never the API key or upstream URL:

| Status | Meaning |
|---|---|
| `400` | Missing / too long / invalid place input, or incomplete coordinates |
| `404` | Place could not be found by Visual Crossing |
| `429` | Visual Crossing request limit reached |
| `502` | Upstream service problem or unusable forecast |
| `503` | `VISUAL_CROSSING_API_KEY` missing or rejected |
| `504` | Upstream timeout |

Only two Python files live in `api/` (well under the Vercel Hobby limit of 12 functions): `weather.py` (the endpoint) and `shared.py` (helpers + rules). There are no third-party Python packages.

---

## Project structure

```
ClimateShield_Vercel/
├── index.html            # Page structure: search, weather, hourly, 7-day, risk, rules
├── style.css             # Visual identity, responsive layout, motion, reduced-motion support
├── app.js                # Fetches /api/weather, renders cards + SVG chart, search/location chips
├── config.js             # window.API_URL = "/api"
├── vercel.json           # Routes /api/weather -> api/weather.py
├── .env.example          # Shows VISUAL_CROSSING_API_KEY= (no real key)
├── .gitignore            # Ignores .env, .env.*, __pycache__
└── api/
    ├── weather.py        # Visual Crossing fetch, 2-hour cache, payload builder, error handling
    ├── shared.py         # Rule engine, attribution constants, JSON/CORS reply helpers
    └── requirements.txt  # Empty: standard library only
```

The app deliberately focuses on one selected place at a time: current weather, the next 24 hours, the 7-day forecast and rule-based future risk. There is no historical dataset, no trained model and no extra module (map, multi-city board, stress test, prediction history or export tools) in this version.

---

## Run locally (optional)

The live site is the source of truth; this is only for development.

```bash
# 1. Install the Vercel CLI once
npm install -g vercel

# 2. From this folder, create a local .env (ignored by Git) containing your key
#    VISUAL_CROSSING_API_KEY=your_key_here

# 3. Start the site + serverless /api function
vercel dev
```

On Windows PowerShell, set the key for the session instead of using a file:

```powershell
$env:VISUAL_CROSSING_API_KEY = "your_key_here"
vercel dev
```

Without a key the page still loads, and `/api/weather` returns a clear `503` message explaining that the server is missing its Visual Crossing API key.

### Deploy

1. Push this folder to the GitHub repo connected to Vercel (or run `vercel --prod`).
2. In Vercel → project → **Settings → Environment Variables**, make sure `VISUAL_CROSSING_API_KEY` exists for **Production** (and Preview/Development if you use them).
3. Push again or click **Redeploy** so the function picks up the variable.
4. Open https://climateshield-ai-app.vercel.app/ — it loads **Basuragadi, Hyderabad, India** by default.

---

## Built with

- **Visual Crossing Weather API** — live current conditions, hourly and 15-day forecast (free plan; attribution required).
- **Vercel** — static frontend + Python serverless function.
- **Vanilla HTML, CSS and JavaScript** — no frontend framework, no chart library, no PDF library; animations use CSS with `prefers-reduced-motion` support.
- **Python standard library only** — `urllib`, `json`, `gzip`, `datetime`, `http.server`.

## Team

**Carbon Crunchers** — Mohit Yogesh Hedau & Pranavi Udatha · AI/ML Internship Project · 2026.

Development-support tools were used for brainstorming, debugging guidance and documentation refinement. The deployed app uses no generative-AI service; risk cards are produced by the rule table above.

<div align="center">

**Weather data provided by [Visual Crossing Weather](https://www.visualcrossing.com/weather-api).** Please keep this attribution visible if you reuse or deploy this project.

[![Live](https://img.shields.io/badge/Visit-Live%20Website-000000?style=for-the-badge&logo=vercel)](https://climateshield-ai-app.vercel.app/)

</div>
