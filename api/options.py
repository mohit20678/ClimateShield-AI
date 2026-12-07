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
    def do_GET(self):
        reply(self, 200, {
            "seasons": list(encoders["season"].classes_),
            "regions": list(encoders["region"].classes_)
        })
