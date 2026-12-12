"""
Combine Open-Meteo real data + Kaggle Indian Climate Dataset into one training file.
Both sources are real. Same transparent risk rules applied to both.
Run locally, then run train_combined.py.
"""
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE), "api", "data")
MODELS_DIR = os.path.join(os.path.dirname(BASE), "api", "models")
OM = os.path.join(BASE, "data", "climate_risk_real.csv")
KG = os.path.join(BASE, "data", "kaggle_indian_climate.csv")
OUT = os.path.join(DATA_DIR, "climate_risk_combined.csv")

REGION = {
    "Delhi":"temperate","Mumbai":"tropical","Chennai":"tropical","Kolkata":"tropical",
    "Hyderabad":"temperate","Bengaluru":"temperate","Pune":"temperate",
    "Ahmedabad":"arid","Jaipur":"arid","Lucknow":"temperate","Bhopal":"temperate",
}
SEASON = {1:"winter",2:"winter",3:"spring",4:"spring",5:"spring",6:"summer",
          7:"summer",8:"summer",9:"fall",10:"fall",11:"fall",12:"winter"}
CO2 = {2022:418.56, 2023:421.08, 2024:424.61, 2025:425.60}


def risk(temp, rain, wind, hum):
    score = 0
    if rain > 100 or temp > 42 or wind > 45: score += 2
    elif rain > 30 or temp > 37 or wind > 25: score += 1
    if hum > 85: score += 1
    return "high" if score >= 2 else ("medium" if score == 1 else "low")


def main():
    om = pd.read_csv(OM)
    om = om.rename(columns={"city":"City"})
    om["source"] = "Open-Meteo"

    kg = pd.read_csv(KG)
    kg.columns = [c.split(" (")[0].strip() for c in kg.columns]
    # map Kaggle columns to our schema
    kg2 = pd.DataFrame({
        "date": kg["Date"],
        "City": kg["City"],
        "temperature": kg["Temperature_Avg"],
        "humidity": kg["Humidity"],
        "rainfall": kg["Rainfall"],
        "wind_speed": kg["Wind_Speed"],
        "co2_level": kg["Date"].str.slice(0,4).astype(int).map(CO2),
        "season": kg["Date"].str.slice(5,7).astype(int).map(SEASON),
        "region": kg["City"].map(REGION).fillna("temperate"),
    })
    kg2["climate_risk"] = [
        risk(t, r, w, h) for t, r, w, h in
        zip(kg2.temperature, kg2.rainfall, kg2.wind_speed, kg2.humidity)
    ]
    kg2["source"] = "Kaggle"

    combined = pd.concat([om, kg2], ignore_index=True)
    combined = combined[["date","City","temperature","humidity","rainfall",
                         "co2_level","wind_speed","season","region","climate_risk","source"]]
    combined.to_csv(OUT, index=False)
    print("Combined:", len(combined), "real records")
    print(combined["source"].value_counts().to_string())
    print("\nRisk distribution:")
    print(combined["climate_risk"].value_counts().to_string())


if __name__ == "__main__":
    main()
