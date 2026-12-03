"""Scenario tests for the evidence layer (Day 2 + Day 3 missing evidence).
ALL EVIDENCE IS SIMULATED.
"""
import pandas as pd
from src.evidence_generator import generate_evidence
from src.provenance import add_provenance
from src.reliability import add_credibility
from src.conflict_detection import detect_conflicts
from src.decision import decide_all

RAW = pd.read_csv("data/german_credit_raw.csv")


def pipeline(conflict_rate, missing_rate=0.0):
    ev = add_credibility(add_provenance(
        generate_evidence(RAW, conflict_rate=conflict_rate, missing_rate=missing_rate)))
    return ev, detect_conflicts(ev)


def test_no_conflicts():
    _, v = pipeline(0.0)
    assert (v["verdict"] == "VERIFIED").all()


def test_all_conflicts():
    _, v = pipeline(1.0)
    assert (v["verdict"] == "CONFLICTING").all()


def test_default_conflict_rate_is_about_15_percent():
    ev, _ = pipeline(0.15, missing_rate=0.10)
    avail = ev[ev["available"]]
    assert 0.12 <= avail["conflict"].mean() <= 0.18


def test_everything_is_labelled_simulated():
    ev, _ = pipeline(0.15, missing_rate=0.10)
    assert ev["simulated"].all()
    assert ev["origin"].str.startswith("simulated://").all()


def test_same_seed_gives_same_result():
    a = generate_evidence(RAW)
    b = generate_evidence(RAW)
    assert a.equals(b)


def test_conflicts_are_traceable_to_evidence_ids():
    ev, v = pipeline(0.15, missing_rate=0.10)
    flagged = v[v["n_conflicts"] > 0]
    for ids in flagged["evidence_ids"]:
        for eid in ids.split(", "):
            assert eid in set(ev["evidence_id"])


def test_manual_review_only_for_conflicting_or_insufficient():
    res = decide_all()
    needs_human = ["CONFLICTING", "INSUFFICIENT"]
    review = res[res["final_decision"] == "MANUAL REVIEW"]
    assert review["verdict"].isin(needs_human).all()
    others = res[res["final_decision"] != "MANUAL REVIEW"]
    assert (~others["verdict"].isin(needs_human)).all()


# ---- Day 3 additions ----

def test_missing_evidence_is_never_a_conflict():
    ev, _ = pipeline(0.15, missing_rate=0.30)
    assert not ev[~ev["available"]]["conflict"].any()


def test_all_missing_is_insufficient():
    _, v = pipeline(0.15, missing_rate=1.0)
    assert (v["verdict"] == "INSUFFICIENT").all()


def test_zero_missing_reproduces_day2_numbers():
    ev, v = pipeline(0.15, missing_rate=0.0)
    assert int(ev["conflict"].sum()) == 593
    counts = v["verdict"].value_counts()
    assert (counts["VERIFIED"], counts["PARTIAL"], counts["CONFLICTING"]) == (524, 369, 107)




if __name__ == "__main__":
    tests = [t for name, t in list(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"\n{len(tests)} of {len(tests)} tests passed")