"""Confidence estimation for TrustChain AI.
Evidence score = blend of reliability, consistency and completeness.
Final confidence = model certainty x evidence score.
ALL EVIDENCE IS SIMULATED. The weights and level cut-offs are our own assumptions.
"""
import pandas as pd
from src.evidence_generator import CHECKED_FIELDS

W_RELIABILITY = 0.2   # our assumption
W_CONSISTENCY = 0.5   # our assumption
W_COMPLETENESS = 0.3  # our assumption

HIGH_CUTOFF = 0.35    # placeholder: tune after looking at the distribution
MEDIUM_CUTOFF = 0.15  # placeholder: tune after looking at the distribution


def confidence_components(ev, verdicts):
    """One row per applicant with the three evidence components and their blend."""
    avail = ev[ev["available"]]
    reliability = avail.groupby("applicant_id")["credibility"].mean()

    out = verdicts[["applicant_id", "n_available", "severity"]].copy()
    out["reliability"] = out["applicant_id"].map(reliability).fillna(0.0)
    # No evidence at all means nothing was checked, so consistency is 0, not 1
    out["consistency"] = (1 - out["severity"]).where(out["n_available"] > 0, 0.0)
    out["completeness"] = out["n_available"] / len(CHECKED_FIELDS)
    out["evidence_score"] = (
        W_RELIABILITY * out["reliability"]
        + W_CONSISTENCY * out["consistency"]
        + W_COMPLETENESS * out["completeness"]
    )
    cols = ["reliability", "consistency", "completeness", "evidence_score"]
    out[cols] = out[cols].round(3)
    return out.drop(columns=["severity"])


def final_confidence(model_certainty, evidence_score):
    return (model_certainty * evidence_score).round(3)


def confidence_level(score):
    if score >= HIGH_CUTOFF:
        return "HIGH"
    if score >= MEDIUM_CUTOFF:
        return "MEDIUM"
    return "LOW"


if __name__ == "__main__":
    from src.evidence_generator import generate_evidence
    from src.provenance import add_provenance
    from src.reliability import add_credibility
    from src.conflict_detection import detect_conflicts

    raw = pd.read_csv("data/german_credit_raw.csv")
    ev = add_credibility(add_provenance(generate_evidence(raw)))
    comp = confidence_components(ev, detect_conflicts(ev))
    print(comp[["reliability", "consistency", "completeness", "evidence_score"]].describe().round(3).to_string())
    print()
    print(comp.head(5).to_string(index=False))