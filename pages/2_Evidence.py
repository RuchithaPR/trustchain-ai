import pandas as pd
import streamlit as st
from ui.components import page_setup
from ui.data import (ensure_database, get_applicant_list, get_record,
                     get_evidence_df, get_source_scores)

page_setup("Evidence", "Sources, reliability scores and conflicts (all simulated)")
ensure_database()

STATUS_ICON = {"VERIFIED": "🟢 VERIFIED", "CONTRADICTED": "🔴 CONTRADICTED",
               "NO RESULT": "⚪ NO RESULT"}

st.subheader("Evidence sources and reliability")
src = get_source_scores()
table = pd.DataFrame({
    "Source": src["source_name"],
    "Prior trust": src["base_reliability"],
    "Agreement rate": src["agreement_rate"],
    "Credibility": src["credibility"],
    "Records found": src["records"],
})
st.dataframe(table, hide_index=True, width="stretch")
st.caption("Credibility = 0.5 x prior trust + 0.5 x observed agreement. "
           "Prior trust and the 50/50 blend are our own assumptions.")
st.bar_chart(table.set_index("Source")["Credibility"])

st.subheader("Conflicts and gaps by field (all 1000 applicants)")
ev = get_evidence_df()
by_field = ev.groupby("field").agg(
    Checked=("available", "sum"),
    Missing=("available", lambda s: int((~s).sum())),
    Contradicted=("conflict", "sum"),
)
by_field["Contradicted %"] = (by_field["Contradicted"] / by_field["Checked"] * 100).round(1)
st.dataframe(by_field, width="stretch")

st.divider()
st.subheader("Evidence for one applicant")
ids = get_applicant_list()["applicant_id"].tolist()
default = st.session_state.get("selected_applicant")
idx = ids.index(default) if default in ids else 0
aid = st.selectbox("Applicant ID", ids, index=idx)
st.session_state["selected_applicant"] = int(aid)

rec = get_record(aid)
st.write(f"Evidence verdict: **{rec['evidence_verdict']}**")

cred = dict(zip(src["source_name"], src["credibility"]))
rows = pd.DataFrame([{
    "Field": e["field"],
    "Status": STATUS_ICON[e["status"]],
    "Source": e["source"],
    "Source credibility": cred.get(e["source"]),
    "Stated by applicant": str(e["stated"]),
    "Source says": "-" if e["source_value"] is None else str(e["source_value"]),
    "Evidence ID": e["evidence_id"],
} for e in rec["evidence"]])
st.dataframe(rows, hide_index=True, width="stretch")

bad = [e for e in rec["evidence"] if e["status"] == "CONTRADICTED"]
gaps = [e for e in rec["evidence"] if e["status"] == "NO RESULT"]
if bad:
    st.error("Contradicted: " + ", ".join(e["field"] for e in bad))
if gaps:
    st.warning("No result from source: " + ", ".join(e["field"] for e in gaps))
if not bad and not gaps:
    st.success("Every checked field was verified by its source.")