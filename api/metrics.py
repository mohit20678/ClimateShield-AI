"""Rule-fidelity breakdown: confusion matrix and per-class metrics on held-out data."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv
import json
from shared import BaseHandler, reply

BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(BASE, "models")
DATA = os.path.join(BASE, "data", "climate_risk_combined.csv")


def compute():
    # Heavy imports live here so the cached JSON path stays instant on cold start.
    import joblib
    import numpy as np

    model = joblib.load(os.path.join(MODELS, "model.joblib"))
    scaler = joblib.load(os.path.join(MODELS, "scaler.joblib"))
    encoders = joblib.load(os.path.join(MODELS, "encoders.joblib"))
    LABELS = list(encoders["target"].classes_)

    rows = []
    with open(DATA, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    # deterministic systematic split (every 5th record held out), never random
    train, test = [], []
    for i, row in enumerate(rows):
        (test if i % 5 == 0 else train).append(row)

    def vec(row):
        s = encoders["season"].transform([row["season"]])[0]
        r = encoders["region"].transform([row["region"]])[0]
        return [float(row["temperature"]), float(row["humidity"]), float(row["rainfall"]),
                float(row["co2_level"]), float(row["wind_speed"]), s, r]

    xt = scaler.transform(np.array([vec(r) for r in train]))
    yt = encoders["target"].transform([r["climate_risk"] for r in train])
    model.fit(xt, yt)  # re-fit on train split for honest held-out metrics

    xv = scaler.transform(np.array([vec(r) for r in test]))
    yv = encoders["target"].transform([r["climate_risk"] for r in test])
    pred = model.predict(xv)

    cm = [[0]*3 for _ in range(3)]
    for a, b in zip(yv, pred):
        cm[int(a)][int(b)] += 1

    per_class = []
    for i, label in enumerate(LABELS):
        tp = cm[i][i]
        fp = sum(cm[k][i] for k in range(3) if k != i)
        fn = sum(cm[i][k] for k in range(3) if k != i)
        prec = tp/(tp+fp) if tp+fp else 0
        rec = tp/(tp+fn) if tp+fn else 0
        f1 = 2*prec*rec/(prec+rec) if prec+rec else 0
        per_class.append({"class": label, "precision": round(prec,4),
                          "recall": round(rec,4), "f1": round(f1,4), "support": tp+fn})
    correct = sum(cm[i][i] for i in range(3))
    return {"accuracy": round(correct/len(test),4), "test_records": len(test),
            "confusion_matrix": cm, "classes": LABELS, "per_class": per_class}


class handler(BaseHandler):
    def do_GET(self):
        try:
            # Precomputed by tools/build_metrics.py: instant, avoids an 11s refit.
            cached = os.path.join(BASE, "data", "metrics.json")
            if os.path.isfile(cached):
                with open(cached, encoding="utf-8") as f:
                    reply(self, 200, json.load(f))
                return
            reply(self, 200, compute())
        except Exception as e:
            reply(self, 500, {"error": str(e)})
