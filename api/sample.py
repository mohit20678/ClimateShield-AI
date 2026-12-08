"""Proof of real data: raw records and stats from both real sources."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv
from shared import BaseHandler, reply

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "climate_risk_combined.csv")


class handler(BaseHandler):
    def do_GET(self):
        rows = []
        with open(DATA, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                rows.append(row)
        step = max(1, len(rows)//8)
        sample = rows[::step][:8]
        cities = sorted({x.get("City") or x.get("city", "") for x in rows})
        reply(self, 200, {
            "sources": [
                {"name": "Open-Meteo Historical Archive", "url": "https://open-meteo.com/", "license": "CC BY 4.0", "records": 10960},
                {"name": "Kaggle - Indian Climate Dataset 2024-2025", "url": "https://www.kaggle.com/datasets/ankushnarwade/indian-climate-dataset-20242025", "license": "CC BY 4.0", "records": 7310},
            ],
            "total_records": len(rows),
            "cities": len(cities),
            "date_range": [rows[0]["date"], rows[-1]["date"]],
            "sample": sample,
            "note": "Unmodified rows from the real datasets used to train the model."
        })
