"""Shared helpers for ClimateShield AI Vercel functions."""
import os
import json
import csv
from http.server import BaseHTTPRequestHandler

BASE = os.path.dirname(os.path.abspath(__file__))

CITIES = {
    "Delhi": {"lat": 28.6139, "lon": 77.2090, "region": "temperate", "x": 32.4, "y": 27.0},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777, "region": "tropical", "x": 18.8, "y": 58.9},
    "Chennai": {"lat": 13.0827, "lon": 80.2707, "region": "tropical", "x": 42.1, "y": 78.9},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639, "region": "tropical", "x": 67.5, "y": 47.2},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867, "region": "temperate", "x": 36.5, "y": 64.5},
    "Bengaluru": {"lat": 12.9716, "lon": 77.5946, "region": "temperate", "x": 33.6, "y": 79.3},
    "Pune": {"lat": 18.5204, "lon": 73.8567, "region": "temperate", "x": 21.9, "y": 60.7},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714, "region": "arid", "x": 17.8, "y": 45.7},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873, "region": "arid", "x": 28.0, "y": 32.7},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462, "region": "temperate", "x": 44.2, "y": 32.9},
}

SEASON = {1:"winter",2:"winter",3:"spring",4:"spring",5:"spring",
          6:"summer",7:"summer",8:"summer",9:"fall",10:"fall",11:"fall",12:"winter"}

# All 28 states. Live weather is fetched for the state capital.
STATES = {
    "Andhra Pradesh":     {"capital": "Amaravati",            "lat": 16.5131, "lon": 80.5165, "region": "tropical"},
    "Arunachal Pradesh":  {"capital": "Itanagar",             "lat": 27.0844, "lon": 93.6053, "region": "temperate"},
    "Assam":              {"capital": "Dispur",               "lat": 26.1433, "lon": 91.7898, "region": "tropical"},
    "Bihar":              {"capital": "Patna",                "lat": 25.5941, "lon": 85.1376, "region": "tropical"},
    "Chhattisgarh":       {"capital": "Raipur",               "lat": 21.2514, "lon": 81.6296, "region": "tropical"},
    "Goa":                {"capital": "Panaji",               "lat": 15.4909, "lon": 73.8278, "region": "tropical"},
    "Gujarat":            {"capital": "Gandhinagar",          "lat": 23.2156, "lon": 72.6369, "region": "arid"},
    "Haryana":            {"capital": "Chandigarh",           "lat": 30.7333, "lon": 76.7794, "region": "arid"},
    "Himachal Pradesh":   {"capital": "Shimla",               "lat": 31.1048, "lon": 77.1734, "region": "temperate"},
    "Jharkhand":          {"capital": "Ranchi",               "lat": 23.3441, "lon": 85.3096, "region": "tropical"},
    "Karnataka":          {"capital": "Bengaluru",            "lat": 12.9716, "lon": 77.5946, "region": "temperate"},
    "Kerala":             {"capital": "Thiruvananthapuram",   "lat":  8.5241, "lon": 76.9366, "region": "tropical"},
    "Madhya Pradesh":     {"capital": "Bhopal",               "lat": 23.2599, "lon": 77.4126, "region": "tropical"},
    "Maharashtra":        {"capital": "Mumbai",               "lat": 19.0760, "lon": 72.8777, "region": "tropical"},
    "Manipur":            {"capital": "Imphal",               "lat": 24.8170, "lon": 93.9368, "region": "tropical"},
    "Meghalaya":          {"capital": "Shillong",             "lat": 25.5788, "lon": 91.8933, "region": "temperate"},
    "Mizoram":            {"capital": "Aizawl",               "lat": 23.7271, "lon": 92.7176, "region": "tropical"},
    "Nagaland":           {"capital": "Kohima",               "lat": 25.6751, "lon": 94.1086, "region": "temperate"},
    "Odisha":             {"capital": "Bhubaneswar",          "lat": 20.2961, "lon": 85.8245, "region": "tropical"},
    "Punjab":             {"capital": "Chandigarh",           "lat": 30.7333, "lon": 76.7794, "region": "temperate"},
    "Rajasthan":          {"capital": "Jaipur",               "lat": 26.9124, "lon": 75.7873, "region": "arid"},
    "Sikkim":             {"capital": "Gangtok",              "lat": 27.3389, "lon": 88.6065, "region": "temperate"},
    "Tamil Nadu":         {"capital": "Chennai",              "lat": 13.0827, "lon": 80.2707, "region": "tropical"},
    "Telangana":          {"capital": "Hyderabad",            "lat": 17.3850, "lon": 78.4867, "region": "temperate"},
    "Tripura":            {"capital": "Agartala",             "lat": 23.8315, "lon": 91.2868, "region": "tropical"},
    "Uttar Pradesh":      {"capital": "Lucknow",              "lat": 26.8467, "lon": 80.9462, "region": "temperate"},
    "Uttarakhand":        {"capital": "Dehradun",             "lat": 30.3165, "lon": 78.0322, "region": "temperate"},
    "West Bengal":        {"capital": "Kolkata",              "lat": 22.5726, "lon": 88.3639, "region": "tropical"},
}

# Everything the app can fetch weather and predict for.
LOCATIONS = {**CITIES, **STATES}


def project(lat, lon):
    """Approximate lat/lon -> India map coordinates (viewBox 0 0 100 100).
    Affine fit on the 10 city anchors; max error 0.05 map units."""
    return (round(-210.4779 + 3.146133 * lon, 2),
            round(122.6236 - 3.341737 * lat, 2))


def season_for_month(m):
    return SEASON.get(int(m), "summer")


def risk_from_weather(temp, rain, wind, hum):
    """Documented threshold rule; identical to tools/build_combined.py.

    Forecasts use the same rule that produced the training labels, so the
    future timeline is rule-based risk, not a claim about real disasters.
    """
    score = 0
    if rain > 100 or temp > 42 or wind > 45:
        score += 2
    elif rain > 30 or temp > 37 or wind > 25:
        score += 1
    if hum > 85:
        score += 1
    return "high" if score >= 2 else ("medium" if score == 1 else "low")


def reply(self, code, obj):
    self.send_response(code)
    self.send_header("Content-Type", "application/json")
    self.send_header("Access-Control-Allow-Origin", "*")
    self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    self.send_header("Access-Control-Allow-Headers", "Content-Type")
    self.end_headers()
    self.wfile.write(json.dumps(obj).encode())


class BaseHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, *args):
        pass

    def do_GET(self):
        reply(self, 200, {"service": "ClimateShield shared helpers"})


handler = BaseHandler
