"""Explainable AI for TrustChain AI.
Layer 1: SHAP explains WHY the model leaned towards default or repay.
Layer 2: the evidence layer shows WHICH claims were verified or contradicted.
ALL EVIDENCE IS SIMULATED.
"""
import joblib
import numpy as np
import pandas as pd
import shap

CATEGORICAL = [
    "checking_status", "credit_history", "purpose", "savings_status", "employment",
    "other_parties", "property_magnitude", "other_payment_plans", "housing",
    "job", "own_telephone",
]
CHECKED_FIELDS = ["employment", "savings_status", "checking_status", "existing_credits"]


def group_of(col):
    """'checking_status_<0' -> ('checking_status', '<0'); numeric columns map to themselves."""
    for g in CATEGORICAL:
        if col.startswith(g + "_"):
            return g, col[len(g) + 1:]
    return col, None


def load_model():
    return joblib.load("models/forest.joblib")


def shap_by_field(forest, X):
    """SHAP values for the 'bad' class, summed back to one column per original field."""
    sv = shap.TreeExplainer(forest).shap_values(X)
    # Output shape differs between SHAP versions: list of arrays, or 3D array
    if isinstance(sv, list):
        sv = sv[1]
    elif sv.ndim == 3:
        sv = sv[:, :, 1]
    groups = {}
    for i, col in enumerate(X.columns):
        groups.setdefault(group_of(col)[0], []).append(i)
    return pd.DataFrame({g: sv[:, idx].sum(axis=1) for g, idx in groups.items()}, index=X.index)


def field_value(X, row, field):
    """Readable value of an original field for one applicant."""
    cols = [c for c in X.columns if group_of(c)[0] == field]
    if len(cols) == 1 and group_of(cols[0])[1] is None:
        return X.loc[row, cols[0]]
    for c in cols:
        if X.loc[row, c] == 1:
            return group_of(c)[1]
    return "unknown"


def top_factors(X, contrib, row, k=5):
    s = contrib.loc[row]
    top = s.reindex(s.abs().sort_values(ascending=False).index)[:k]
    out = []
    for field, val in top.items():
        raised = val > 0
        out.append({
            "field": field,
            "value": field_value(X, row, field),
            "shap": round(float(val), 4),
            "direction": "raises default risk" if raised else "lowers default risk",
        })
    return out


def evidence_lines(ev, applicant_id):
    """One line per checked field: verified, contradicted or no result (simulated)."""
    g = ev[ev["applicant_id"] == applicant_id]
    lines = []
    for _, r in g.iterrows():
        if not r["available"]:
            status = "NO RESULT"
        elif r["conflict"]:
            status = "CONTRADICTED"
        else:
            status = "VERIFIED"
        lines.append({
            "field": r["field"], "status": status, "source": r["source_name"],
            "stated": r["stated"], "source_value": r["source_value"],
            "evidence_id": r["evidence_id"], "simulated": True,
        })
    return lines


def build_explanation(X, contrib, ev, row, applicant_id, decision, verdict):
    factors = top_factors(X, contrib, row)
    evid = evidence_lines(ev, applicant_id)
    reasons = "; ".join(f"{f['field']} = {f['value']} {f['direction']}" for f in factors[:3])
    bad = [e["field"] for e in evid if e["status"] == "CONTRADICTED"]
    gaps = [e["field"] for e in evid if e["status"] == "NO RESULT"]
    n_checked = sum(1 for e in evid if e["status"] != "NO RESULT")
    text = (f"Decision: {decision}. Main model factors: {reasons}. "
            f"Evidence verdict: {verdict} ({n_checked} of {len(evid)} fields checked)")
    if bad:
        text += f"; contradicted: {', '.join(bad)}"
    if gaps:
        text += f"; no result for: {', '.join(gaps)}"
    return {"decision": decision, "factors": factors, "evidence": evid, "summary": text + "."}


if __name__ == "__main__":
    from sklearn.model_selection import train_test_split
    from src.evidence_generator import generate_evidence
    from src.provenance import add_provenance
    from src.reliability import add_credibility
    from src.conflict_detection import detect_conflicts

    raw = pd.read_csv("data/german_credit_raw.csv")
    y = (raw["class"] == "bad").astype(int)
    _, test_idx = train_test_split(raw.index, test_size=0.2, random_state=42, stratify=y)
    X_test = pd.read_csv("data/X_test.csv")
    forest = load_model()
    contrib = shap_by_field(forest, X_test)

    ev = add_credibility(add_provenance(generate_evidence(raw)))
    verdicts = detect_conflicts(ev).set_index("applicant_id")["verdict"]
    p = forest.predict_proba(X_test)[:, 1]

    for row in range(3):
        aid = test_idx[row]
        decision = "REJECT" if p[row] >= 0.5 else "APPROVE"
        e = build_explanation(X_test, contrib, ev, row, aid, decision, verdicts[aid])
        print(f"Applicant {aid} (p_bad={p[row]:.2f})")
        print(" ", e["summary"])
        print()