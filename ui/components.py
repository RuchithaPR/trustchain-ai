import streamlit as st

DECISION_ICON = {"APPROVE": "🟢", "REJECT": "🔴", "MANUAL REVIEW": "🟡"}
LEVEL_ICON = {"HIGH": "🟢", "MEDIUM": "🟡", "LOW": "🔴"}

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1250px;}

/* Hero header */
.hero {
  background: linear-gradient(120deg, #4f46e5 0%, #7c3aed 45%, #06b6d4 100%);
  border-radius: 20px; padding: 28px 34px; margin-bottom: 18px;
  box-shadow: 0 10px 30px rgba(79, 70, 229, 0.35);
}
.hero h1 {color: white; margin: 0; font-size: 2.3rem; font-weight: 800; letter-spacing: -0.5px;}
.hero p {color: rgba(255,255,255,0.88); margin: 6px 0 0 0; font-size: 1.05rem;}

/* Metric cards */
[data-testid="stMetric"] {
  background: linear-gradient(145deg, #181f33, #121829);
  border: 1px solid rgba(139, 124, 255, 0.28);
  border-radius: 16px; padding: 16px 20px;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
  transition: transform 0.15s ease, border-color 0.15s ease;
}
[data-testid="stMetric"]:hover {transform: translateY(-3px); border-color: #8b7cff;}
[data-testid="stMetricLabel"] {opacity: 0.8;}
[data-testid="stMetricValue"] {font-weight: 700;}

/* Section headings */
h2, h3 {letter-spacing: -0.3px;}
h3 {border-left: 4px solid #8b7cff; padding-left: 10px;}

/* Tables, tabs, expanders, buttons */
[data-testid="stDataFrame"] {border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.08);}
.stTabs [data-baseweb="tab"] {font-weight: 600; padding: 10px 18px;}
.stTabs [aria-selected="true"] {color: #a99bff;}
[data-testid="stExpander"] {border-radius: 14px; border: 1px solid rgba(255,255,255,0.1); background: #121829;}
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
  background: linear-gradient(120deg, #6d5dfc, #8b5cf6); color: white; border: none;
  border-radius: 12px; font-weight: 600; padding: 8px 22px;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {filter: brightness(1.15);}
[data-testid="stForm"] {border-radius: 16px; border: 1px solid rgba(139,124,255,0.3); background: #121829;}
[data-testid="stAlert"] {border-radius: 14px;}

/* Sidebar */
[data-testid="stSidebar"] {background: linear-gradient(180deg, #0f1424, #151b30);}
.brand {font-size: 1.35rem; font-weight: 800; color: #a99bff; margin-bottom: 2px;}
.brand-sub {opacity: 0.7; font-size: 0.85rem;}
hr {opacity: 0.25;}
</style>
"""


def page_setup(title, subtitle=""):
    st.set_page_config(page_title=f"TrustChain AI | {title}", page_icon="🔗", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('<div class="brand">🔗 TrustChain AI</div>'
                    '<div class="brand-sub">Evidence-aware loan decisions</div>',
                    unsafe_allow_html=True)
        st.divider()
        if st.button("Reset demo database"):
            from ui.data import reset_database
            with st.spinner("Rebuilding 200 decisions..."):
                reset_database()
            st.rerun()
        st.caption("Rebuilds one clean batch of decisions and outcomes.")
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(f'<div class="hero"><h1>{title}</h1>{sub}</div>', unsafe_allow_html=True)
    simulated_banner()


def simulated_banner():
    st.info("All evidence sources (bank statement, employer record, credit bureau) "
            "are SIMULATED. Outcomes are replayed German Credit labels.", icon="ℹ️")


def decision_badge(decision):
    return f"{DECISION_ICON.get(decision, '')} {decision}"


def level_badge(level):
    return f"{LEVEL_ICON.get(level, '')} {level}"