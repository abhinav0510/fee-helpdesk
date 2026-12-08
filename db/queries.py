"""Read-only queries over db/college.db.

Every query is parameterized (the ? placeholders), so input like "S101' OR '1'='1"
is treated as plain text and can never change the SQL.
Results never include student names: names are personal data and must not reach the LLM.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "college.db"

NOT_FOUND = {"error": "student not found"}


def _connect():
    # Open read-only so these functions can never change the data.
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def get_fee_due(student_id):
    """Return the fee summary for one student, or {"error": ...} if unknown."""
    conn = _connect()
    row = conn.execute(
        """
        SELECT s.student_id, s.course, s.year, f.total_fee, f.due_amount, f.due_date
        FROM students s JOIN fees f ON f.student_id = s.student_id
        WHERE s.student_id = ?
        """,
        (student_id,),
    ).fetchone()
    conn.close()
    if row is None:
        return NOT_FOUND
    return dict(row)


def get_payment_history(student_id):
    """Return all payments for one student, oldest first, or {"error": ...} if unknown."""
    conn = _connect()
    exists = conn.execute("SELECT 1 FROM students WHERE student_id = ?", (student_id,)).fetchone()
    if exists is None:
        conn.close()
        return NOT_FOUND
    rows = conn.execute(
        """
        SELECT payment_id, amount, paid_on
        FROM payments
        WHERE student_id = ?
        ORDER BY paid_on
        """,
        (student_id,),
    ).fetchall()
    conn.close()
    payments = [dict(r) for r in rows]
    return {
        "student_id": student_id,
        "payments": payments,
        "total_paid": sum(p["amount"] for p in payments),
    }
