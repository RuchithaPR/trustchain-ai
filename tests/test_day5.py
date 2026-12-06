"""Day 5 UI smoke tests: every page must load without an exception.
Uses the real trustchain.db (run src.pipeline once first). ALL EVIDENCE IS SIMULATED.
"""
import os
import sys
from streamlit.testing.v1 import AppTest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)  # pages read data/ and trustchain.db with relative paths

HOME = "Dashboard.py"
PAGES = [
    HOME,
    "pages/1_Decision.py",
    "pages/2_Evidence.py",
    "pages/3_AI_Analysis.py",
    "pages/4_Audit_Trail.py",
]


def path(p):
    return os.path.join(ROOT, p)


def run(p):
    at = AppTest.from_file(path(p), default_timeout=120)
    at.run()
    return at


def test_every_page_loads_without_errors():
    for p in PAGES:
        at = run(p)
        assert not at.exception, f"{p} raised: {[e.value for e in at.exception]}"


def test_dashboard_numbers_match_day4():
    at = run(HOME)
    values = {m.label: m.value for m in at.metric}
    assert values["Decisions made"] == "200"
    assert values["Automated"] == "180"
    assert values["Sent to manual review"] == "20"
    assert values["Bad loans approved"] == "27"


def test_simulated_banner_on_every_page():
    for p in PAGES:
        at = run(p)
        assert any("SIMULATED" in i.value for i in at.info), f"{p} has no banner"


def test_analysis_pages_show_a_chosen_applicant():
    for p in ["pages/2_Evidence.py", "pages/3_AI_Analysis.py"]:
        at = AppTest.from_file(path(p), default_timeout=120)
        at.session_state["selected_applicant"] = 30
        at.run()
        assert not at.exception
        assert at.selectbox[0].value == 30


if __name__ == "__main__":
    tests = [t for name, t in list(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"\n{len(tests)} of {len(tests)} tests passed")