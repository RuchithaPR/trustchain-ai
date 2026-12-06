"""Day 4 tests: audit trail, history, feedback, performance.
Uses a temporary database. ALL EVIDENCE IS SIMULATED.
"""
import os
import tempfile
from src.audit import build_audit_records
from src.history import save_decisions, get_decision, list_decisions, count_decisions, history_for_applicant
from src.feedback import judge, record_outcome, load_outcomes_from_dataset, count_by_result
from src.performance import evaluate

RECORDS = build_audit_records()


def fresh_db():
    d = tempfile.mkdtemp()
    return os.path.join(d, "test.db")


def test_audit_record_has_all_required_parts():
    r = RECORDS[0]
    for key in ["audit_id", "created_at", "input", "evidence", "confidence",
                "reasoning", "final_decision", "top_factors", "missing_info"]:
        assert key in r


def test_audit_record_never_contains_the_outcome():
    for r in RECORDS:
        assert "actual" not in r and "class" not in r["input"]
        assert "personal_status" not in r["input"] and "foreign_worker" not in r["input"]


def test_audit_ids_are_unique():
    ids = [r["audit_id"] for r in RECORDS]
    assert len(set(ids)) == len(ids)


def test_all_evidence_is_labelled_simulated():
    for r in RECORDS:
        assert r["evidence_is_simulated"]
        assert all(e["simulated"] for e in r["evidence"])


def test_save_and_retrieve_full_record():
    db = fresh_db()
    save_decisions(RECORDS, db)
    assert count_decisions(db) == len(RECORDS)
    assert get_decision(RECORDS[5]["audit_id"], db) == RECORDS[5]
    assert get_decision("does-not-exist", db) is None


def test_history_filters():
    db = fresh_db()
    save_decisions(RECORDS, db)
    rows = list_decisions(limit=500, decision="MANUAL REVIEW", db_path=db)
    assert all(r["final_decision"] == "MANUAL REVIEW" for r in rows)
    aid = RECORDS[0]["applicant_id"]
    assert len(history_for_applicant(aid, db)) == 1


def test_judge_rules():
    assert judge("APPROVE", "APPROVE", 0) == ("CORRECT", 1)
    assert judge("APPROVE", "APPROVE", 1) == ("INCORRECT", 0)
    assert judge("REJECT", "REJECT", 1) == ("CORRECT", 1)
    assert judge("REJECT", "REJECT", 0) == ("INCORRECT", 0)
    assert judge("MANUAL REVIEW", "REJECT", 1) == ("NOT_AUTOMATED", 1)


def test_duplicate_and_unknown_outcomes_are_refused():
    db = fresh_db()
    save_decisions(RECORDS, db)
    record_outcome(RECORDS[0]["audit_id"], 0, "test", db)
    for bad_id in [RECORDS[0]["audit_id"], "nope"]:
        try:
            record_outcome(bad_id, 0, "test", db)
            assert False, "should have raised"
        except ValueError:
            pass


def test_replay_is_idempotent_and_complete():
    db = fresh_db()
    save_decisions(RECORDS, db)
    assert load_outcomes_from_dataset(db) == len(RECORDS)
    assert load_outcomes_from_dataset(db) == 0
    assert sum(count_by_result(db).values()) == len(RECORDS)


def test_performance_numbers_are_consistent():
    db = fresh_db()
    save_decisions(RECORDS, db)
    load_outcomes_from_dataset(db)
    m = evaluate(db_path=db)
    assert m["correct"] + m["incorrect"] == m["automated"]
    assert m["automated"] + m["manual_review"] == m["total_decisions"]
    assert m["bad_loans_approved"] + m["good_applicants_rejected"] == m["incorrect"]
    assert m["accuracy"] == round(m["correct"] / m["automated"], 3)


if __name__ == "__main__":
    tests = [t for name, t in list(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"\n{len(tests)} of {len(tests)} tests passed")