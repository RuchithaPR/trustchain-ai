"""Performance evaluation for TrustChain AI.
Computed only from stored decisions and collected outcome feedback.
Outcomes are replayed German Credit labels (simulated feedback).
"""
import pandas as pd
from src.history import connect, DB_PATH
from src.feedback import connect_fb


def load_feedback(db_path=DB_PATH):
    conn = connect_fb(db_path)
    df = pd.read_sql_query(
        "SELECT d.audit_id, d.applicant_id, d.final_decision, d.model_says, d.p_bad, "
        "d.confidence_level, d.verdict, o.actual_bad, o.result, o.model_correct "
        "FROM decisions d JOIN outcomes o ON o.audit_id = d.audit_id", conn)
    conn.close()
    return df


def evaluate(df=None, db_path=DB_PATH):
    df = load_feedback(db_path) if df is None else df
    auto = df[df["result"] != "NOT_AUTOMATED"]
    review = df[df["result"] == "NOT_AUTOMATED"]
    correct = int((auto["result"] == "CORRECT").sum())
    incorrect = int((auto["result"] == "INCORRECT").sum())

    bad_approved = int(((auto["final_decision"] == "APPROVE") & (auto["actual_bad"] == 1)).sum())
    good_rejected = int(((auto["final_decision"] == "REJECT") & (auto["actual_bad"] == 0)).sum())
    n_bad = int((auto["actual_bad"] == 1).sum())

    by_level = (auto.groupby("confidence_level")
                .agg(n=("result", "size"), accuracy=("model_correct", "mean"))
                .round(3).reindex(["HIGH", "MEDIUM", "LOW"]))

    return {
        "total_decisions": len(df),
        "automated": len(auto),
        "manual_review": len(review),
        "correct": correct,
        "incorrect": incorrect,
        "accuracy": round(correct / len(auto), 3) if len(auto) else None,
        "bad_loans_approved": bad_approved,
        "good_applicants_rejected": good_rejected,
        "bad_applicants_caught_rate": round(1 - bad_approved / n_bad, 3) if n_bad else None,
        "review_model_would_be_wrong": int((review["model_correct"] == 0).sum()),
        "review_model_would_be_right": int((review["model_correct"] == 1).sum()),
        "by_confidence_level": by_level,
    }


if __name__ == "__main__":
    m = evaluate()
    by_level = m.pop("by_confidence_level")
    for k, v in m.items():
        print(f"{k:30s} {v}")
    print()
    print("Accuracy by confidence level (automated decisions):")
    print(by_level.to_string())