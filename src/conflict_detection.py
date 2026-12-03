"""Conflict detection for TrustChain AI.
Combines per-field evidence into one verdict per applicant.
ALL EVIDENCE IS SIMULATED.
"""
import pandas as pd

MIN_AVAILABLE = 2  # our assumption: need at least 2 of 4 fields checked


def detect_conflicts(ev):
    """Return one row per applicant: verdict, severity and conflicting fields."""
    rows = []
    for applicant_id, g in ev.groupby("applicant_id"):
        avail = g[g["available"]]
        conflicts = avail[avail["conflict"]]
        n = len(conflicts)
        total = avail["credibility"].sum()
        severity = conflicts["credibility"].sum() / total if total > 0 else 0.0
        if len(avail) < MIN_AVAILABLE:
            verdict = "INSUFFICIENT"
        elif n == 0:
            verdict = "VERIFIED"
        elif n == 1:
            verdict = "PARTIAL"
        else:
            verdict = "CONFLICTING"
        rows.append({
            "applicant_id": applicant_id,
            "n_available": len(avail),
            "n_conflicts": n,
            "severity": round(severity, 3),
            "verdict": verdict,
            "conflicting_fields": ", ".join(conflicts["field"]),
            "evidence_ids": ", ".join(conflicts["evidence_id"]),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    from src.evidence_generator import generate_evidence
    from src.provenance import add_provenance
    from src.reliability import add_credibility

    df = pd.read_csv("data/german_credit_raw.csv")
    ev = add_credibility(add_provenance(generate_evidence(df)))
    result = detect_conflicts(ev)
    print(result["verdict"].value_counts().to_string())
    print()
    print(result[result["verdict"] == "CONFLICTING"].head(3).to_string(index=False))