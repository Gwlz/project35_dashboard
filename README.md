# Project 35 - Simple XAI Cybersecurity Dashboard

This is a simple early-stage Streamlit prototype for:

**Project 35 - Designing an Interactive Explainable AI & Trust-Aware Visualization System for Cybersecurity Decision Support**

This version does **not** connect to the trained backend yet. It is designed to look like the work of two university students after around three weeks of development.

## What it includes

- Simple SOC overview dashboard
- Manual alert creation
- Demo confidence and risk levels
- Simple alert explanation page
- Placeholder feature importance chart
- Trust and analyst review page
- Notes showing where the backend can be added later

## What is not included yet

- Real XGBoost backend
- Real scaler integration
- Real SHAP explanations
- Database storage
- Login system
- Live network data

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```

If that does not work, try:

```bash
python -m streamlit run app.py
```
