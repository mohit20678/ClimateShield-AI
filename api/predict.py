"""Features 3,4,5,6: Prediction + Explainable AI + Supply Chain Actions + What-if + Alerts."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import numpy as np
import joblib
from shared import BaseHandler, reply, SEASON

BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(BASE, "models")
model = joblib.load(os.path.join(MODELS, "model.joblib"))
scaler = joblib.load(os.path.join(MODELS, "scaler.joblib"))
encoders = joblib.load(os.path.join(MODELS, "encoders.joblib"))

FEATURES = ["temperature", "humidity", "rainfall", "co2_level", "wind_speed",
            "season", "region"]
IMPORTANCE = dict(zip(FEATURES, [34.54, 23.62, 18.83, 17.46, 4.36, 0.87, 0.32]))

# Real training ranges from the 18,270-record dataset
RANGES = {
    "temperature": (18, 38), "humidity": (40, 85), "rainfall": (0, 12),
    "co2_level": (418, 425), "wind_speed": (5, 25),
}


def risk_label(idx):
    return list(encoders["target"].classes_)[idx]


def predict_one(values):
    s = encoders["season"].transform([values["season"]])[0]
    r = encoders["region"].transform([values["region"]])[0]
    x = np.array([[values["temperature"], values["humidity"], values["rainfall"],
                   values["co2_level"], values["wind_speed"], s, r]])
    x = scaler.transform(x)
    pred = model.predict(x)[0]
    probs = model.predict_proba(x)[0]
    return pred, probs


def explain(values, risk="low"):
    """Feature 3: Explainable AI - which inputs drove the result."""
    elevated = risk in ("medium", "high")
    out = []
    for key in ["temperature", "humidity", "rainfall", "wind_speed", "co2_level"]:
        v = values[key]
        lo, hi = RANGES[key]
        status = "high" if (elevated and v > hi) else ("low" if v < lo else "normal")
        out.append({"feature": key, "value": v, "status": status,
                    "importance": IMPORTANCE[key]})
    out.append({"feature": "season", "value": values["season"],
                "status": "high" if (elevated and values["season"] == "summer") else "normal",
                "importance": IMPORTANCE["season"]})
    out.append({"feature": "region", "value": values["region"],
                "status": "high" if (elevated and values["region"] == "tropical") else "normal",
                "importance": IMPORTANCE["region"]})
    out.sort(key=lambda d: -d["importance"])
    return out


def actions(risk, drivers):
    """Feature 4: Supply Chain Risk Assessment - practical actions."""
    base = {
        "low": ["Continue routine monitoring", "Keep normal stock levels", "No rerouting needed"],
        "medium": ["Identify alternate suppliers", "Buffer inventory 10-15%", "Review transport routes"],
        "high": ["Activate contingency plan", "Reroute shipments immediately", "Increase safety stock 25%"],
    }[risk]
    hot = [d["feature"] for d in drivers if d["status"] == "high"][:2]
    if "rainfall" in hot:
        base.append("Check flood-prone routes")
    if "wind_speed" in hot:
        base.append("Delay coastal shipments")
    if "temperature" in hot:
        base.append("Protect heat-sensitive cargo")
    return base


class handler(BaseHandler):
    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            d = json.loads(self.rfile.read(n).decode())

            # Validate
            for k in ["temperature","humidity","rainfall","co2_level","wind_speed"]:
                d[k] = float(d[k])
            if d["season"] not in list(encoders["season"].classes_):
                reply(self, 400, {"error": "Unknown season"}); return
            if d["region"] not in list(encoders["region"].classes_):
                reply(self, 400, {"error": "Unknown region"}); return

            pred, probs = predict_one(d)
            risk = risk_label(pred)
            labels = list(encoders["target"].classes_)
            drivers = explain(d, risk)

            # Human-readable reason from the factors that drove the result
            high = [f for f in drivers if f["status"] == "high"]
            phrases = {
                "temperature": lambda v: f"elevated temperature ({v}°C)",
                "humidity": lambda v: f"high humidity ({v}%)",
                "rainfall": lambda v: f"heavy rainfall ({v} mm)",
                "wind_speed": lambda v: f"strong winds ({v} km/h)",
                "season": lambda v: f"the {v} season",
                "region": lambda v: f"a {v} region",
            }
            reasons = [phrases[f["feature"]](f["value"]) for f in high[:3]]
            if reasons:
                reason = f"{risk.capitalize()} risk is driven by " + ", ".join(reasons) + "."
            else:
                reason = f"{risk.capitalize()} risk reflects stable conditions across all seven indicators."

            # 0-100 severity derived from class probabilities; separate from confidence.
            severity = round(float(
                probs[labels.index("low")] * 10
                + probs[labels.index("medium")] * 50
                + probs[labels.index("high")] * 90
            ))
            result = {
                "risk": risk,
                "probabilities": {labels[i]: round(float(probs[i]), 4) for i in range(len(labels))},
                "confidence": round(float(max(probs)), 4),
                "explanation": drivers,
                "reason": reason,
                "risk_score": severity,
                "actions": actions(risk, drivers),
                "alert": {
                    "active": risk == "high",
                    "level": risk,
                    "message": "Severe climate conditions. Activate contingency plan now." if risk == "high"
                               else "No critical alert. Continue monitoring." if risk == "low"
                               else "Elevated conditions. Prepare contingency measures.",
                    "city": d.get("city", ""),
                },
            }

            # Feature 5: What-if simulator - temperature scenarios (top driver)
            if d.get("whatif"):
                scenarios = []
                base = d["temperature"]
                for shift in (-5, 0, 5, 12):
                    v = dict(d)
                    v["temperature"] = round(base + shift, 1)
                    p, pr = predict_one(v)
                    scenarios.append({"temperature": v["temperature"],
                                      "risk": risk_label(p),
                                      "high_prob": round(float(pr[list(labels).index("high")]), 4)})
                result["whatif"] = scenarios

            reply(self, 200, result)
        except Exception as e:
            reply(self, 400, {"error": str(e)})
