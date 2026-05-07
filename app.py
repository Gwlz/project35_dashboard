import streamlit as st
import pandas as pd
import numpy as np
import joblib
import xgboost as xgb
import shap
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(
    page_title="Project 35 XAI Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# -----------------------------
# 1. Load Backend ML Artifacts
# -----------------------------
@st.cache_resource
def load_ml_artifacts():
    try:
        model = joblib.load('xgboost_quantum_sec.pkl')
        scaler = joblib.load('scaler_quantum_sec.pkl')
        features = joblib.load('features_quantum_sec.pkl')
        explainer = shap.TreeExplainer(model)
        return model, scaler, features, explainer
    except Exception as e:
        st.error(f"Error loading models: {e}. Make sure the .pkl files are in the same folder.")
        return None, None, None, None

model, scaler, feature_names, explainer = load_ml_artifacts()

RISK_COLOURS = {
    "Low": "#2ecc71",
    "Medium": "#f1c40f",
    "High": "#e67e22",
    "Critical": "#e74c3c",
}

DEFAULT_ALERTS = [
    {
        "id": 1,
        "time": "09:12",
        "title": "Unusual outbound traffic",
        "source_ip": "10.0.2.15",
        "destination_ip": "185.199.108.153",
        "attack_type": "Possible Data Exfiltration",
        "risk": "High",
        "confidence": 82,
        "status": "Needs Review",
        "reason": "Large outbound data transfer from an internal host to an external destination.",
        "top_reason": "High destination bytes",
        "analyst_decision": "Not reviewed",
        "shap_values": None
    }
]

if "alerts" not in st.session_state:
    st.session_state.alerts = DEFAULT_ALERTS.copy()

if "next_id" not in st.session_state:
    st.session_state.next_id = 2

if "selected_alert_id" not in st.session_state:
    st.session_state.selected_alert_id = 1

def get_risk_from_confidence(confidence: int) -> str:
    if confidence >= 85:
        return "Critical"
    if confidence >= 70:
        return "High"
    if confidence >= 40:
        return "Medium"
    return "Low"

def make_alert_dataframe() -> pd.DataFrame:
    return pd.DataFrame(st.session_state.alerts)

def add_alert(title, source_ip, destination_ip, attack_type, confidence, reason, top_reason, shap_vals=None):
    risk = get_risk_from_confidence(confidence)
    st.session_state.alerts.insert(0, {
        "id": st.session_state.next_id,
        "time": datetime.now().strftime("%H:%M"),
        "title": title,
        "source_ip": source_ip,
        "destination_ip": destination_ip,
        "attack_type": attack_type,
        "risk": risk,
        "confidence": confidence,
        "status": "Needs Review",
        "reason": reason,
        "top_reason": top_reason,
        "analyst_decision": "Not reviewed",
        "shap_values": shap_vals
    })
    st.session_state.selected_alert_id = st.session_state.next_id
    st.session_state.next_id += 1

def update_decision(alert_id, decision):
    for alert in st.session_state.alerts:
        if alert["id"] == alert_id:
            alert["analyst_decision"] = decision
            if decision == "Dismiss":
                alert["status"] = "Closed"
            elif decision == "Escalate":
                alert["status"] = "Escalated"
            else:
                alert["status"] = "Monitoring"
            break

st.markdown(
    """
    <style>
    .main-title { font-size: 34px; font-weight: 800; margin-bottom: 0px; }
    .sub-title { color: #6b7280; font-size: 16px; margin-top: 0px; }
    .risk-pill { padding: 4px 10px; border-radius: 999px; font-size: 13px; font-weight: 700; color: white; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<p class="main-title">Project 35 - XAI </p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Interactive prototype for explainable and trust-aware cybersecurity decision support.</p>', unsafe_allow_html=True)

with st.sidebar:
    st.header("Project Details")
    st.write("Explainable AI & Trust-Aware Visualization System")
    st.divider()
    st.caption("Backend Status")
    if model is not None:
        st.success("XGBoost & SHAP Connected")
    else:
        st.error("Model Missing")

page = st.radio("Choose page", ["Dashboard", "Live Threat Analysis", "Explain Alert", "Trust & Review"], horizontal=True)

alerts_df = make_alert_dataframe()

if page == "Dashboard":
    st.subheader("SOC Overview")
    
    total_alerts = len(alerts_df)
    open_alerts = len(alerts_df[alerts_df["status"].isin(["Open", "Needs Review", "Monitoring"])])
    high_alerts = len(alerts_df[alerts_df["risk"].isin(["High", "Critical"])])
    avg_confidence = int(alerts_df["confidence"].mean()) if total_alerts > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total alerts", total_alerts)
    col2.metric("Open / review", open_alerts)
    col3.metric("High risk", high_alerts)
    col4.metric("Average confidence", f"{avg_confidence}%")
    st.divider()

    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        st.markdown("### Alert list")
        display_df = alerts_df[["time", "title", "source_ip", "attack_type", "risk", "confidence", "status"]]
        st.dataframe(display_df, use_container_width=True, hide_index=True)

    with col_b:
        st.markdown("### Alerts by risk")
        risk_counts = alerts_df["risk"].value_counts().reindex(["Low", "Medium", "High", "Critical"], fill_value=0)
        st.bar_chart(risk_counts)

elif page == "Live Threat Analysis":
    st.subheader("Live Threat Interception (XGBoost + SHAP)")
    st.write("Input core network parameters to generate a live model prediction.")

    with st.form("add_alert_form"):
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Alert title", value="Live Model Inference")
            source_ip = st.text_input("Source IP", value="10.0.2.18")
            destination_ip = st.text_input("Destination IP", value="203.0.113.77")
            
        with col2:
            st.markdown("**Top Network Features (UNSW-NB15)**")
            sttl = st.number_input("Source TTL (sttl)", value=254)
            ct_state_ttl = st.number_input("State TTL (ct_state_ttl)", value=2)
            sbytes = st.number_input("Source Bytes (sbytes)", value=12450)
            sload = st.number_input("Source Load (sload)", value=130000.0)

        submitted = st.form_submit_button("Run Analysis & Add to Dashboard")
        
        if submitted and model is not None:
            # 1. Build the array mapped to the exact 190 features
            raw_data = np.zeros((1, len(feature_names)))
            if 'sttl' in feature_names: raw_data[0, feature_names.index('sttl')] = sttl
            if 'ct_state_ttl' in feature_names: raw_data[0, feature_names.index('ct_state_ttl')] = ct_state_ttl
            if 'sbytes' in feature_names: raw_data[0, feature_names.index('sbytes')] = sbytes
            if 'sload' in feature_names: raw_data[0, feature_names.index('sload')] = sload
            
            # 2. Scale and Predict
            scaled_data = scaler.transform(raw_data)
            probability = model.predict_proba(scaled_data)[0][1]
            confidence = int(probability * 100)
            
            # 3. Generate SHAP Values
            shap_vals = explainer(scaled_data)
            
            # 4. Extract Top Reason dynamically
            top_feature_idx = np.argmax(np.abs(shap_vals.values[0]))
            dynamic_top_reason = feature_names[top_feature_idx]
            
            attack_type = "Exploit / Suspicious" if confidence > 50 else "Benign"
            dynamic_reason = f"Model predicts {attack_type} based on flow characteristics."

            add_alert(title, source_ip, destination_ip, attack_type, confidence, dynamic_reason, dynamic_top_reason, shap_vals)
            st.success(f"Analysis Complete! Confidence: {confidence}%. Go to 'Explain Alert' to view SHAP.")

elif page == "Explain Alert":
    st.subheader("Explain Selected Alert")
    
    alert_options = {f"#{a['id']} - {a['title']} ({a['risk']})": a["id"] for a in st.session_state.alerts}
    selected_label = st.selectbox("Select alert", list(alert_options.keys()))
    selected_id = alert_options[selected_label]
    selected_alert = next(a for a in st.session_state.alerts if a["id"] == selected_id)

    risk = selected_alert["risk"]
    colour = RISK_COLOURS.get(risk, "#6b7280")

    col1, col2, col3 = st.columns(3)
    col1.metric("Threat confidence", f"{selected_alert['confidence']}%")
    col2.metric("Risk level", risk)
    col3.metric("Status", selected_alert["status"])

    st.markdown(f"<span class='risk-pill' style='background:{colour}'>{risk} risk</span>", unsafe_allow_html=True)
    st.markdown("### Plain-English explanation")
    st.write(selected_alert["reason"])
    st.markdown("### Main reason (Highest SHAP driver)")
    st.info(selected_alert["top_reason"])

    st.markdown("### Real-Time SHAP Feature Attribution")
    if selected_alert.get("shap_values") is not None:
        fig, ax = plt.subplots(figsize=(8, 4))
        # Render the exact mathematical marginal contribution
        shap.plots.waterfall(selected_alert["shap_values"][0], show=False)
        st.pyplot(fig)
    else:
        st.warning("This is a legacy demo alert. Generate a new alert in 'Live Threat Analysis' to see the real SHAP waterfall chart.")

elif page == "Trust & Review":
    st.subheader("Trust & Analyst Review")
    
    alert_options = {f"#{a['id']} - {a['title']} ({a['risk']})": a["id"] for a in st.session_state.alerts}
    selected_label = st.selectbox("Select alert to review", list(alert_options.keys()))
    selected_id = alert_options[selected_label]
    selected_alert = next(a for a in st.session_state.alerts if a["id"] == selected_id)

    confidence = selected_alert["confidence"]
    uncertainty = max(0, 100 - abs(confidence - 50) * 2)
    trust_score = int((confidence * 0.65) + ((100 - uncertainty) * 0.35))

    col1, col2, col3 = st.columns(3)
    col1.metric("Model confidence", f"{confidence}%")
    col2.metric("Uncertainty", f"{int(uncertainty)}%")
    col3.metric("Simple trust score", f"{trust_score}/100")

    decision = st.radio("Analyst decision", ["Escalate", "Monitor", "Dismiss", "Need more evidence"], horizontal=True)

    if st.button("Save analyst decision"):
        update_decision(selected_id, decision)
        st.success("Decision saved for this session.")

    st.divider()
    st.markdown("### Current review log")
    review_df = make_alert_dataframe()[["id", "title", "risk", "confidence", "status", "analyst_decision"]]
    st.dataframe(review_df, use_container_width=True, hide_index=True)
