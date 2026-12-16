"""Feature 1 + forecast: real current and future weather from Open-Meteo (no API key)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json
import urllib.parse
import urllib.request
from shared import BaseHandler, CITIES, LOCATIONS, SEASON, reply, risk_from_weather

# Fixed annual mean (NOAA 2024). Not a live city-level input.
CO2 = 424.61


def hourly_forecast(d, current_time):
    """Risk for +3h, +6h, +12h and +24h using the documented threshold rule."""
    h = d.get("hourly") or {}
    times = h.get("time") or []
    if not times:
        return []
    start = 0
    for i, t in enumerate(times):
        if t >= current_time:
            start = i
            break
    rows = []
    for offset in (3, 6, 12, 24):
        i = start + offset
        if i >= len(times):
            continue
        temp = float(h["temperature_2m"][i])
        hum = float(h["relative_humidity_2m"][i])
        rain = float(h["precipitation"][i])
        wind = float(h["wind_speed_10m"][i])
        rows.append({
            "label": f"+{offset}h", "time": times[i],
            "temperature": temp, "humidity": hum, "rainfall": rain,
            "wind_speed": wind, "season": SEASON.get(int(times[i][5:7]), "summer"),
            "risk": risk_from_weather(temp, rain, wind, hum),
        })
    return rows


def daily_forecast(d):
    """Seven-day daily risk from Open-Meteo daily forecast variables."""
    day = d.get("daily") or {}
    times = day.get("time") or []
    rows = []
    for i, t in enumerate(times):
        temp = float(day["temperature_2m_max"][i])
        rain = float(day["precipitation_sum"][i])
        hum_raw = (day.get("relative_humidity_2m_mean") or [None] * len(times))[i]
        hum = float(hum_raw) if hum_raw is not None else 65.0
        wind = float(day["wind_speed_10m_max"][i])
        rows.append({
            "label": t[5:], "time": t,
            "temperature": temp, "humidity": hum, "rainfall": rain,
            "wind_speed": wind, "season": SEASON.get(int(t[5:7]), "summer"),
            "risk": risk_from_weather(temp, rain, wind, hum),
        })
    return rows


def fetch_weather(lat, lon):
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "daily": "temperature_2m_max,precipitation_sum,relative_humidity_2m_mean,wind_speed_10m_max",
        "forecast_days": 7,
        "timezone": "auto",
    })
    url = "https://api.open-meteo.com/v1/forecast?" + q
    with urllib.request.urlopen(url, timeout=20) as r:
        d = json.load(r)
    c = d["current"]
    month = int(c["time"][5:7])
    return {
        "temperature": float(c["temperature_2m"]),
        "humidity": float(c["relative_humidity_2m"]),
        "rainfall": float(c["precipitation"]),
        "wind_speed": float(c["wind_speed_10m"]),
        "season": SEASON.get(month, "summer"),
        "observed_at": c["time"],
        "source": "Open-Meteo live + forecast API",
        "co2_level": CO2,
        "hourly_forecast": hourly_forecast(d, c["time"]),
        "daily_forecast": daily_forecast(d),
    }


class handler(BaseHandler):
    def do_GET(self):
        try:
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            city = q.get("city", ["Delhi"])[0]
            if city not in LOCATIONS:
                reply(self, 400, {"error": "Unknown city or state"}); return
            info = LOCATIONS[city]
            w = fetch_weather(info["lat"], info["lon"])
            w["city"] = city
            w["region"] = info["region"]
            reply(self, 200, w)
        except Exception as e:
            reply(self, 500, {"error": str(e)})
