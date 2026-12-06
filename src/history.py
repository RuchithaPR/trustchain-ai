"""Decision history for TrustChain AI (SQLite).
Stores every audit record with a unique ID and timestamp, and lets you
retrieve and inspect past decisions. Decision records are append-only.
ALL EVIDENCE IS SIMULATED.
"""
import json
import sqlite3
from datetime import datetime, timezone

DB_PATH = "trustchain.db"  # *.db is already in .gitignore

SCHEMA = """
CREATE TABLE IF NOT EXISTS decisions (
    audit_id        TEXT PRIMARY KEY,
    applicant_id    INTEGER NOT NULL,
    saved_at        TEXT NOT NULL,
    model_version   TEXT NOT NULL,
    final_decision  TEXT NOT NULL,
    model_says      TEXT NOT NULL,
    p_bad           REAL NOT NULL,
    confidence      REAL NOT NULL,
    confidence_level TEXT NOT NULL,
    verdict         TEXT NOT NULL,
    record_json     TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_decisions_applicant ON decisions(applicant_id);
"""


def connect(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def save_decisions(records, db_path=DB_PATH):
    """Append audit records. Each gets its own saved_at timestamp."""
    conn = connect(db_path)
    with conn:
        for rec in records:
            conn.execute(
                "INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (
                    rec["audit_id"], rec["applicant_id"],
                    datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    rec["model_version"], rec["final_decision"],
                    rec["model"]["model_says"], rec["model"]["p_bad"],
                    rec["confidence"]["final_confidence"], rec["confidence"]["level"],
                    rec["evidence_verdict"], json.dumps(rec),
                ),
            )
    conn.close()
    return len(records)


def get_decision(audit_id, db_path=DB_PATH):
    """Full audit record for one decision, or None."""
    conn = connect(db_path)
    row = conn.execute("SELECT record_json FROM decisions WHERE audit_id=?", (audit_id,)).fetchone()
    conn.close()
    return json.loads(row["record_json"]) if row else None


def history_for_applicant(applicant_id, db_path=DB_PATH):
    """All saved decisions for one applicant, newest first (summary rows)."""
    conn = connect(db_path)
    rows = conn.execute(
        "SELECT audit_id, saved_at, final_decision, confidence, confidence_level, verdict "
        "FROM decisions WHERE applicant_id=? ORDER BY saved_at DESC", (applicant_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def list_decisions(limit=20, decision=None, level=None, db_path=DB_PATH):
    """Summary list, optionally filtered by final decision or confidence level."""
    q = ("SELECT audit_id, applicant_id, saved_at, final_decision, p_bad, "
         "confidence, confidence_level, verdict FROM decisions WHERE 1=1")
    args = []
    if decision:
        q += " AND final_decision=?"
        args.append(decision)
    if level:
        q += " AND confidence_level=?"
        args.append(level)
    q += " ORDER BY saved_at DESC, applicant_id LIMIT ?"
    args.append(limit)
    conn = connect(db_path)
    rows = conn.execute(q, args).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def count_decisions(db_path=DB_PATH):
    conn = connect(db_path)
    n = conn.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]
    conn.close()
    return n


if __name__ == "__main__":
    from src.audit import build_audit_records

    recs = build_audit_records()
    saved = save_decisions(recs)
    print(f"Saved {saved} decisions. Total in history: {count_decisions()}")
    print()
    for row in list_decisions(limit=3):
        print(row)
    print()
    full = get_decision(recs[0]["audit_id"])
    print("Retrieved audit_id:", full["audit_id"])
    print("Reasoning:", full["reasoning"])
    print("Final decision:", full["final_decision"])