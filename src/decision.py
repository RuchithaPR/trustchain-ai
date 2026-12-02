"""Integration: Day 1 model + Day 2 evidence layer (design B).
The model predicts from stated data; simulated evidence verifies it.
ALL EVIDENCE IS SIMULATED.
"""
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from src.evidence_generator import generate_evidence
from src.provenance import add_provenance
from src.reliability import add_credibility
from src.conflict_detection import detect_conflicts


def decide_all():
    raw = pd.read_csv("data/german_credit_raw.csv")
    y = (raw["class"] == "bad").astype(int)

    # Recreate the Day 1 split to recover original applicant ids of the test set
    _, test_idx = train_test_split(
        raw.index, test_size=0.2, random_state=42, stratify=y
    )
    y_test = pd.read_csv("data/y_test.csv").squeeze()
    assert (y.loc[test_idx].values == y_test.values).all(), "Split mismatch!"

    # Day 1: model prediction
    forest = joblib.load("models/forest.joblib")
    X_test = pd.read_csv("data/X_test.csv")
    p_bad = forest.predict_proba(X_test)[:, 1]

    # Day 2: simulated evidence verdicts
    ev = add_credibility(add_provenance(generate_evidence(raw)))
    verdicts = detect_conflicts(ev)

    out = pd.DataFrame({
        "applicant_id": list(test_idx),
        "p_bad": p_bad.round(3),
        "model_says": ["REJECT" if p >= 0.5 else "APPROVE" for p in p_bad],
        "confidence": (abs(p_bad - 0.5) * 2).round(3),
        "actual": y_test.values,
    }).merge(verdicts, on="applicant_id")

    out["adjusted_confidence"] = (out["confidence"] * (1 - out["severity"])).round(3)
    out["final_decision"] = out.apply(
        lambda r: "MANUAL REVIEW" if r["verdict"] == "CONFLICTING" else r["model_says"],
        axis=1,
    )
    return out


if __name__ == "__main__":
    res = decide_all()
    print("Split alignment check: OK")
    print(res["final_decision"].value_counts().to_string())
    print()
    cols = ["applicant_id", "p_bad", "model_says", "verdict", "adjusted_confidence", "final_decision"]
    print(res[cols].head(6).to_string(index=False))