"""Simulated evidence generator for TrustChain AI.
ALL OUTPUT IS SIMULATED. No real documents or sources are used.
"""
import random
import pandas as pd
from src.evidence_sources import source_for_field

CHECKED_FIELDS = ["employment", "savings_status", "checking_status", "existing_credits"]
CONFLICT_RATE = 0.15  # our assumption: 15% of claims get contradicted
MISSING_RATE = 0.10   # our assumption: 10% of source lookups return nothing
SEED = 42             # fixed seed so results are repeatable


def generate_evidence(df, conflict_rate=CONFLICT_RATE, missing_rate=MISSING_RATE, seed=SEED):
    rng = random.Random(seed)
    miss_rng = random.Random(seed + 1)  # separate stream, so conflict draws are unchanged
    options = {f: sorted(df[f].unique().tolist()) for f in CHECKED_FIELDS}
    records = []
    for applicant_id, row in df.iterrows():
        for field in CHECKED_FIELDS:
            stated = row[field]
            if rng.random() < conflict_rate:
                source_value = rng.choice([v for v in options[field] if v != stated])
            else:
                source_value = stated
            available = miss_rng.random() >= missing_rate
            if not available:
                source_value = None  # source returned nothing
            records.append({
                "applicant_id": applicant_id,
                "field": field,
                "stated": stated,
                "source_id": source_for_field(field),
                "source_value": source_value,
                "available": available,
                "conflict": available and stated != source_value,  # missing is never a conflict
                "simulated": True,
            })
    return pd.DataFrame(records)


if __name__ == "__main__":
    df = pd.read_csv("data/german_credit_raw.csv")
    ev = generate_evidence(df)
    print(len(ev), "evidence records, all SIMULATED")
    print("Missing:", int((~ev["available"]).sum()), f"({(~ev['available']).mean():.0%})")
    print("Conflicts:", int(ev["conflict"].sum()), f"({ev['conflict'].mean():.0%})")
    print(ev[ev["conflict"]].head(3).to_string(index=False))