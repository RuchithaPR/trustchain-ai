"""Audit trail generation for TrustChain AI.
One complete, self-contained record per decision: input, evidence, sources,
confidence, reasoning and final decision. The actual outcome is NOT stored
here; it is added later through the feedback table.
ALL EVIDENCE IS SIMULATED.
"""
import json
import uuid
from datetime import datetime, timezone
import joblib
import pandas as pd
from src.decision import decide_all, THRESHOLD
from src.explain import shap_by_field, build_explanation
from src.evidence_generator import generate_evidence
from src.provenance import add_provenance
from src.reliability import add_credibility
from src.missing_info import missing_info

MODEL_VERSION = "random-forest-300-seed42"
EXCLUDED_INPUT = ["class", "personal_status", "foreign_worker"]  # label + fairness drops


def _plain(obj):
    """Convert numpy values so the record is plain JSON."""
    return json.loads(json.dumps(obj, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def build_audit_records():
    raw = pd.read_csv("data/german_credit_raw.csv")
    inputs = raw.drop(columns=EXCLUDED_INPUT, errors="ignore")
    res = decide_all()
    X_test = pd.read_csv("data/X_test.csv")
    forest = joblib.load("models/forest.joblib")
    contrib = shap_by_field(forest, X_test)
    ev = add_credibility(add_provenance(generate_evidence(raw)))
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    records = []
    for i, r in enumerate(res.itertuples()):
        aid = int(r.applicant_id)
        expl = build_explanation(X_test, contrib, ev, i, aid, r.final_decision, r.verdict)
        records.append(_plain({
            "audit_id": str(uuid.uuid4()),
            "created_at": created_at,
            "model_version": MODEL_VERSION,
            "threshold": THRESHOLD,
            "applicant_id": aid,
            "input": inputs.loc[aid].to_dict(),
            "model": {"p_bad": r.p_bad, "model_says": r.model_says},
            "evidence": expl["evidence"],
            "evidence_verdict": r.verdict,
            "confidence": {
                "model_certainty": r.confidence,
                "reliability": r.reliability,
                "consistency": r.consistency,
                "completeness": r.completeness,
                "evidence_score": r.evidence_score,
                "final_confidence": r.final_confidence,
                "level": r.confidence_level,
            },
            "top_factors": expl["factors"],
            "missing_info": missing_info(ev, aid),
            "reasoning": expl["summary"],
            "final_decision": r.final_decision,
            "evidence_is_simulated": True,
        }))
    return records


if __name__ == "__main__":
    recs = build_audit_records()
    print(len(recs), "audit records built")
    print(json.dumps(recs[0], indent=2)[:2500])