"""Day 3 scenario tests: confidence, missing info, explanations, integration.
ALL EVIDENCE IS SIMULATED.
"""
import pandas as pd
from src.evidence_generator import generate_evidence
from src.provenance import add_provenance
from src.reliability import add_credibility
from src.conflict_detection import detect_conflicts
from src.confidence import confidence_components, final_confidence, confidence_level
from src.missing_info import missing_info, is_sufficient
from src.decision import decide_all

RAW = pd.read_csv("data/german_credit_raw.csv")


def build(conflict_rate=0.15, missing_rate=0.10):
    ev = add_credibility(add_provenance(
        generate_evidence(RAW, conflict_rate=conflict_rate, missing_rate=missing_rate)))
    v = detect_conflicts(ev)
    return ev, v, confidence_components(ev, v)


def test_clean_evidence_gives_full_scores():
    _, _, c = build(0.0, 0.0)
    assert (c["consistency"] == 1.0).all()
    assert (c["completeness"] == 1.0).all()


def test_more_conflicts_lower_evidence_score():
    _, _, clean = build(0.0, 0.0)
    _, _, messy = build(0.5, 0.0)
    assert messy["evidence_score"].mean() < clean["evidence_score"].mean()


def test_missing_evidence_lowers_completeness():
    _, _, c = build(0.0, 0.3)
    assert c["completeness"].mean() < 1.0


def test_no_evidence_gives_zero_consistency():
    _, _, c = build(0.0, 1.0)
    assert (c["consistency"] == 0.0).all()


def test_scores_stay_between_0_and_1():
    _, _, c = build()
    for col in ["reliability", "consistency", "completeness", "evidence_score"]:
        assert c[col].between(0, 1).all()


def test_confidence_level_cutoffs():
    assert confidence_level(0.9) == "HIGH"
    assert confidence_level(0.2) == "MEDIUM"
    assert confidence_level(0.05) == "LOW"


def test_final_confidence_never_exceeds_model_certainty():
    res = decide_all()
    assert (res["final_confidence"] <= res["confidence"] + 1e-9).all()


def test_missing_info_flags_every_conflict_and_gap():
    ev, v, _ = build()
    for aid in range(50):
        g = ev[ev["applicant_id"] == aid]
        expected = int((~g["available"]).sum() + g["conflict"].sum())
        assert len(missing_info(ev, aid)) == expected


def test_fully_verified_applicant_has_nothing_missing():
    ev, _, _ = build(0.0, 0.0)
    assert missing_info(ev, 0) == []
    assert is_sufficient(ev, 0)


def test_every_decision_has_a_known_outcome():
    res = decide_all()
    assert res["final_decision"].isin(["APPROVE", "REJECT", "MANUAL REVIEW"]).all()
    assert res["confidence_level"].isin(["HIGH", "MEDIUM", "LOW"]).all()


def test_explanations_exist_for_every_applicant():
    res = decide_all(with_explanations=True)
    assert res["explanation"].str.startswith("Decision:").all()
    assert res["missing_info"].notna().all()


if __name__ == "__main__":
    tests = [t for name, t in list(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"\n{len(tests)} of {len(tests)} tests passed")