"""End-to-end TrustChain pipeline: decide -> audit -> history -> feedback -> learning -> performance.
ALL EVIDENCE IS SIMULATED; outcomes are replayed German Credit labels.
"""
from src.audit import build_audit_records
from src.history import save_decisions
from src.feedback import load_outcomes_from_dataset
from src.learning import update_calibration
from src.performance import evaluate


def run_pipeline(db_path="trustchain.db"):
    records = build_audit_records()
    save_decisions(records, db_path)
    load_outcomes_from_dataset(db_path)
    update_calibration(db_path)
    return records, evaluate(db_path=db_path)


if __name__ == "__main__":
    records, m = run_pipeline()
    by_level = m.pop("by_confidence_level")
    print(len(records), "decisions audited, saved and scored")
    print("accuracy:", m["accuracy"], "| bad approved:", m["bad_loans_approved"])
    print(by_level.to_string())