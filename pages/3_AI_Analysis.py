import pandas as pd
import streamlit as st
from ui.components import page_setup, decision_badge, level_badge
from ui.data import ensure_database, get_applicant_list, get_record

page_setup("AI Analysis", "Why the system decided, how confident it is, and what is missing")
ensure_database()

ids = get_applicant_list()["applicant_id"].tolist()
default = st.session_state.get("selected_applicant")
idx = ids.index(default) if default in ids else 0
aid = st.selectbox("Applicant ID", ids, index=idx)
st.session_state["selected_applicant"] = int(aid)

rec = get_record(aid)
conf = rec["confidence"]

a, b, c = st.columns(3)
a.metric("Decision", decision_badge(rec["final_decision"]))
b.metric("Final confidence", f"{conf['final_confidence']:.2f}")
c.metric("Confidence level", level_badge(conf["level"]))

st.divider()
st.subheader("1. Why this decision")
st.write(rec["reasoning"])

factors = pd.DataFrame(rec["top_factors"])
if not factors.empty:
    factors["value"] = factors["value"].astype(str)
    factors["label"] = factors["field"] + " = " + factors["value"]
    st.caption("Model factors: positive values push towards default (reject), "
               "negative values push towards repayment (approve).")
    st.bar_chart(factors.set_index("label")["shap"])
    show = factors[["field", "value", "direction", "shap"]].rename(columns={
        "field": "Field", "value": "Applicant's value",
        "direction": "Effect", "shap": "SHAP value"})
    st.dataframe(show, hide_index=True, width="stretch")

st.divider()
st.subheader("2. How confident is the system")
st.write("Final confidence = model certainty x evidence score.")
parts = pd.DataFrame({
    "Component": ["Model certainty", "Reliability", "Consistency", "Completeness", "Evidence score"],
    "Value": [conf["model_certainty"], conf["reliability"], conf["consistency"],
              conf["completeness"], conf["evidence_score"]],
    "Meaning": [
        "How far the default probability is from the 50% boundary",
        "Average credibility of the sources that responded",
        "Share of credibility not tied to contradicted fields",
        "Share of the 4 checked fields that returned a result",
        "0.2 x reliability + 0.5 x consistency + 0.3 x completeness",
    ],
})
st.dataframe(parts, hide_index=True, width="stretch")
st.bar_chart(parts.set_index("Component")["Value"])
st.caption("Weights and level cut-offs (HIGH at 0.35 or more, MEDIUM at 0.15 or more) "
           "are our own assumptions.")

st.divider()
st.subheader("3. Missing or contradicted information")
if rec["missing_info"]:
    items = pd.DataFrame(rec["missing_info"])[["field", "issue", "detail", "action"]]
    items.columns = ["Field", "Issue", "Detail", "What would resolve it"]
    st.dataframe(items, hide_index=True, width="stretch")
    st.caption("Suggested actions only. The demo does not send any request.")
else:
    st.success("Nothing missing or contradicted. Every checked field was verified.")

st.caption(f"Audit ID: {rec['audit_id']} | All evidence simulated")