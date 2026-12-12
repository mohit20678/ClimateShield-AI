"""Train Random Forest on combined real data (Open-Meteo + Kaggle)."""
import os
import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE), "api", "data")
MODELS_DIR = os.path.join(os.path.dirname(BASE), "api", "models")
DATA = os.path.join(DATA_DIR, "climate_risk_combined.csv")
MODELS = os.path.join(os.path.dirname(BASE), "api", "models")

FEATURES = ["temperature","humidity","rainfall","co2_level","wind_speed",
            "season_encoded","region_encoded"]

def main():
    df = pd.read_csv(DATA)
    le_s, le_r, le_t = LabelEncoder(), LabelEncoder(), LabelEncoder()
    df["season_encoded"] = le_s.fit_transform(df["season"])
    df["region_encoded"] = le_r.fit_transform(df["region"])
    y = le_t.fit_transform(df["climate_risk"])
    X = df[FEATURES].values
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=42, stratify=y)

    model = RandomForestClassifier(
        n_estimators=200, max_depth=12, min_samples_split=5, min_samples_leaf=2,
        class_weight="balanced", random_state=42, n_jobs=-1)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    acc = accuracy_score(yte, pred)
    print(f"COMBINED DATA TEST ACCURACY: {acc*100:.2f}% on {len(yte)} held-out records")
    print(classification_report(yte, pred, target_names=le_t.classes_, zero_division=0))
    print("Confusion matrix:")
    print(confusion_matrix(yte, pred))

    joblib.dump(model, os.path.join(MODELS, "model.joblib"))
    joblib.dump(scaler, os.path.join(MODELS, "scaler.joblib"))
    joblib.dump({"season":le_s,"region":le_r,"target":le_t}, os.path.join(MODELS, "encoders.joblib"))
    with open(os.path.join(MODELS, "metrics.txt"), "w") as f:
        f.write(f"accuracy={acc:.4f}\nrecords={len(df)}\n")
        f.write("sources=Open-Meteo (10,960) + Kaggle Indian Climate Dataset (7,310)\n")
    print(f"\nModel saved. Trained on {len(df):,} real records from both sources.")

if __name__ == "__main__":
    main()
