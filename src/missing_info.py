"""Missing information detection for TrustChain AI.
Lists which checked fields are missing, contradicted or unverifiable,
and what would resolve each one. ALL EVIDENCE IS SIMULATED.
"""
import pandas as pd
from src.conflict_detection import MIN_AVAILABLE

ACTIONS = {
    "bank_statement": "request an additional (simulated) bank statement",
    "employer_record": "request an employer confirmation letter",
    "credit_bureau": "request a fresh credit bureau report",
}


def missing_info(ev, applicant_id):
    """One entry per field that is missing or contradicted for this applicant."""
    g = ev[ev["applicant_id"] == applicant_id]
    items = []
    for _, r in g.iterrows():
        if not r["available"]:
            issue = "MISSING"
            detail = f"{r['source_name']} returned no result for {r['field']}"
        elif r["conflict"]:
            issue = "CONTRADICTED"
            detail = (f"stated '{r['stated']}' but {r['source_name']} "
                      f"shows '{r['source_value']}'")
        else:
            continue
        items.append({
            "field": r["field"], "issue": issue, "detail": detail,
            "action": ACTIONS[r["source_id"]], "evidence_id": r["evidence_id"],
        })
    return items


def is_sufficient(ev, applicant_id):
    """True if enough fields were checked to support an automatic decision."""
    g = ev[ev["applicant_id"] == applicant_id]
    return int(g["available"].sum()) >= MIN_AVAILABLE


def missing_summary(items):
    if not items:
        return "No missing or contradicted evidence."
    return "; ".join(f"{i['field']}: {i['issue'].lower()} ({i['action']})" for i in items)


if __name__ == "__main__":
    from src.evidence_generator import generate_evidence
    from src.provenance import add_provenance
    from src.reliability import add_credibility

    raw = pd.read_csv("data/german_credit_raw.csv")
    ev = add_credibility(add_provenance(generate_evidence(raw)))
    for aid in [0, 1, 3]:
        items = missing_info(ev, aid)
        print(f"Applicant {aid}: sufficient={is_sufficient(ev, aid)}")
        print(" ", missing_summary(items))
        print()