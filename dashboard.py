"""Simple monitoring dashboard for VoiceGuard AI."""

import streamlit as st

from src.voiceguard.database import AuditDatabase


st.set_page_config(page_title="VoiceGuard AI", page_icon="🛡️", layout="wide")
st.title("🛡️ VoiceGuard AI Monitoring")

summary = AuditDatabase().summary()

col1, col2, col3 = st.columns(3)
col1.metric("Total calls", summary["total_calls"])
col2.metric("Safe calls", summary["safe_calls"])
col3.metric("Violating calls", summary["violating_calls"])

st.subheader("Violations by rule")
st.bar_chart(summary["rules"])

st.subheader("Violations by severity")
st.bar_chart(summary["severities"])
