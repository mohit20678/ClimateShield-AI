"""Shared helpers for ClimateShield AI: attribution, transport and the risk rules.

The future-risk score is a simple, documented rule set applied to live
forecast values from Google Weather. It is an early-warning signal, not a
trained-model prediction and not a guarantee that an event happens.
"""
import json
import math
from http.server import BaseHTTPRequestHandler

# ---------------------------------------------------------------------------
# Provider attribution (required by the Google Weather API terms)
# ---------------------------------------------------------------------------
PROVIDER = "Google Weather"
PROVIDER_URL = "https://developers.google.com/maps/documentation/weather"
ATTRIBUTION = "Source: Includes weather data from Google."
MAPS_ATTRIBUTION = "Google Maps"
MAPS_URL = "https://maps.google.com"

# ---------------------------------------------------------------------------
# Rule thresholds
# ---------------------------------------------------------------------------
HEAT_ELEVATED, HEAT_SEVERE = 37.0, 42.0      # deg C
RAIN_ELEVATED, RAIN_SEVERE = 30.0, 100.0     # mm (daily total or hourly amount)
WIND_ELEVATED, WIND_SEVERE = 25.0, 45.0      # km/h (sustained wind or gust, whichever is higher)
HUMIDITY_HIGH = 85.0                         # %

RULES = [
    {
        "key": "heat", "label": "Heat",
        "rule": "37\u00b0C or more is elevated (+1); 42\u00b0C or more is severe (+2)",
        "detail": "Hourly temperature for the next 24 hours; daily high for the 7-day view.",
    },
    {
        "key": "rain", "label": "Rain",
        "rule": "30 mm or more is elevated (+1); 100 mm or more is severe (+2)",
        "detail": "Rain amount in the hour for the next 24 hours; daily total for the 7-day view.",
    },
    {
        "key": "wind", "label": "Wind",
        "rule": "25 km/h or more is elevated (+1); 45 km/h or more is severe (+2)",
        "detail": "Uses whichever is higher: average wind speed or wind gust.",
    },
    {
        "key": "humidity", "label": "Humidity",
        "rule": "Above 85% adds +1",
        "detail": "Very humid air makes heat stress and spoilage more likely.",
    },
]

# Order used both for listing reasons and for picking the main action.
DRIVER_ORDER = ["heat", "rain", "wind", "humidity"]
# Tie-break order for the single recommended action (severe beats elevated first).
ACTION_PRIORITY = ["rain", "heat", "wind", "humidity"]

ACTION_TEXT = {
    "rain": "Move stock away from flood-prone routes and low-lying storage, and keep a backup route ready.",
    "heat": "Protect heat-sensitive stock and move loading or deliveries to cooler hours.",
    "wind": "Pause open-road or coastal shipments and secure outdoor loading areas until winds ease.",
    "humidity": "Use dry, sealed storage and moisture-proof packaging for sensitive goods.",
    "none": "No extra action needed right now \u2014 keep routine monitoring.",
}

COMPASS = [
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
]


def num(value, default=None):
    """Convert a value to a finite float, or return default."""
    try:
        if value is None or value == "":
            return default
        out = float(value)
        if math.isnan(out) or math.isinf(out):
            return default
        return out
    except (TypeError, ValueError):
        return default


def fmt_num(value, digits=1):
    """Format a number without trailing zeros (43.0 -> '43', 43.25 -> '43.3')."""
    text = f"{float(value):.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def compass_text(degrees):
    """Turn a wind direction in degrees into a compass label."""
    d = num(degrees)
    if d is None:
        return ""
    return COMPASS[int((d % 360) / 22.5 + 0.5) % 16]


def _points(value, elevated, severe):
    if value is None:
        return 0
    if value >= severe:
        return 2
    if value >= elevated:
        return 1
    return 0


def assess_risk(temp, rain, wind, humidity):
    """Score weather values with the documented rules.

    Each driver gives 0 (safe), 1 (elevated) or 2 (severe) points; humidity
    gives 1 point above 85%. Total points decide the level:
        0 -> low, 1 -> medium, 2 or more -> high
    Score (0-100) is 25 per point, capped at 100, so it lines up with the level.
    """
    t, r, w, h = num(temp), num(rain), num(wind), num(humidity)

    driver_points = {
        "heat": _points(t, HEAT_ELEVATED, HEAT_SEVERE),
        "rain": _points(r, RAIN_ELEVATED, RAIN_SEVERE),
        "wind": _points(w, WIND_ELEVATED, WIND_SEVERE),
        "humidity": 1 if (h is not None and h > HUMIDITY_HIGH) else 0,
    }

    reasons = []
    if driver_points["heat"] == 2:
        reasons.append(f"Very hot: {fmt_num(t)}\u00b0C (42\u00b0C or above)")
    elif driver_points["heat"] == 1:
        reasons.append(f"Hot: {fmt_num(t)}\u00b0C (37\u00b0C or above)")

    if driver_points["rain"] == 2:
        reasons.append(f"Very heavy rain: {fmt_num(r)} mm (100 mm or above)")
    elif driver_points["rain"] == 1:
        reasons.append(f"Heavy rain: {fmt_num(r)} mm (30 mm or above)")

    if driver_points["wind"] == 2:
        reasons.append(f"Very strong wind or gust: {fmt_num(w)} km/h (45 km/h or above)")
    elif driver_points["wind"] == 1:
        reasons.append(f"Strong wind or gust: {fmt_num(w)} km/h (25 km/h or above)")

    if driver_points["humidity"] == 1:
        reasons.append(f"Very humid: {fmt_num(h, 0)}% (above 85%)")

    total = sum(driver_points.values())
    level = "high" if total >= 2 else ("medium" if total == 1 else "low")
    score = min(100, total * 25)

    triggered = [k for k in ACTION_PRIORITY if driver_points[k] > 0]
    if triggered:
        primary = sorted(triggered, key=lambda k: (-driver_points[k], ACTION_PRIORITY.index(k)))[0]
        action = ACTION_TEXT[primary]
    else:
        primary = None
        action = ACTION_TEXT["none"]

    if not reasons:
        reasons = ["Safe: temperature, rain, wind and humidity are all within limits."]

    status_for = lambda p: "severe" if p >= 2 else ("elevated" if p == 1 else "safe")
    values = {"heat": (t, "\u00b0C"), "rain": (r, " mm"), "wind": (w, " km/h"), "humidity": (h, "%")}
    labels = {"heat": "Heat", "rain": "Rain", "wind": "Wind", "humidity": "Humidity"}
    drivers = []
    for key in DRIVER_ORDER:
        value, unit = values[key]
        drivers.append({
            "key": key,
            "label": labels[key],
            "value": round(value, 1) if value is not None else None,
            "unit": unit,
            "points": driver_points[key],
            "status": status_for(driver_points[key]),
        })

    return {
        "level": level,
        "score": score,
        "points": total,
        "max_points": 7,
        "reasons": reasons,
        "action": action,
        "primary_driver": primary,
        "drivers": drivers,
    }


# ---------------------------------------------------------------------------
# Tiny HTTP helpers shared by the serverless functions
# ---------------------------------------------------------------------------
def reply(self, code, obj, cache="no-store"):
    """Send a JSON response. `cache` is the Cache-Control header value."""
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    self.send_response(code)
    self.send_header("Content-Type", "application/json; charset=utf-8")
    self.send_header("Content-Length", str(len(body)))
    self.send_header("Cache-Control", cache)
    self.send_header("Access-Control-Allow-Origin", "*")
    self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
    self.send_header("Access-Control-Allow-Headers", "Content-Type")
    self.send_header("X-Content-Type-Options", "nosniff")
    self.end_headers()
    self.wfile.write(body)


class BaseHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, *args):
        # Keep request logs quiet and never print query strings (they can be sensitive).
        pass

    def do_GET(self):
        reply(self, 200, {"service": "ClimateShield AI shared helpers"})


# Vercel builds every .py file in api/ as a function, so keep a harmless handler here.
handler = BaseHandler
