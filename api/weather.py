"""Feature 1: Live Weather Integration - real current weather from Open-Meteo."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json
import urllib.parse
import urllib.request
from shared import BaseHandler, CITIES, SEASON, reply


def fetch_weather(lat, lon):
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "auto",
    })
    url = "https://api.open-meteo.com/v1/forecast?" + q
    with urllib.request.urlopen(url, timeout=15) as r:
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
        "source": "Open-Meteo live forecast API",
    }


class handler(BaseHandler):
    def do_GET(self):
        try:
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            city = q.get("city", ["Delhi"])[0]
            if city not in CITIES:
                reply(self, 400, {"error": "Unknown city"}); return
            info = CITIES[city]
            w = fetch_weather(info["lat"], info["lon"])
            w["city"] = city
            w["region"] = info["region"]
            # CO2: published annual mean (2024 NOAA). Documented in README.
            w["co2_level"] = 424.61
            reply(self, 200, w)
        except Exception as e:
            reply(self, 500, {"error": str(e)})
