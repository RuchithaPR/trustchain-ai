import os
import pandas as pd
import streamlit as st
from src.history import (DB_PATH, count_decisions, list_decisions,
                         history_for_applicant, get_decision)
from src.performance import load_feedback, evaluate
from src.pipeline import run_pipeline


@st.cache_resource(show_spinner="Preparing decisions (first run only)...")
def ensure_database():
    if not os.path.exists(DB_PATH) or count_decisions() == 0:
        run_pipeline(DB_PATH)
    return True


@st.cache_data(show_spinner=False)
def get_feedback_df():
    return load_feedback()


@st.cache_data(show_spinner=False)
def get_metrics():
    return evaluate()


def get_recent(limit=10):
    return pd.DataFrame(list_decisions(limit=limit))


@st.cache_data(show_spinner=False)
def get_applicant_list():
    """All decided applicants with their final decision, sorted by id."""
    df = pd.DataFrame(list_decisions(limit=1000))
    return df[["applicant_id", "final_decision"]].drop_duplicates("applicant_id").sort_values("applicant_id")


def get_record(applicant_id):
    """Newest full audit record for one applicant."""
    rows = history_for_applicant(int(applicant_id))
    return get_decision(rows[0]["audit_id"]) if rows else None


@st.cache_data(show_spinner=False)
def get_evidence_df():
    """Full simulated evidence table (all 1000 applicants) with credibility."""
    from src.evidence_generator import generate_evidence
    from src.provenance import add_provenance
    from src.reliability import add_credibility
    raw = pd.read_csv("data/german_credit_raw.csv")
    return add_credibility(add_provenance(generate_evidence(raw)))


@st.cache_data(show_spinner=False)
def get_source_scores():
    """One row per simulated source with its credibility score."""
    from src.reliability import score_sources
    ev = get_evidence_df()
    names = ev[["source_id", "source_name"]].drop_duplicates()
    return score_sources(ev).merge(names, on="source_id")


def get_history(decision=None, level=None, limit=500):
    """Decision history rows, optionally filtered."""
    return pd.DataFrame(list_decisions(limit=limit, decision=decision, level=level))


def get_outcome_rows():
    """Decisions joined with outcomes (feedback)."""
    from src.feedback import list_outcomes
    return pd.DataFrame(list_outcomes(limit=1000))


def reset_database():
    """Delete the database, clear caches and rebuild one clean batch of 200 decisions."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    st.cache_data.clear()
    st.cache_resource.clear()
    run_pipeline(DB_PATH)