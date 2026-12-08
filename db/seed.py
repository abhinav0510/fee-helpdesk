"""Create db/college.db with fake students, fees and payments.

Safe to run twice: tables are dropped and recreated each time.
due_amount is calculated from the payments, so the numbers always add up.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "college.db"

# (student_id, name, course, year)
STUDENTS = [
    ("S101", "Aarav Sharma", "B.Tech CSE", 2),
    ("S102", "Diya Patel", "BBA", 1),
    ("S103", "Rohan Gupta", "B.Tech ECE", 3),
    ("S104", "Ananya Iyer", "B.Com", 2),
    ("S105", "Kabir Singh", "MBA", 1),
    ("S106", "Meera Nair", "B.Tech CSE", 4),
    ("S107", "Arjun Reddy", "BBA", 3),
    ("S108", "Sara Khan", "B.Com", 1),
]

# (student_id, total_fee in INR, due_date). Totals match prospectus.txt.
# S106 has a 25% merit scholarship: 120000 - 30000 = 90000.
FEES = [
    ("S101", 120000, "2026-12-31"),
    ("S102", 90000, "2026-12-31"),
    ("S103", 120000, "2026-11-30"),
    ("S104", 70000, "2026-12-31"),
    ("S105", 180000, "2027-01-15"),
    ("S106", 90000, "2026-12-31"),
    ("S107", 90000, "2026-11-30"),
    ("S108", 70000, "2026-12-31"),
]

# (payment_id, student_id, amount in INR, paid_on)
PAYMENTS = [
    ("P001", "S101", 60000, "2026-07-20"),
    ("P002", "S102", 45000, "2026-07-15"),
    ("P003", "S102", 45000, "2026-11-10"),
    ("P004", "S103", 40000, "2026-07-28"),
    ("P005", "S103", 30000, "2026-10-05"),
    ("P006", "S104", 35000, "2026-07-30"),
    ("P007", "S105", 100000, "2026-08-10"),
    ("P008", "S106", 45000, "2026-07-25"),
    ("P009", "S108", 70000, "2026-07-18"),
]


def create_tables(conn):
    conn.executescript(
        """
        DROP TABLE IF EXISTS payments;
        DROP TABLE IF EXISTS fees;
        DROP TABLE IF EXISTS students;

        CREATE TABLE students (
            student_id TEXT PRIMARY KEY,
            name       TEXT NOT NULL,
            course     TEXT NOT NULL,
            year       INTEGER NOT NULL
        );

        CREATE TABLE fees (
            student_id TEXT PRIMARY KEY REFERENCES students(student_id),
            total_fee  INTEGER NOT NULL,
            due_amount INTEGER NOT NULL,
            due_date   TEXT NOT NULL
        );

        CREATE TABLE payments (
            payment_id TEXT PRIMARY KEY,
            student_id TEXT NOT NULL REFERENCES students(student_id),
            amount     INTEGER NOT NULL,
            paid_on    TEXT NOT NULL
        );
        """
    )


def total_paid(student_id):
    return sum(amount for _, sid, amount, _ in PAYMENTS if sid == student_id)


def insert_data(conn):
    conn.executemany("INSERT INTO students VALUES (?, ?, ?, ?)", STUDENTS)
    fee_rows = [(sid, total, total - total_paid(sid), due_date) for sid, total, due_date in FEES]
    conn.executemany("INSERT INTO fees VALUES (?, ?, ?, ?)", fee_rows)
    conn.executemany("INSERT INTO payments VALUES (?, ?, ?, ?)", PAYMENTS)


def main():
    conn = sqlite3.connect(DB_PATH)
    create_tables(conn)
    insert_data(conn)
    conn.commit()

    # Quick check: the due fee of S101
    row = conn.execute(
        "SELECT due_amount, due_date FROM fees WHERE student_id = ?", ("S101",)
    ).fetchone()
    conn.close()
    print(f"Created {DB_PATH.name}. S101 due fee: INR {row[0]} by {row[1]}")


if __name__ == "__main__":
    main()
