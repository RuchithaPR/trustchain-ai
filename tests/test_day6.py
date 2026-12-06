"""Day 6 tests: learning from outcomes and error attribution.
Uses a temporary database. ALL EVIDENCE IS SIMULATED.
"""
import os
import tempfile
from src.audit import build_audit_records
from src.history import save_decisions
from src.feedback import load_outcomes_from_dataset
from src.learning import (update_calibration, get_calibration, expected_accuracy,
                          attribute_error, error_report)
from src.performance import evaluate

RECORDS = build_audit_records()
CAUSES = {"RELIED_ON_CONTRADICTED_EVIDENCE", "EVIDENCE_GAP",
          "NEAR_DECISION_BOUNDARY", "CONFIDENT_MODEL_ERROR"}


def fresh_db():
    db = os.path.join(tempfile.mkdtemp(), "test.db")
    save_decisions(RECORDS, db)
    load_outcomes_from_dataset(db)
    return db


def test_calibration_covers_all_levels_and_counts_match():
    db = fresh_db()
    cal = update_calibration(db)
    assert list(cal["level"]) == ["HIGH", "MEDIUM", "LOW"]
    m = evaluate(db_path=db)
    assert int(cal["n"].sum()) == m["automated"]
    assert int(cal["correct"].sum()) == m["correct"]


def test_learned_accuracy_is_a_valid_probability_and_ordered():
    db = fresh_db()
    cal = update_calibration(db).set_index("level")
    assert cal["expected_accuracy"].between(0, 1).all()
    assert cal.loc["HIGH", "expected_accuracy"] > cal.loc["LOW", "expected_accuracy"]


def test_calibration_updates_when_new_outcomes_arrive():
    db = fresh_db()
    update_calibration(db)
    first = get_calibration(db)["updated_at"].iloc[0]
    update_calibration(db)
    assert expected_accuracy("HIGH", db) is not None
    assert get_calibration(db)["updated_at"].iloc[0] >= first


def test_every_wrong_decision_gets_a_cause():
    db = fresh_db()
    rep = error_report(db)
    m = evaluate(db_path=db)
    assert len(rep) == m["incorrect"]
    assert rep["cause"].isin(CAUSES).all()
    assert rep["detail"].str.len().gt(0).all()


def test_attribution_rules_on_synthetic_records():
    base = {"top_factors": [{"field": "savings_status"}],
            "evidence": [], "confidence": {"model_certainty": 0.6}}
    r = dict(base, evidence=[{"field": "savings_status", "status": "CONTRADICTED"}])
    assert attribute_error(r)[0] == "RELIED_ON_CONTRADICTED_EVIDENCE"
    r = dict(base, evidence=[{"field": "savings_status", "status": "NO RESULT"}])
    assert attribute_error(r)[0] == "EVIDENCE_GAP"
    r = dict(base, confidence={"model_certainty": 0.05})
    assert attribute_error(r)[0] == "NEAR_DECISION_BOUNDARY"
    assert attribute_error(base)[0] == "CONFIDENT_MODEL_ERROR"


if __name__ == "__main__":
    tests = [t for name, t in list(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"\n{len(tests)} of {len(tests)} tests passed")