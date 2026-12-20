"""Air quality (CPCB AQI) and simple precautions for ClimateShield AI.

Air quality comes from the Open-Meteo Air Quality API, which serves CAMS
(Copernicus Atmosphere Monitoring Service) forecasts. These are model values
on a coarse grid (about 45 km outside Europe), not a reading from a local
CPCB monitoring station, so the AQI shown is an indicative model value.

The Indian National AQI is calculated from the model's pollutant values with
the official CPCB sub-index breakpoints: 24-hour averages for PM2.5, PM10,
NO2, SO2 and NH3, and 8-hour averages for O3 and CO. The worst sub-index is
the AQI. Lead is not available from CAMS and is skipped. At least three
pollutants must be available before an AQI is shown.

Open-Meteo's free API is for non-commercial use (CC BY 4.0, under 10,000
calls a day). Results are cached for 30 minutes per place because the CAMS
model updates hourly, and a failed lookup never blocks the weather page.

Precautions are plain-language rules for health, transport and logistics built
from the current reading and the next 24 hours of the forecast. They are
general guidance, not medical advice.
"""
import gzip
import json
import math
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from shared import num

AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
AIR_DOC_URL = "https://open-meteo.com/en/docs/air-quality-api"
CAMS_URL = "https://atmosphere.copernicus.eu/"
AIR_TTL = 30 * 60              # CAMS updates hourly; reuse for 30 minutes per place
AIR_CACHE_MAX = 128
AIR_TIMEOUT = 5                # seconds; a slow AQI call must not hold up the weather
AIR_MIN_POLLUTANTS = 3
AIR_SCALE_MAX = 500            # CPCB AQI runs from 0 to 500

AIR_PROVIDER = "CAMS via Open-Meteo"
AIR_ATTRIBUTION = "CAMS (Copernicus) via Open-Meteo"

# AQI anchors shared by every pollutant (Good, Satisfactory, Moderate, Poor,
# Very Poor, Severe).
AQI_ANCHORS = [0, 50, 100, 200, 300, 400, 500]

# Official CPCB breakpoints (National Air Quality Index, PIB release 17 Oct
# 2014). The concentration anchors are continuous; the last point of each row
# is the ceiling for Severe (AQI 500) and values above it are capped at 500.
# CO is converted from the API's µg/m³ to mg/m³ (the unit CPCB breakpoints use).
POLLUTANTS = [
    {"key": "pm2_5", "label": "PM2.5", "hours": 24, "unit": "µg/m³", "digits": 1,
     "scale": 1.0, "breaks": [0, 30, 60, 90, 120, 250, 500]},
    {"key": "pm10", "label": "PM10", "hours": 24, "unit": "µg/m³", "digits": 1,
     "scale": 1.0, "breaks": [0, 50, 100, 250, 350, 430, 600]},
    {"key": "nitrogen_dioxide", "label": "NO2", "hours": 24, "unit": "µg/m³", "digits": 1,
     "scale": 1.0, "breaks": [0, 40, 80, 180, 280, 400, 600]},
    {"key": "sulphur_dioxide", "label": "SO2", "hours": 24, "unit": "µg/m³", "digits": 1,
     "scale": 1.0, "breaks": [0, 40, 80, 380, 800, 1600, 2400]},
    {"key": "carbon_monoxide", "label": "CO", "hours": 8, "unit": "mg/m³", "digits": 2,
     "scale": 0.001, "breaks": [0, 1, 2, 10, 17, 34, 50]},
    {"key": "ozone", "label": "O3", "hours": 8, "unit": "µg/m³", "digits": 1,
     "scale": 1.0, "breaks": [0, 50, 100, 168, 208, 748, 1000]},
    {"key": "ammonia", "label": "NH3", "hours": 24, "unit": "µg/m³", "digits": 1,
     "scale": 1.0, "breaks": [0, 200, 400, 800, 1200, 1800, 2400]},
]

# (upper AQI, category, key used by the page, official health effect)
AQI_BANDS = [
    (50, "Good", "good",
     "Minimal impact."),
    (100, "Satisfactory", "satisfactory",
     "May cause minor breathing discomfort to sensitive people."),
    (200, "Moderate", "moderate",
     "May cause breathing discomfort to people with lung disease such as asthma, and "
     "discomfort to people with heart disease, children and older adults."),
    (300, "Poor", "poor",
     "May cause breathing discomfort to people on prolonged exposure, and discomfort to "
     "people with heart disease."),
    (400, "Very Poor", "very-poor",
     "May cause respiratory illness to people on prolonged exposure. The effect may be "
     "more pronounced in people with lung and heart diseases."),
    (500, "Severe", "severe",
     "May cause respiratory impact even on healthy people, and serious health impacts on "
     "people with lung/heart disease. The health impacts may be experienced even during "
     "light physical activity."),
]

LEVEL_RANK = {"low": 0, "medium": 1, "high": 2}
LEVEL_WORDS = {"low": "Routine", "medium": "Take care", "high": "Act now"}

_air_cache = {}


# ---------------------------------------------------------------------------
# Small TTL cache (per warm serverless instance)
# ---------------------------------------------------------------------------
def _cache_get(key):
    entry = _air_cache.get(key)
    if not entry:
        return None
    if entry[0] <= time.time():
        _air_cache.pop(key, None)
        return None
    return entry[1]


def _cache_set(key, value, ttl):
    if len(_air_cache) >= AIR_CACHE_MAX:
        now = time.time()
        for expired in [k for k, v in _air_cache.items() if v[0] <= now]:
            _air_cache.pop(expired, None)
        while len(_air_cache) >= AIR_CACHE_MAX:
            oldest = min(_air_cache, key=lambda k: _air_cache[k][0])
            _air_cache.pop(oldest, None)
    _air_cache[key] = (time.time() + ttl, value)


# ---------------------------------------------------------------------------
# CPCB AQI calculation
# ---------------------------------------------------------------------------
def sub_index(concentration, breaks=None, anchors=None):
    """Return the CPCB sub-index (0-500) for one pollutant, or None if invalid.

    Piecewise linear between the official concentration anchors. The value is
    rounded up so that any concentration above a category's upper limit lands
    in the next category, exactly like the published breakpoint table.
    """
    value = num(concentration)
    if value is None or value < 0:
        return None
    breaks = breaks or []
    anchors = anchors or AQI_ANCHORS
    if len(breaks) != len(anchors) or len(breaks) < 2:
        return None
    if value >= breaks[-1]:
        return anchors[-1]
    for i in range(1, len(breaks)):
        if value <= breaks[i]:
            low_c, high_c = breaks[i - 1], breaks[i]
            low_i, high_i = anchors[i - 1], anchors[i]
            if high_c == low_c:
                return low_i
            raw = low_i + (high_i - low_i) * (value - low_c) / (high_c - low_c)
            # Subtract a tiny amount so an exact boundary (e.g. 60.0) stays in
            # its own band despite floating point noise.
            return int(max(low_i, min(high_i, math.ceil(raw - 1e-9))))
    return anchors[-1]


def _band(aqi):
    """Return (category name, page key, official health effect) for an AQI."""
    for upper, name, key, effect in AQI_BANDS:
        if aqi <= upper:
            return name, key, effect
    return AQI_BANDS[-1][1], AQI_BANDS[-1][2], AQI_BANDS[-1][3]


def _clock_label(raw):
    """'2026-12-20T08:00' -> '8:00 AM' (no timezone conversion; API is local)."""
    text = str(raw or "")
    try:
        hour = int(text[11:13])
        minute = text[14:16]
    except (ValueError, IndexError):
        return ""
    if len(minute) != 2:
        return ""
    suffix = "PM" if hour >= 12 else "AM"
    hour = hour % 12 or 12
    return f"{hour}:{minute} {suffix}"


# ---------------------------------------------------------------------------
# Open-Meteo Air Quality API (CAMS data)
# ---------------------------------------------------------------------------
def _air_params(lat, lon):
    keys = ",".join(spec["key"] for spec in POLLUTANTS)
    return {
        "latitude": f"{float(lat):.4f}",
        "longitude": f"{float(lon):.4f}",
        "current": keys,
        "hourly": keys,
        "past_days": "1",       # yesterday gives a full 24-hour window at any hour
        "forecast_days": "1",
        "timezone": "auto",
    }


def _fetch_air_json(lat, lon):
    """GET the air-quality JSON. Any failure returns None (AQI is optional)."""
    url = AIR_URL + "?" + urllib.parse.urlencode(_air_params(lat, lon))
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "ClimateShieldAI/1.0 (air quality dashboard)",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=AIR_TIMEOUT) as response:
            raw = response.read()
            encoding = (response.headers.get("Content-Encoding") or "").lower()
    except Exception:
        return None
    if encoding == "gzip" or raw[:2] == b"\x1f\x8b":
        try:
            raw = gzip.decompress(raw)
        except OSError:
            return None
    try:
        data = json.loads(raw.decode("utf-8", "replace"))
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def build_air_quality(data):
    """Turn an Open-Meteo air-quality response into the page's air object.

    Uses the hourly series and a rolling average ending at the latest hour at
    or before the API's current time. Returns None when fewer than three
    pollutants have enough data to calculate the National AQI.
    """
    if not isinstance(data, dict):
        return None
    hourly = data.get("hourly") or {}
    times = hourly.get("time") or []
    if not isinstance(times, list) or not times:
        return None

    def anchor_for(cutoff):
        found = -1
        for i, stamp in enumerate(times):
            if isinstance(stamp, str) and stamp <= cutoff:
                found = i
        return found

    current = data.get("current") or {}
    cutoff = str(current.get("time") or "")
    anchor = anchor_for(cutoff) if cutoff else -1
    if anchor < 0:
        offset = num(data.get("utc_offset_seconds"), 0) or 0
        local_now = datetime.now(timezone.utc) + timedelta(seconds=offset)
        anchor = anchor_for(local_now.strftime("%Y-%m-%dT%H:%M"))
    if anchor < 0:
        return None

    pollutants = []
    for spec in POLLUTANTS:
        series = hourly.get(spec["key"]) or []
        if not isinstance(series, list):
            continue
        start = anchor - spec["hours"] + 1
        chunk = []
        for idx in range(start, anchor + 1):
            if 0 <= idx < len(series):
                value = num(series[idx])
                if value is not None and value >= 0:
                    chunk.append(value)
        # Require at least 75% of the averaging hours to be present.
        need = max(1, (spec["hours"] * 3 + 3) // 4)
        if len(chunk) < need:
            continue
        average = (sum(chunk) / len(chunk)) * spec["scale"]
        index = sub_index(average, spec["breaks"])
        if index is None:
            continue
        shown = round(average, spec["digits"])
        pollutants.append({
            "key": spec["key"],
            "label": spec["label"],
            "value": shown,
            "value_text": f"{shown:.{spec['digits']}f}",
            "unit": spec["unit"],
            "avg_hours": spec["hours"],
            "sub_index": index,
            "dominant": False,
        })

    if len(pollutants) < AIR_MIN_POLLUTANTS:
        return None

    # Highest sub-index wins; max() keeps the first item on a tie.
    worst = max(enumerate(pollutants), key=lambda pair: pair[1]["sub_index"])[1]
    worst["dominant"] = True
    aqi = worst["sub_index"]
    name, key, effect = _band(aqi)
    observed_at = times[anchor]
    return {
        "aqi": aqi,
        "category": name,
        "category_key": key,
        "health_effect": effect,
        "dominant": worst["label"],
        "dominant_key": worst["key"],
        "observed_at": observed_at,
        "observed_label": _clock_label(observed_at),
        "scale_max": AIR_SCALE_MAX,
        "pollutants": pollutants,
        "method": "CPCB AQI (24-hour averages for PM2.5, PM10, NO2, SO2, NH3; "
                  "8-hour for O3 and CO)",
        "note": "Calculated from CAMS modelled pollution (about 45 km grid), "
                "not a CPCB monitoring station reading.",
        "source": {
            "provider": AIR_PROVIDER,
            "attribution": AIR_ATTRIBUTION,
            "url": AIR_DOC_URL,
            "cams_url": CAMS_URL,
        },
    }


def fetch_air_quality(lat, lon):
    """Return the cached/current air-quality object for a place, or None."""
    lat_num, lon_num = num(lat), num(lon)
    if lat_num is None or lon_num is None:
        return None
    cache_key = f"{lat_num:.3f},{lon_num:.3f}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached
    data = _fetch_air_json(lat_num, lon_num)
    if not data:
        return None
    out = build_air_quality(data)
    if out is not None:
        _cache_set(cache_key, out, AIR_TTL)
    return out


# ---------------------------------------------------------------------------
# Precautions for health, transport and logistics (current + next 24 hours)
# ---------------------------------------------------------------------------
def _higher(current, candidate):
    return candidate if LEVEL_RANK[candidate] > LEVEL_RANK[current] else current


def _peak(values, default=None):
    found = [num(v) for v in values]
    found = [v for v in found if v is not None]
    return max(found) if found else default


def _group(key, title, subtitle, level, items):
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "level": level,
        "label": LEVEL_WORDS[level],
        "items": items,
    }


def build_precautions(current, hourly, air):
    """Build simple rule-based precautions from the current reading and the
    next-24-hour forecast. `air` may be None (AQI unavailable): the weather
    advice still works and the health section simply skips air-quality advice.
    """
    cur = current if isinstance(current, dict) else {}
    hours = [h for h in (hourly or []) if isinstance(h, dict)]

    def peak_of(*field_sets):
        values = []
        for fields in field_sets:
            for field in fields:
                values.append(cur.get(field))
                values.extend(h.get(field) for h in hours)
        return _peak(values)

    heat_peak = peak_of(("feels_like", "temperature"))
    max_temp = peak_of(("temperature",))
    max_uv = peak_of(("uv_index",))
    max_precip = _peak([cur.get("precip")] + [h.get("precip") for h in hours], 0) or 0
    max_rain_prob = _peak([cur.get("precip_prob")] + [h.get("precip_prob") for h in hours], 0) or 0
    max_wind = _peak(
        [cur.get("wind_speed"), cur.get("wind_gust")]
        + [h.get("wind_speed") for h in hours]
        + [h.get("wind_gust") for h in hours],
        0,
    ) or 0
    max_humidity = _peak([cur.get("humidity")] + [h.get("humidity") for h in hours], 0) or 0

    aqi = num((air or {}).get("aqi"))
    if aqi is not None:
        aqi = int(aqi)
        _name, air_key, _effect = _band(aqi)
    else:
        air_key = None

    # --- Health ------------------------------------------------------------
    health_items = []
    health_level = "low"
    if air_key == "good":
        health_items.append("Air quality is good — normal outdoor activity is fine.")
    elif air_key == "satisfactory":
        health_items.append(
            "Air quality is satisfactory — very sensitive people may feel mild discomfort outdoors."
        )
    elif air_key == "moderate":
        health_items.append(
            "Air is moderately polluted — people with asthma, heart or lung disease, children and "
            "older adults should reduce outdoor exertion and consider a mask."
        )
        health_level = _higher(health_level, "medium")
    elif air_key == "poor":
        health_items.append(
            "Air is poor — avoid outdoor exercise, wear a well-fitting mask if you go out, and keep "
            "windows closed."
        )
        health_level = _higher(health_level, "high")
    elif air_key == "very-poor":
        health_items.append(
            "Air is very poor — stay indoors as much as possible, avoid outdoor exercise and use a "
            "mask if you must go out."
        )
        health_level = _higher(health_level, "high")
    elif air_key == "severe":
        health_items.append(
            "Air is severe — avoid outdoor activity, keep windows closed, use a well-fitting N95 "
            "mask if you must go out and seek medical help if you have breathing trouble."
        )
        health_level = _higher(health_level, "high")

    if (heat_peak is not None and heat_peak >= 42) or (max_temp is not None and max_temp >= 42):
        shown = heat_peak if heat_peak is not None else max_temp
        health_items.append(
            f"Extreme heat: up to {round(shown)}°C (feels like) in the next 24 hours. Avoid outdoor "
            "work in the afternoon, drink water often and watch for heat exhaustion."
        )
        health_level = _higher(health_level, "high")
    elif (heat_peak is not None and heat_peak >= 37) or (max_temp is not None and max_temp >= 37):
        shown = heat_peak if heat_peak is not None else max_temp
        health_items.append(
            f"Hot hours ahead: up to {round(shown)}°C (feels like). Drink water often and avoid "
            "heavy outdoor work around midday and afternoon."
        )
        health_level = _higher(health_level, "medium")

    if max_uv is not None and max_uv >= 11:
        health_items.append(
            f"UV index may reach {round(max_uv)} (extreme): avoid direct sun around midday and use "
            "sunscreen, a hat and sunglasses."
        )
        health_level = _higher(health_level, "high")
    elif max_uv is not None and max_uv >= 6:
        health_items.append(
            f"UV index may reach {round(max_uv)}: use sunscreen, a hat and sunglasses around midday."
        )
        health_level = _higher(health_level, "medium")

    if max_humidity > 85 and (heat_peak is not None and heat_peak >= 30):
        health_items.append("Very humid air is likely: take breaks in a cool place and drink water.")
        health_level = _higher(health_level, "medium")

    if not health_items:
        health_items.append("Conditions look comfortable for normal outdoor activity.")

    # --- Transport ---------------------------------------------------------
    transport_items = []
    transport_level = "low"
    if max_precip >= 100:
        transport_items.append(
            "Very heavy rain is in the forecast: avoid flooded roads and underpasses, allow extra "
            "time and keep a backup route ready."
        )
        transport_level = _higher(transport_level, "high")
    elif max_precip >= 30:
        transport_items.append(
            "Heavy rain is possible: allow extra time, avoid waterlogged roads and keep rain gear handy."
        )
        transport_level = _higher(transport_level, "medium")
    elif max_rain_prob >= 60:
        transport_items.append("Rain is likely at times: carry rain gear and watch for slippery roads.")

    if max_wind >= 45:
        transport_items.append(
            "Very strong wind or gusts are forecast: two-wheelers and high-sided vehicles should "
            "avoid exposed roads and bridges."
        )
        transport_level = _higher(transport_level, "high")
    elif max_wind >= 25:
        transport_items.append(
            "Strong wind or gusts are possible: two-wheelers and high-sided vehicles should take "
            "care on open roads and bridges."
        )
        transport_level = _higher(transport_level, "medium")

    visibility = num(cur.get("visibility"))
    conditions = str(cur.get("conditions") or "").lower()
    if visibility is not None and visibility < 3:
        transport_items.append(
            "Low visibility: use fog lights, keep extra distance and avoid sudden braking."
        )
        transport_level = _higher(transport_level, "medium")
    elif any(word in conditions for word in ("fog", "haze", "mist", "smoke")) and (
        visibility is None or visibility < 5
    ):
        transport_items.append(
            "Fog or haze may reduce visibility: slow down, use fog lights and keep extra distance."
        )
        transport_level = _higher(transport_level, "medium")

    if aqi is not None and aqi >= 201:
        transport_items.append(
            "Air is poor: limit walking and cycling on busy roads, and use public transport or "
            "carpool where possible."
        )
        transport_level = _higher(transport_level, "medium")
    elif aqi is not None and aqi >= 101:
        transport_items.append(
            "Air is moderately polluted: sensitive commuters may want a mask for walking or "
            "two-wheeler trips."
        )

    if not transport_items:
        transport_items.append("Travel conditions look normal — follow usual road safety.")

    # --- Logistics ---------------------------------------------------------
    logistics_items = []
    logistics_level = "low"
    if max_precip >= 100:
        logistics_items.append(
            "Very heavy rain risk: move stock off low-lying floors, avoid flood-prone routes and "
            "keep a backup route ready."
        )
        logistics_level = _higher(logistics_level, "high")
    elif max_precip >= 30:
        logistics_items.append(
            "Heavy rain is possible: move stock away from low-lying storage and flood-prone routes, "
            "and keep a backup route ready."
        )
        logistics_level = _higher(logistics_level, "medium")
    elif max_rain_prob >= 60:
        logistics_items.append(
            "Rain is likely: keep waterproof covers handy for loading and outdoor storage."
        )

    if (heat_peak is not None and heat_peak >= 42) or (max_temp is not None and max_temp >= 42):
        logistics_items.append(
            "Extreme heat: protect heat-sensitive stock, pause outdoor loading in the afternoon and "
            "move deliveries to cooler hours."
        )
        logistics_level = _higher(logistics_level, "high")
    elif (heat_peak is not None and heat_peak >= 37) or (max_temp is not None and max_temp >= 37):
        logistics_items.append(
            "Hot hours ahead: protect heat-sensitive stock and move loading or deliveries to cooler hours."
        )
        logistics_level = _higher(logistics_level, "medium")

    if max_wind >= 45:
        logistics_items.append(
            "Very strong wind or gusts: pause open-road or coastal shipments and secure outdoor "
            "loading areas."
        )
        logistics_level = _higher(logistics_level, "high")
    elif max_wind >= 25:
        logistics_items.append(
            "Strong wind or gusts are possible: pause open-road or coastal shipments and secure "
            "outdoor loading areas."
        )
        logistics_level = _higher(logistics_level, "medium")

    if max_humidity > 85:
        logistics_items.append(
            "Very humid air: use dry, sealed storage and moisture-proof packaging for sensitive goods."
        )
        logistics_level = _higher(logistics_level, "medium")

    if aqi is not None and aqi >= 201:
        logistics_items.append(
            "Poor air quality: keep food, pharma and odour-sensitive goods sealed, and limit outdoor "
            "handling by workers."
        )
        logistics_level = _higher(logistics_level, "medium")
    elif aqi is not None and aqi >= 101:
        logistics_items.append(
            "Moderate air pollution: keep open food and sensitive goods covered during loading."
        )

    if not logistics_items:
        logistics_items.append("No extra precautions needed right now — keep routine monitoring.")

    return {
        "air_available": aqi is not None,
        "health": _group("health", "Health", "People and outdoor activity", health_level, health_items),
        "transport": _group("transport", "Transport", "Travel and commuting", transport_level, transport_items),
        "logistics": _group("logistics", "Logistics", "Stock, storage and deliveries", logistics_level, logistics_items),
    }
