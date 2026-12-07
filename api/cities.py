"""Feature 2: Interactive India Map - city data."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shared import BaseHandler, CITIES, reply

class handler(BaseHandler):
    def do_GET(self):
        data = [{"name": n, "region": v["region"], "x": v["x"], "y": v["y"],
                 "lat": v["lat"], "lon": v["lon"]} for n, v in CITIES.items()]
        reply(self, 200, {"cities": data, "total": len(data)})
