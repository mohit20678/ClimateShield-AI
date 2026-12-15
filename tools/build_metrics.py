"""Build api/data/metrics.json once, so /api/metrics is instant on Vercel.

Run after retraining or changing the dataset:
    python tools/build_metrics.py

It refits the model on the 80% training split, evaluates on the held-out
every-5th record, and stores the result. api/metrics.py serves this file and
falls back to computing live only if the file is missing.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "api"))

import metrics  # noqa: E402  (api/metrics.py)


def main():
    result = metrics.compute()
    out = os.path.join(ROOT, "api", "data", "metrics.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {out}")
    print(f"accuracy={result['accuracy']} on {result['test_records']} held-out records")


if __name__ == "__main__":
    main()
