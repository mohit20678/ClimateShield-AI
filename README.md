![ClimateShield AI Banner](assets/banner.gif)

# 🌍 ClimateShield AI - Streamlit Web Application

## AI-Powered Climate Risk Prediction and Supply Chain Early Warning System

A **full-fledged, interactive web application** built with Streamlit that runs the actual trained Random Forest machine learning model for live climate risk prediction.

### 🚀 [👉 CLICK HERE TO VIEW THE LIVE WEBSITE 👈](https://climateshield-ai-5ct4fvd6anefeat9oxmxer.streamlit.app)

[![Live Site](https://img.shields.io/badge/●%20LIVE-Streamlit%20Cloud-00d4aa?style=for-the-badge&logo=streamlit)](https://climateshield-ai-5ct4fvd6anefeat9oxmxer.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-F79320?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/Internship-Project%202026-6366f1?style=for-the-badge)](https://github.com/mohit20678/ClimateShield-AI)

> **Live, interactive, and free to explore.** The app auto-updates from this repository — every push to `main` goes live within 2 minutes.

### 📄 Project Portfolio
The complete **6-page Project Portfolio PDF** (1M1B "Project to Portfolio" format) is available here:
[**ClimateShield_AI_Project_Portfolio.pdf**](ClimateShield_AI_Project_Portfolio.pdf)

It can also be downloaded directly from the **Team & About** page of the live website.

---

## 👥 Team Members

1. **Mohit Yogesh Hedau** - Machine Learning Lead
2. **Pranavi Udatha** - Data Science & Documentation

**Program:** AI/ML Internship Project 2026

---

## ✨ What Makes This Website Special

| Feature | Description |
|---------|-------------|
| 🔮 **Live ML Predictions** | Real-time inference using the trained Random Forest model |
| 📊 **Interactive Charts** | Plotly visualizations for feature importance, confusion matrix, and risk gauge |
| 🎨 **Custom Dark Theme** | "Boombastic" polished design with cyan accent, glassmorphism cards |
| 📱 **Fully Responsive** | Works seamlessly on mobile, tablet, and desktop |
| 📁 **Data Explorer** | Browse the 5,000-sample synthetic dataset with statistics |
| ⚡ **Cached Performance** | Model and dataset loaded once with smart caching |

---

## 📁 Project Structure

```
ClimateShield_Streamlit/
├── app.py                              # Home page (main entry point)
├── requirements.txt                    # Python dependencies
├── .streamlit/
│   └── config.toml                    # Theme & server configuration
├── data/
│   ├── climate_risk_dataset.csv        # Synthetic dataset (5,000 samples)
│   └── models/
│       ├── random_forest_climate_risk.joblib
│       ├── scaler.joblib
│       ├── label_encoders.joblib
│       └── feature_names.txt
├── utils/
│   ├── model_utils.py                  # Model loading & prediction helpers
│   └── style.py                        # Custom CSS & UI components
└── pages/
    ├── 1_🔮_Live_Prediction.py         # Interactive prediction page
    ├── 2_📊_Model_Performance.py       # Model metrics & visualizations
    ├── 3_⚙️_Features.py                # Features & dataset documentation
    └── 4_👥_Team.py                    # Team member profiles
```

---

## 🚀 Quick Start (Local)

```bash
# 1. Navigate to the project folder
cd C:\Users\ASUS\Desktop\ClimateShield_Streamlit

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python -m streamlit run app.py

# 4. Open in browser
# http://localhost:8501
```

---

## 🌐 Deploy Live on Streamlit Cloud (Free)

### Step 1: Push to GitHub
```bash
cd C:\Users\ASUS\Desktop\ClimateShield_Streamlit
git init
git add -A
git commit -m "ClimateShield AI - Streamlit Web App"
git branch -M main
git remote add origin https://github.com/mohit20678/ClimateShield-AI.git
git push -u origin main
```

### Step 2: Deploy on Streamlit Cloud
1. Go to **[share.streamlit.io](https://share.streamlit.io)**
2. Sign in with GitHub
3. Click **"New app"**
4. Fill in:
   - **Repository:** `mohit20678/ClimateShield-AI`
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Click **"Deploy"**
6. Your app will be live at: `https://<your-app-name>.streamlit.app`

---

## 📊 Model Information

| Attribute | Value |
|-----------|-------|
| Algorithm | Random Forest Classifier |
| Trees | 150 |
| Max Depth | 10 |
| Test Accuracy | 85.10% (on synthetic data) |
| Training Samples | 5,000 |
| Features | 7 environmental indicators |
| Classes | Low, Medium, High |

### Feature Importance
1. Season (25.64%)
2. Region (20.89%)
3. Humidity (19.36%)
4. Temperature (13.91%)
5. Rainfall (7.96%)
6. CO2 Level (6.37%)
7. Wind Speed (5.86%)

---

## ⚠️ Important Notice

> **This prototype uses synthetic demonstration data** for internship submission purposes only.
> The model has not been validated on real-world climate data.
> No carbon-emission savings or measured real-world impact is claimed.
> This system is intended for evaluation and educational purposes only.

---

## 🛠️ Technology Stack

- **Python 3.8+**
- **Streamlit** - Web application framework
- **scikit-learn** - Random Forest classifier
- **pandas / numpy** - Data processing
- **Plotly** - Interactive visualizations
- **joblib** - Model serialization

---

*© 2026 ClimateShield AI | AI/ML Internship Project | Mohit Yogesh Hedau & Pranavi Udatha*