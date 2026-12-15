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
