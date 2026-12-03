"""Provenance tracking for TrustChain AI.
Adds traceability info to every evidence record.
ALL ORIGINS ARE SIMULATED (simulated:// addresses, not real systems).
"""
from datetime import datetime, timezone
import pandas as pd
from src.evidence_sources import SOURCES


def add_provenance(ev):
    ev = ev.copy()
    collected_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    ev["evidence_id"] = [f"EV-{i:05d}" for i in range(len(ev))]
    ev["source_name"] = ev["source_id"].map(lambda s: SOURCES[s]["name"])
    ev["origin"] = [
        f"simulated://{s}/applicant/{a}"
        for s, a in zip(ev["source_id"], ev["applicant_id"])
    ]
    ev["lookup_status"] = ev["available"].map({True: "FOUND", False: "NO_RESULT"})
    ev["collected_at"] = [collected_at if a else None for a in ev["available"]]
    ev["reliability"] = ev["source_id"].map(lambda s: SOURCES[s]["reliability"])
    return ev


if __name__ == "__main__":
    from src.evidence_generator import generate_evidence

    df = pd.read_csv("data/german_credit_raw.csv")
    ev = add_provenance(generate_evidence(df))
    print(len(ev), "records with provenance")
    print(ev.iloc[0].to_string())