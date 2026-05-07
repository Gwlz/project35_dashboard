# Project 35: Quantum-DevSecOps Command Center

**Designing an Interactive Explainable AI & Trust-Aware Visualization System for Cybersecurity Decision Support**

This repository contains the full-stack deployment for Project 35. It bridges the gap between complex algorithmic threat detection and human-in-the-loop security operations by integrating a machine learning backend with an interactive frontend.

## 🧠 Architecture
This system utilizes a "Local Artifact Integration" architecture to guarantee sub-millisecond rendering for SOC analysts.
* **Backend Inference:** XGBoost (`scikit-learn` & `xgboost`) 
* **Explainable AI (XAI):** Local feature attribution via `shap` (SHapley Additive exPlanations)
* **Frontend UI:** `streamlit`

## ✨ Core Capabilities
* **Live Threat Interception:** Analysts can input core network flow parameters (e.g., based on the UNSW-NB15 dataset structure) to generate live predictions.
* **Sub-Millisecond Explainability:** The system bypasses black-box AI by rendering real-time SHAP Waterfall charts, calculating the exact mathematical marginal contribution of every feature.
* **Dynamic Threat Summaries:** Plain-English translations of high-priority model features reduce analyst cognitive load.
* **Trust & Review Logging:** Analysts can log decisions (Escalate, Monitor, Dismiss) based on model confidence and calculated uncertainty scores.

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/project35_dashboard-main.git](https://github.com/YOUR_USERNAME/project35_dashboard-main.git)
   cd project35_dashboard-main
