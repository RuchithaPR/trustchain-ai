"""Simulated evidence sources for TrustChain AI.
ALL SOURCES HERE ARE SIMULATED. No real bank, employer or bureau is used.
"""

# Each source: which applicant fields it can check, and how much we trust it.
# Reliability values (0 to 1) are our own assumptions for the demo.
SOURCES = {
    "bank_statement": {
        "name": "Bank statement",
        "fields": ["savings_status", "checking_status"],
        "reliability": 0.90,
        "simulated": True,
    },
    "employer_record": {
        "name": "Employer record",
        "fields": ["employment"],
        "reliability": 0.80,
        "simulated": True,
    },
    "credit_bureau": {
        "name": "Credit bureau",
        "fields": ["existing_credits"],
        "reliability": 0.95,
        "simulated": True,
    },
}


def source_for_field(field):
    """Return the source id that checks a given applicant field."""
    for source_id, info in SOURCES.items():
        if field in info["fields"]:
            return source_id
    return None