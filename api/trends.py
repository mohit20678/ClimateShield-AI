"""Feature 7: Historical Trend Dashboard - real monthly averages from dataset."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import csv
import os
from collections import defaultdict
from shared import BaseHandler, reply

BASE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(BASE, "data", "climate_risk_combined.csv")


def monthly(city=None):
    agg = defaultdict(lambda: {"t": [], "r": []})
    with open(CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row_city = row.get("City") or row.get("city", "")
            if city and row_city != city:
                continue
            m = int(row["date"][5:7])
            agg[m]["t"].append(float(row["temperature"]))
            agg[m]["r"].append(float(row["rainfall"]))
    out = []
    for m in range(1, 13):
        t = agg[m]["t"]; r = agg[m]["r"]
        out.append({
            "month": m,
            "temp": round(sum(t)/len(t), 1) if t else 0,
            "rain": round(sum(r)/len(r), 1) if r else 0,
        })
    return out


class handler(BaseHandler):
    def do_GET(self):
        try:
            import urllib.parse
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            city = q.get("city", [None])[0]
            if city and city not in ("ALL", ""):
                data = monthly(city)
            else:
                data = monthly()
            reply(self, 200, {"scope": city or "ALL", "months": data,
                              "source": "18,270 real records: Open-Meteo + Kaggle, 2022-2025"})
        except Exception as e:
            reply(self, 500, {"error": str(e)})
