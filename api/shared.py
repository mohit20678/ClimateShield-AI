"""Shared helpers for ClimateShield AI Vercel functions."""
import os
import json
import csv
from http.server import BaseHTTPRequestHandler

BASE = os.path.dirname(os.path.abspath(__file__))

CITIES = {
    "Delhi": {"lat": 28.6139, "lon": 77.2090, "region": "temperate", "x": 63, "y": 22},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777, "region": "tropical", "x": 35, "y": 58},
    "Chennai": {"lat": 13.0827, "lon": 80.2707, "region": "tropical", "x": 80, "y": 82},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639, "region": "tropical", "x": 90, "y": 40},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867, "region": "temperate", "x": 62, "y": 66},
    "Bengaluru": {"lat": 12.9716, "lon": 77.5946, "region": "temperate", "x": 52, "y": 83},
    "Pune": {"lat": 18.5204, "lon": 73.8567, "region": "temperate", "x": 42, "y": 68},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714, "region": "arid", "x": 33, "y": 42},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873, "region": "arid", "x": 50, "y": 30},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462, "region": "temperate", "x": 75, "y": 25},
}

SEASON = {1:"winter",2:"winter",3:"spring",4:"spring",5:"spring",
          6:"summer",7:"summer",8:"summer",9:"fall",10:"fall",11:"fall",12:"winter"}


def season_for_month(m):
    return SEASON.get(int(m), "summer")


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
