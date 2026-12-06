import streamlit as st

DECISION_ICON = {"APPROVE": "🟢", "REJECT": "🔴", "MANUAL REVIEW": "🟡"}
LEVEL_ICON = {"HIGH": "🟢", "MEDIUM": "🟡", "LOW": "🔴"}


def page_setup(title, subtitle=""):
    st.set_page_config(page_title=f"TrustChain AI | {title}", page_icon="🔗", layout="wide")
    with st.sidebar:
        st.markdown("### 🔗 TrustChain AI")
        st.caption("Evidence-aware loan decisions")
        st.divider()
        if st.button("Reset demo database"):
            from ui.data import reset_database
            with st.spinner("Rebuilding 200 decisions..."):
                reset_database()
            st.rerun()
        st.caption("Rebuilds one clean batch of decisions and outcomes.")
    st.title(title)
    if subtitle:
        st.caption(subtitle)
    simulated_banner()


def simulated_banner():
    st.info("All evidence sources (bank statement, employer record, credit bureau) "
            "are SIMULATED. Outcomes are replayed German Credit labels.", icon="ℹ️")


def decision_badge(decision):
    return f"{DECISION_ICON.get(decision, '')} {decision}"


def level_badge(level):
    return f"{LEVEL_ICON.get(level, '')} {level}"