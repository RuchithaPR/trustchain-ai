import pandas as pd
import streamlit as st
from ui.components import page_setup, decision_badge
from ui.data import ensure_database, get_feedback_df, get_metrics, get_recent

page_setup("TrustChain AI", "Evidence-aware loan decisions with an audit trail")
ensure_database()

df = get_feedback_df()
m = get_metrics()
by_level = m["by_confidence_level"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Decisions made", m["total_decisions"])
c2.metric("Automated", m["automated"])
c3.metric("Sent to manual review", m["manual_review"])
c4.metric("Accuracy (automated)", f"{m['accuracy']:.0%}")

st.write("")
c5, c6, c7, c8 = st.columns(4)
c5.metric("Correct", m["correct"])
c6.metric("Incorrect", m["incorrect"])
c7.metric("Bad loans approved", m["bad_loans_approved"])
c8.metric("Good applicants rejected", m["good_applicants_rejected"])

st.write("")
left, right = st.columns(2)
with left:
    st.subheader("Decision summary")
    counts = df["final_decision"].value_counts()
    chart = pd.DataFrame({"Decision": counts.index, "Applicants": counts.values})
    st.bar_chart(chart, x="Decision", y="Applicants", color="Decision",
                 # alphabetical order: APPROVE, MANUAL REVIEW, REJECT
                 )
with right:
    st.subheader("Accuracy by confidence level")
    st.bar_chart(by_level["accuracy"], color="#8b7cff")
    st.caption("Automated decisions only. " +
               ", ".join(f"{lvl}: {int(r.n)} cases" for lvl, r in by_level.iterrows()))

st.write("")
st.subheader("Recent activity")
recent = get_recent(10)
recent["final_decision"] = recent["final_decision"].apply(decision_badge)
st.dataframe(
    recent[["applicant_id", "saved_at", "final_decision", "confidence_level", "verdict"]],
    width="stretch", hide_index=True,
)

st.write("")
with st.expander("How TrustChain AI works"):
    st.markdown("""
1. **Predict**: a Random Forest estimates each applicant's probability of default from the stated data.
2. **Verify**: simulated sources (bank statement, employer record, credit bureau) check four stated fields.
3. **Score confidence**: model certainty x an evidence score built from reliability, consistency and completeness.
4. **Route**: contradicted or insufficient evidence goes to a human (MANUAL REVIEW); the rest is approved or rejected.
5. **Explain and record**: SHAP factors, evidence and reasoning are saved as an audit record, and outcomes are compared later.

**All evidence is simulated, and outcomes are replayed German Credit labels.**
""")