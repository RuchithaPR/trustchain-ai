"""Learning from outcomes: error attribution and confidence calibration.
Computed from stored decisions and outcome feedback.
ALL EVIDENCE IS SIMULATED; outcomes are replayed German Credit labels.
"""
from datetime import datetime, timezone
import pandas as pd
from src.history import DB_PATH, get_decision
from src.feedback import connect_fb
from src.performance import load_feedback

CAL_SCHEMA = """
CREATE TABLE IF NOT EXISTS calibration (
    level             TEXT PRIMARY KEY,
    n                 INTEGER NOT NULL,
    correct           INTEGER NOT NULL,
    expected_accuracy REAL NOT NULL,
    updated_at        TEXT NOT NULL
);
"""
LEVELS = ["HIGH", "MEDIUM", "LOW"]
LOW_CERTAINTY = 0.2  # our assumption: model certainty below this = near the decision boundary


def connect_cal(db_path=DB_PATH):
    conn = connect_fb(db_path)
    conn.executescript(CAL_SCHEMA)
    return conn


def update_calibration(db_path=DB_PATH):
    """Learn from outcomes: store how accurate each confidence level really was.
    expected_accuracy = (correct + 1) / (n + 2), a smoothed estimate."""
    df = load_feedback(db_path)
    auto = df[df["result"] != "NOT_AUTOMATED"]
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn = connect_cal(db_path)
    with conn:
        for lvl in LEVELS:
            g = auto[auto["confidence_level"] == lvl]
            n = len(g)
            c = int((g["result"] == "CORRECT").sum())
            conn.execute("INSERT OR REPLACE INTO calibration VALUES (?,?,?,?,?)",
                         (lvl, n, c, round((c + 1) / (n + 2), 3), now))
    conn.close()
    return get_calibration(db_path)


def get_calibration(db_path=DB_PATH):
    conn = connect_cal(db_path)
    rows = conn.execute(
        "SELECT level, n, correct, expected_accuracy, updated_at FROM calibration").fetchall()
    conn.close()
    out = pd.DataFrame([dict(r) for r in rows])
    if out.empty:
        return out
    return out.set_index("level").reindex(LEVELS).reset_index()


def expected_accuracy(level, db_path=DB_PATH):
    """Feedback-learned accuracy for a confidence level, used for future decisions."""
    cal = get_calibration(db_path)
    if cal.empty:
        return None
    row = cal[cal["level"] == level]
    return float(row["expected_accuracy"].iloc[0]) if len(row) else None


def attribute_error(rec):
    """Rule-based likely cause for one wrong decision, from its audit record."""
    top = [f["field"] for f in rec["top_factors"]]
    contradicted = [e["field"] for e in rec["evidence"] if e["status"] == "CONTRADICTED"]
    missing = [e["field"] for e in rec["evidence"] if e["status"] == "NO RESULT"]
    hit = [f for f in top if f in contradicted]
    if hit:
        return ("RELIED_ON_CONTRADICTED_EVIDENCE",
                f"A main model factor was contradicted by its source: {', '.join(hit)}")
    gap = [f for f in top if f in missing]
    if gap:
        return ("EVIDENCE_GAP", f"A main model factor had no source result: {', '.join(gap)}")
    if rec["confidence"]["model_certainty"] < LOW_CERTAINTY:
        return ("NEAR_DECISION_BOUNDARY",
                "Model certainty was low; the probability was close to the 50% threshold")
    return ("CONFIDENT_MODEL_ERROR",
            "Evidence did not flag the problem; the model was wrong with consistent evidence")


def error_report(db_path=DB_PATH):
    """One row per wrong automated decision, with its likely cause."""
    df = load_feedback(db_path)
    wrong = df[df["result"] == "INCORRECT"]
    rows = []
    for r in wrong.itertuples():
        cause, detail = attribute_error(get_decision(r.audit_id, db_path))
        rows.append({
            "applicant_id": r.applicant_id,
            "error": "Bad loan approved" if r.final_decision == "APPROVE" else "Good applicant rejected",
            "confidence_level": r.confidence_level,
            "cause": cause, "detail": detail, "audit_id": r.audit_id,
        })
    cols = ["applicant_id", "error", "confidence_level", "cause", "detail", "audit_id"]
    return pd.DataFrame(rows, columns=cols)


if __name__ == "__main__":
    print(update_calibration().to_string(index=False))
    print()
    rep = error_report()
    print(len(rep), "wrong decisions attributed")
    print(rep["cause"].value_counts().to_string())
    print()
    print(rep.head(3)[["applicant_id", "error", "cause"]].to_string(index=False))