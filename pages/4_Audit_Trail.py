import json
import streamlit as st
from ui.components import page_setup, decision_badge
from ui.data import ensure_database, get_history, get_outcome_rows, get_record, get_metrics

page_setup("Audit Trail", "Decision history, full audit records and outcome feedback")
ensure_database()

tab1, tab2, tab3 = st.tabs(["Decision history", "Audit record", "Outcome feedback"])

with tab1:
    c1, c2 = st.columns(2)
    dec = c1.selectbox("Decision", ["All", "APPROVE", "REJECT", "MANUAL REVIEW"])
    lvl = c2.selectbox("Confidence level", ["All", "HIGH", "MEDIUM", "LOW"])
    hist = get_history(None if dec == "All" else dec, None if lvl == "All" else lvl)
    st.write(f"{len(hist)} decisions")
    show = hist.copy()
    show["final_decision"] = show["final_decision"].apply(decision_badge)
    st.dataframe(
        show[["applicant_id", "saved_at", "final_decision", "p_bad",
              "confidence", "confidence_level", "verdict", "audit_id"]],
        hide_index=True, width="stretch")

with tab2:
    ids = sorted(get_history(limit=1000)["applicant_id"].unique().tolist())
    default = st.session_state.get("selected_applicant")
    idx = ids.index(default) if default in ids else 0
    aid = st.selectbox("Applicant ID", ids, index=idx, key="audit_applicant")
    st.session_state["selected_applicant"] = int(aid)
    rec = get_record(aid)
    st.write(f"**Audit ID:** {rec['audit_id']}")
    st.write(f"**Created:** {rec['created_at']} | **Model:** {rec['model_version']} "
             f"| **Threshold:** {rec['threshold']}")
    st.write(f"**Final decision:** {decision_badge(rec['final_decision'])}")
    st.write(f"**Reasoning:** {rec['reasoning']}")
    with st.expander("Input data"):
        st.json(rec["input"])
    with st.expander("Evidence and sources (simulated)"):
        st.json(rec["evidence"])
    with st.expander("Confidence breakdown"):
        st.json(rec["confidence"])
    with st.expander("Top model factors"):
        st.json(rec["top_factors"])
    with st.expander("Missing information"):
        st.json(rec["missing_info"])
    st.download_button("Download this audit record (JSON)",
                       json.dumps(rec, indent=2),
                       file_name=f"audit_applicant_{aid}.json", mime="application/json")

with tab3:
    st.caption("Outcomes are German Credit labels replayed as feedback "
               "(simulated), not real repayment data.")
    m = get_metrics()
    a, b, c, d = st.columns(4)
    a.metric("Correct", m["correct"])
    b.metric("Incorrect", m["incorrect"])
    c.metric("Accuracy (automated)", f"{m['accuracy']:.0%}")
    d.metric("Not automated (manual review)", m["manual_review"])

    out = get_outcome_rows()
    res = st.selectbox("Show results", ["All", "CORRECT", "INCORRECT", "NOT_AUTOMATED"])
    if res != "All":
        out = out[out["result"] == res]
    out = out.copy()
    out["actual"] = out["actual_bad"].map({1: "Defaulted (bad)", 0: "Repaid (good)"})
    out["final_decision"] = out["final_decision"].apply(decision_badge)
    st.write(f"{len(out)} decisions")
    st.dataframe(
        out[["applicant_id", "final_decision", "p_bad", "confidence_level", "actual", "result"]],
        hide_index=True, width="stretch")