"""Proof of real data: raw records and dataset statistics from the actual CSV."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv
from shared import BaseHandler, reply

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "climate_risk_real.csv")


class handler(BaseHandler):
    def do_GET(self):
        rows = []
        with open(DATA, newline="", encoding="utf-8") as f:
            r = csv.DictReader(f)
            for row in r:
                rows.append(row)
        # evenly spaced real records across the whole file
        step = max(1, len(rows)//8)
        sample = rows[::step][:8]
        cities = sorted({x["city"] for x in rows})
        reply(self, 200, {
            "source": "Open-Meteo Historical Archive API",
            "url": "https://open-meteo.com/",
            "license": "CC BY 4.0",
            "total_records": len(rows),
            "cities": len(cities),
            "date_range": [rows[0]["date"], rows[-1]["date"]],
            "sample": sample,
            "note": "These are unmodified rows from the real dataset used to train the model."
        })
