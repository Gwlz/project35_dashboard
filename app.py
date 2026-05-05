import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Project 35 XAI Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# -----------------------------
# Simple prototype dashboard
# No ML backend is connected yet.
# Later, the XGBoost/scaler/SHAP backend can be connected in the analyse_alert() function.
# -----------------------------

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
    },
    {
        "id": 2,
        "time": "09:25",
        "title": "Repeated failed login attempts",
        "source_ip": "172.16.8.20",
        "destination_ip": "10.0.0.5",
        "attack_type": "Possible Brute Force",
        "risk": "Medium",
        "confidence": 67,
        "status": "Open",
        "reason": "Several failed authentication attempts were detected within a short time window.",
        "top_reason": "Failed login count",
        "analyst_decision": "Not reviewed",
    },
    {
        "id": 3,
        "time": "09:41",
        "title": "Normal web browsing pattern",
        "source_ip": "10.0.2.42",
        "destination_ip": "151.101.1.69",
        "attack_type": "Normal / Benign",
        "risk": "Low",
        "confidence": 22,
        "status": "Closed",
        "reason": "Traffic pattern looks consistent with normal web browsing behaviour.",
        "top_reason": "Normal HTTP service pattern",
        "analyst_decision": "Dismiss",
    },
]

if "alerts" not in st.session_state:
    st.session_state.alerts = DEFAULT_ALERTS.copy()

if "next_id" not in st.session_state:
    st.session_state.next_id = 4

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


def add_alert(title, source_ip, destination_ip, attack_type, confidence, reason, top_reason):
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
    .main-title {
        font-size: 34px;
        font-weight: 800;
        margin-bottom: 0px;
    }
    .sub-title {
        color: #6b7280;
        font-size: 16px;
        margin-top: 0px;
    }
    .small-note {
        color: #6b7280;
        font-size: 14px;
    }
    .risk-pill {
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 700;
        color: white;
    }
    .simple-card {
        padding: 18px;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        background: white;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<p class="main-title">Project 35 - XAI </p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-title">Early interactive prototype for explainable and trust-aware cybersecurity decision support.</p>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Project Details")
    st.write("Explainable AI & Trust-Aware Visualization System")
    st.divider()
    st.caption("Prototype status")
    st.success("Frontend demo only")
    st.caption("Backend model")
    st.warning("Not connected yet")
    st.divider()
    if st.button("Reset demo alerts"):
        st.session_state.alerts = DEFAULT_ALERTS.copy()
        st.session_state.next_id = 4
        st.session_state.selected_alert_id = 1
        st.rerun()

page = st.radio(
    "Choose page",
    ["Dashboard", "Add Alert", "Explain Alert", "Trust & Review", "About Prototype"],
    horizontal=True,
)

alerts_df = make_alert_dataframe()

if page == "Dashboard":
    st.subheader("SOC Overview")
    st.write("This page gives a simple overview of the current alerts.")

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

    st.markdown("### Quick interpretation")
    if high_alerts > 0:
        st.info("This is where the the explenation will be added.")
    else:
        st.success("There are no high-risk alerts in the current demo list.")

elif page == "Add Alert":
    st.subheader("Add a New Demo Alert")
    st.write("This page lets the team manually create example alerts. Later, these inputs can be replaced with the real backend model and dataset features.")

    with st.form("add_alert_form"):
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Alert title", value="Suspicious network activity")
            source_ip = st.text_input("Source IP", value="10.0.2.18")
            destination_ip = st.text_input("Destination IP", value="203.0.113.77")
            attack_type = st.selectbox(
                "Possible attack type",
                [
                    "Normal / Benign",
                    "Possible Port Scan",
                    "Possible Brute Force",
                    "Possible Data Exfiltration",
                    "Possible Malware Activity",
                    "Possible DoS / Flooding",
                    "Other Suspicious Activity",
                ],
            )
        with col2:
            confidence = st.slider("Demo threat confidence", 0, 100, 72)
            top_reason = st.selectbox(
                "Main reason shown to analyst",
                [
                    "High connection rate",
                    "High destination bytes",
                    "Failed login count",
                    "Unusual service or port",
                    "Short repeated connections",
                    "Abnormal packet pattern",
                    "Normal HTTP service pattern",
                ],
            )
            reason = st.text_area(
                "Simple explanation",
                value="The traffic pattern is different from normal behaviour and should be reviewed by an analyst.",
                height=110,
            )

        submitted = st.form_submit_button("Add alert to dashboard")
        if submitted:
            add_alert(title, source_ip, destination_ip, attack_type, confidence, reason, top_reason)
            st.success("Alert added. Go to the Dashboard or Explain Alert page to view it.")

    st.divider()
    st.markdown("### How risk is calculated in this simple prototype")
    st.write("For now, risk is only based on the demo confidence slider:")
    st.write("- 0-39% = Low")
    st.write("- 40-69% = Medium")
    st.write("- 70-84% = High")
    st.write("- 85-100% = Critical")
    st.caption("Later, this can be replaced with the real XGBoost model prediction.")

elif page == "Explain Alert":
    st.subheader("Explain Selected Alert")
    st.write("This page explains one alert in a simple way. It is a placeholder for future SHAP explanations.")

    alert_options = {f"#{a['id']} - {a['title']} ({a['risk']})": a["id"] for a in st.session_state.alerts}
    selected_label = st.selectbox("Select alert", list(alert_options.keys()))
    selected_id = alert_options[selected_label]
    st.session_state.selected_alert_id = selected_id
    selected_alert = next(a for a in st.session_state.alerts if a["id"] == selected_id)

    risk = selected_alert["risk"]
    colour = RISK_COLOURS.get(risk, "#6b7280")

    col1, col2, col3 = st.columns(3)
    col1.metric("Threat confidence", f"{selected_alert['confidence']}%")
    col2.metric("Risk level", risk)
    col3.metric("Status", selected_alert["status"])

    st.markdown(
        f"<span class='risk-pill' style='background:{colour}'>{risk} risk</span>",
        unsafe_allow_html=True,
    )

    st.markdown("### Plain-English explanation")
    st.write(selected_alert["reason"])

    st.markdown("### Main reason")
    st.info(selected_alert["top_reason"])

    st.markdown("### Simple feature importance demo")
    st.caption("This is not real SHAP yet. It is only a simple visual placeholder ")

    if selected_alert["attack_type"] == "Normal / Benign":
        importance = pd.DataFrame({
            "Feature": ["Normal service pattern", "Low connection rate", "Expected packet size", "Known destination", "Short duration"],
            "Importance": [70, 55, 45, 35, 25],
        })
    else:
        importance = pd.DataFrame({
            "Feature": [selected_alert["top_reason"], "Connection rate", "Packet count", "Destination bytes", "Service/port behaviour"],
            "Importance": [85, 65, 55, 45, 35],
        })

    st.bar_chart(importance.set_index("Feature"))

    st.markdown("### Analyst note")
    st.text_area("Write a note about this alert", placeholder="Example: Check firewall logs and confirm whether this destination is approved.")

elif page == "Trust & Review":
    st.subheader("Trust & Analyst Review")
    st.write("This page lets an analyst record a simple decision. It helps show how the dashboard supports human decision-making.")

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

    st.caption("The trust score is only a simple demo calculation. Later, it can use real confidence, SHAP consistency, data quality, and analyst feedback.")

    decision = st.radio(
        "Analyst decision",
        ["Escalate", "Monitor", "Dismiss", "Need more evidence"],
        horizontal=True,
    )

    clarity = st.slider("How clear is the explanation?", 1, 5, 3)
    useful = st.slider("How useful is the dashboard for this alert?", 1, 5, 3)

    if st.button("Save analyst decision"):
        update_decision(selected_id, decision)
        st.success("Decision saved for this session.")

    st.divider()
    st.markdown("### Current review log")
    review_df = make_alert_dataframe()[["id", "title", "risk", "confidence", "status", "analyst_decision"]]
    st.dataframe(review_df, use_container_width=True, hide_index=True)

else:
    st.subheader("About This Prototype")

    st.markdown("### What is included now")
    st.write("- A simple SOC overview page")
    st.write("- Manual alert creation")
    st.write("- Demo risk levels and confidence scores")
    st.write("- Simple explanation page")
    st.write("- Placeholder feature importance chart")
    st.write("- Basic trust and analyst review page")

    st.markdown("### What is not included yet")
    st.write("- The real trained XGBoost backend")
    st.write("- Real SHAP values")
    st.write("- Real UNSW-NB15 dataset processing")
    st.write("- Login/accounts")
    st.write("- Database storage")
    st.write("- Live network data")

    st.markdown("### Where the backend can be added later")
    st.code(
        """# Future backend integration idea:
# model = joblib.load('xgboost_quantum_sec.pkl')
# scaler = joblib.load('scaler_quantum_sec.pkl')
# expected_features = joblib.load('features_quantum_sec.pkl')
#
# user_input = build_dataframe_from_dashboard_inputs()
# scaled_input = scaler.transform(user_input)
# threat_score = model.predict_proba(scaled_input)[0][1]
# shap_values = explainer.shap_values(scaled_input)""",
        language="python",
    )

    st.markdown("### Simple project explanation")
    st.info(
        "The dashboard is designed to help a SOC analyst understand AI-generated alerts. "
        "can be connected later once the interface is approved."
    )
