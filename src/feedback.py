"""Outcome feedback for TrustChain AI.
Stores the actual outcome of each decision and compares it with the AI's
prediction. Outcomes live in their own table; decision records never change.
In this demo, outcomes are German Credit labels replayed as feedback (simulated
arrival, not real loan repayment data).
"""
from datetime import datetime, timezone
import pandas as pd
from src.history import connect, DB_PATH

OUTCOME_SCHEMA = """
CREATE TABLE IF NOT EXISTS outcomes (
    audit_id       TEXT PRIMARY KEY REFERENCES decisions(audit_id),
    recorded_at    TEXT NOT NULL,
    actual_bad     INTEGER NOT NULL CHECK (actual_bad IN (0, 1)),
    outcome_source TEXT NOT NULL,
    result         TEXT NOT NULL,
    model_correct  INTEGER NOT NULL
);
"""
REPLAY_SOURCE = "german_credit_label_replay (simulated feedback)"


def connect_fb(db_path=DB_PATH):
    conn = connect(db_path)
    conn.executescript(OUTCOME_SCHEMA)
    return conn


def judge(final_decision, model_says, actual_bad):
    """Return (result, model_correct) for one decision."""
    model_correct = int((model_says == "REJECT") == bool(actual_bad))
    if final_decision == "MANUAL REVIEW":
        return "NOT_AUTOMATED", model_correct
    return ("CORRECT" if model_correct else "INCORRECT"), model_correct


def record_outcome(audit_id, actual_bad, source, db_path=DB_PATH):
    """Record the actual outcome (1 = defaulted/bad, 0 = repaid/good) for one decision."""
    conn = connect_fb(db_path)
    row = conn.execute(
        "SELECT final_decision, model_says FROM decisions WHERE audit_id=?", (audit_id,)
    ).fetchone()
    if row is None:
        conn.close()
        raise ValueError(f"Unknown audit_id: {audit_id}")
    if conn.execute("SELECT 1 FROM outcomes WHERE audit_id=?", (audit_id,)).fetchone():
        conn.close()
        raise ValueError(f"Outcome already recorded for {audit_id}")
    result, model_correct = judge(row["final_decision"], row["model_says"], int(actual_bad))
    with conn:
        conn.execute(
            "INSERT INTO outcomes VALUES (?,?,?,?,?,?)",
            (audit_id, datetime.now(timezone.utc).isoformat(timespec="seconds"),
             int(actual_bad), source, result, model_correct),
        )
    conn.close()
    return result


def load_outcomes_from_dataset(db_path=DB_PATH):
    """Replay dataset labels as feedback for every decision that has no outcome yet."""
    raw = pd.read_csv("data/german_credit_raw.csv")
    conn = connect_fb(db_path)
    pending = conn.execute(
        "SELECT d.audit_id, d.applicant_id FROM decisions d "
        "LEFT JOIN outcomes o ON o.audit_id = d.audit_id WHERE o.audit_id IS NULL"
    ).fetchall()
    conn.close()
    for p in pending:
        actual_bad = int(raw.loc[p["applicant_id"], "class"] == "bad")
        record_outcome(p["audit_id"], actual_bad, REPLAY_SOURCE, db_path)
    return len(pending)


def list_outcomes(result=None, limit=20, db_path=DB_PATH):
    """Decisions joined with their outcomes, optionally filtered by result."""
    q = ("SELECT d.audit_id, d.applicant_id, d.final_decision, d.p_bad, d.confidence_level, "
         "o.actual_bad, o.result, o.model_correct FROM outcomes o "
         "JOIN decisions d ON d.audit_id = o.audit_id WHERE 1=1")
    args = []
    if result:
        q += " AND o.result=?"
        args.append(result)
    q += " ORDER BY d.applicant_id LIMIT ?"
    args.append(limit)
    conn = connect_fb(db_path)
    rows = conn.execute(q, args).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def count_by_result(db_path=DB_PATH):
    conn = connect_fb(db_path)
    rows = conn.execute("SELECT result, COUNT(*) n FROM outcomes GROUP BY result").fetchall()
    conn.close()
    return {r["result"]: r["n"] for r in rows}


if __name__ == "__main__":
    n = load_outcomes_from_dataset()
    print(f"Recorded {n} outcomes (simulated feedback)")
    print("Results:", count_by_result())
    print()
    print("Sample of INCORRECT decisions:")
    for row in list_outcomes(result="INCORRECT", limit=3):
        print(row)