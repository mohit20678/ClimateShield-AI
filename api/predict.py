import os, json
import numpy as np
import joblib
from http.server import BaseHTTPRequestHandler

BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(BASE, "models")
model = joblib.load(os.path.join(MODELS, "model.joblib"))
scaler = joblib.load(os.path.join(MODELS, "scaler.joblib"))
encoders = joblib.load(os.path.join(MODELS, "encoders.joblib"))

def reply(self, code, obj):
    self.send_response(code)
    self.send_header("Content-Type", "application/json")
    self.send_header("Access-Control-Allow-Origin", "*")
    self.end_headers()
    self.wfile.write(json.dumps(obj).encode())

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n).decode())
            s = encoders["season"].transform([data["season"]])[0]
            r = encoders["region"].transform([data["region"]])[0]
            x = np.array([[data["temperature"], data["humidity"], data["rainfall"],
                           data["co2_level"], data["wind_speed"], s, r]])
            x = scaler.transform(x)
            pred = model.predict(x)[0]
            probs = model.predict_proba(x)[0]
            labels = list(encoders["target"].classes_)
            reply(self, 200, {
                "risk": labels[pred],
                "probabilities": {labels[i]: round(float(probs[i]), 4) for i in range(len(labels))},
                "confidence": round(float(max(probs)), 4)
            })
        except Exception as e:
            reply(self, 400, {"error": str(e)})
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
