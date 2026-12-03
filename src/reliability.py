"""Evidence reliability scoring for TrustChain AI.
Credibility of a source = blend of our prior trust and how often it agrees
with what applicants stated. ALL SOURCES ARE SIMULATED.
"""
import pandas as pd
from src.evidence_sources import SOURCES

PRIOR_WEIGHT = 0.5  # our assumption: half prior trust, half observed agreement


def score_sources(ev):
    """Return one row per source with its credibility score."""
    rows = []
    for source_id, info in SOURCES.items():
        recs = ev[(ev["source_id"] == source_id) & ev["available"]]
        agreement = 1 - recs["conflict"].mean() if len(recs) else info["reliability"]  # no data: fall back to prior
        credibility = PRIOR_WEIGHT * info["reliability"] + (1 - PRIOR_WEIGHT) * agreement
        rows.append({
            "source_id": source_id,
            "base_reliability": info["reliability"],
            "agreement_rate": round(agreement, 3),
            "credibility": round(credibility, 3),
            "records": len(recs),
        })
    return pd.DataFrame(rows)


def add_credibility(ev):
    """Attach each source's credibility score to every evidence record."""
    scores = score_sources(ev).set_index("source_id")["credibility"]
    ev = ev.copy()
    ev["credibility"] = ev["source_id"].map(scores)
    return ev


if __name__ == "__main__":
    from src.evidence_generator import generate_evidence
    from src.provenance import add_provenance

    df = pd.read_csv("data/german_credit_raw.csv")
    ev = add_provenance(generate_evidence(df))
    print(score_sources(ev).to_string(index=False))