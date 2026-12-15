"""Live Risk Board: current risk for all 10 cities from real live weather."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import urllib.parse
import urllib.request
import numpy as np
import joblib
from concurrent.futures import ThreadPoolExecutor
from shared import BaseHandler, CITIES, SEASON, reply

BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(BASE, "models")
model = joblib.load(os.path.join(MODELS, "model.joblib"))
scaler = joblib.load(os.path.join(MODELS, "scaler.joblib"))
encoders = joblib.load(os.path.join(MODELS, "encoders.joblib"))
LABELS = list(encoders["target"].classes_)


def city_weather(name, info):
    q = urllib.parse.urlencode({
        "latitude": info["lat"], "longitude": info["lon"],
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "auto",
    })
    url = "https://api.open-meteo.com/v1/forecast?" + q
    with urllib.request.urlopen(url, timeout=10) as r:
        d = json.load(r)
    c = d["current"]
    return {
        "temperature": float(c["temperature_2m"]),
        "humidity": float(c["relative_humidity_2m"]),
        "rainfall": float(c["precipitation"]),
        "wind_speed": float(c["wind_speed_10m"]),
        "season": SEASON.get(int(c["time"][5:7]), "summer"),
        "region": info["region"],
        "observed_at": c["time"],
    }


def assess(name, stress=False):
    info = CITIES[name]
    w = city_weather(name, info)
    if stress:
        # Honest scenario: hotter + heavier rain than the live observation
        w["temperature"] = round(w["temperature"] + 12, 1)
        w["rainfall"] = round(w["rainfall"] * 6 + 120, 1)
        w["humidity"] = min(100, w["humidity"] + 15)
        w["wind_speed"] = round(w["wind_speed"] * 1.8, 1)
    s = encoders["season"].transform([w["season"]])[0]
    r = encoders["region"].transform([w["region"]])[0]
    x = np.array([[w["temperature"], w["humidity"], w["rainfall"], 424.61,
                   w["wind_speed"], s, r]])
    x = scaler.transform(x)
    p = model.predict(x)[0]
    probs = model.predict_proba(x)[0]
    return {
        "city": name, "region": info["region"],
        "temperature": w["temperature"], "humidity": w["humidity"],
        "rainfall": w["rainfall"], "wind_speed": w["wind_speed"],
        "season": w["season"], "observed_at": w["observed_at"],
        "risk": LABELS[p], "confidence": round(float(max(probs)), 4),
        "scenario": "stress" if stress else "current",
        "source": "Open-Meteo live weather" + (" + stress scenario" if stress else ""),
    }


class handler(BaseHandler):
    def do_GET(self):
        try:
            import urllib.parse
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            stress = q.get("scenario", ["current"])[0] == "stress"
            with ThreadPoolExecutor(max_workers=5) as ex:
                results = list(ex.map(lambda n: assess(n, stress), CITIES.keys()))
            order = {"high": 0, "medium": 1, "low": 2}
            results.sort(key=lambda d: (order[d["risk"]], -d["confidence"]))
            reply(self, 200, {"cities": results, "total": len(results),
                              "scenario": "stress" if stress else "current",
                              "source": "Open-Meteo live weather + Random Forest model"})
        except Exception as e:
            reply(self, 500, {"error": str(e)})
