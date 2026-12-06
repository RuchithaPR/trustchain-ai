import pandas as pd
import streamlit as st
from ui.components import page_setup, decision_badge, level_badge
from ui.data import ensure_database, get_applicant_list, get_record
from src.learning import expected_accuracy

page_setup("Decision", "Request a decision for an applicant and see the AI analysis")
ensure_database()

applicants = get_applicant_list()

with st.form("decision_request"):
    st.subheader("Decision request")
    filt = st.selectbox("Show applicants whose decision was",
                        ["All", "APPROVE", "REJECT", "MANUAL REVIEW"])
    pool = applicants if filt == "All" else applicants[applicants["final_decision"] == filt]
    applicant_id = st.selectbox("Applicant ID", pool["applicant_id"].tolist())
    submitted = st.form_submit_button("Request decision")

if submitted:
    st.session_state["selected_applicant"] = int(applicant_id)

aid = st.session_state.get("selected_applicant")
if aid is None:
    st.write("Choose an applicant and press **Request decision**.")
    st.stop()

rec = get_record(aid)
conf = rec["confidence"]

st.divider()
st.subheader(f"Applicant {aid}")
a, b, c, d = st.columns(4)
a.metric("Decision", decision_badge(rec["final_decision"]))
b.metric("Probability of default", f"{rec['model']['p_bad']:.0%}")
c.metric("Confidence", f"{conf['final_confidence']:.2f}")
d.metric("Confidence level", level_badge(conf["level"]))

if rec["final_decision"] == "MANUAL REVIEW":
    st.warning(f"Sent to a human reviewer: evidence verdict is {rec['evidence_verdict']}.")
else:
    learned = expected_accuracy(conf["level"])
    if learned is not None:
        st.info(f"Learned from outcomes: past automated decisions at {conf['level']} confidence "
                f"were correct {learned:.0%} of the time (simulated feedback).")

st.subheader("Reasoning")
st.write(rec["reasoning"])

left, right = st.columns(2)
with left:
    st.subheader("Applicant details")
    details = pd.DataFrame(
        [(k, str(v)) for k, v in rec["input"].items()], columns=["Field", "Value"])
    st.dataframe(details, hide_index=True, width="stretch")
with right:
    st.subheader("Missing or contradicted information")
    if rec["missing_info"]:
        for item in rec["missing_info"]:
            st.write(f"**{item['field']}** ({item['issue'].lower()}): {item['detail']}")
            st.caption(f"Would resolve it: {item['action']}")
    else:
        st.success("No missing or contradicted evidence.")

st.caption(f"Audit ID: {rec['audit_id']} | Model: {rec['model_version']} | All evidence simulated")