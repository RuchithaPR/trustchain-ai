"""Integration: Day 1 model + evidence layer + Day 3 modules.
One call returns: decision, confidence, missing information and explanation.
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
from src.confidence import confidence_components, final_confidence, confidence_level
from src.missing_info import missing_info, missing_summary
from src.explain import shap_by_field, build_explanation

THRESHOLD = 0.5  # single place to change the decision threshold


def decide_all(with_explanations=False):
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

    # Day 3: confidence components
    comp = confidence_components(ev, verdicts)

    out = pd.DataFrame({
        "applicant_id": list(test_idx),
        "p_bad": p_bad.round(3),
        "model_says": ["REJECT" if p >= THRESHOLD else "APPROVE" for p in p_bad],
        "confidence": (abs(p_bad - THRESHOLD) * 2).round(3),
        "actual": y_test.values,
    }).merge(verdicts, on="applicant_id").merge(
        comp[["applicant_id", "reliability", "consistency", "completeness", "evidence_score"]],
        on="applicant_id",
    )

    out["adjusted_confidence"] = (out["confidence"] * (1 - out["severity"])).round(3)
    out["final_confidence"] = final_confidence(out["confidence"], out["evidence_score"])
    out["confidence_level"] = out["final_confidence"].apply(confidence_level)
    out["final_decision"] = out.apply(
        lambda r: "MANUAL REVIEW" if r["verdict"] in ("CONFLICTING", "INSUFFICIENT") else r["model_says"],
        axis=1,
    )
    out["missing_info"] = out["applicant_id"].apply(lambda a: missing_summary(missing_info(ev, a)))

    if with_explanations:
        contrib = shap_by_field(forest, X_test)
        out["explanation"] = [
            build_explanation(X_test, contrib, ev, i, r.applicant_id,
                              r.final_decision, r.verdict)["summary"]
            for i, r in enumerate(out.itertuples())
        ]
    return out


if __name__ == "__main__":
    res = decide_all(with_explanations=True)
    print("Split alignment check: OK")
    print(res["final_decision"].value_counts().to_string())
    print()
    print(res["confidence_level"].value_counts().to_string())
    print()
    cols = ["applicant_id", "p_bad", "verdict", "final_confidence", "confidence_level", "final_decision"]
    print(res[cols].head(6).to_string(index=False))
    print()
    for i in range(2):
        print(f"Applicant {res.loc[i, 'applicant_id']}:")
        print(" ", res.loc[i, "explanation"])
        print("  Missing:", res.loc[i, "missing_info"])
        print()