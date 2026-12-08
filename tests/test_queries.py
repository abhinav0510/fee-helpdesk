"""Tests for db/queries.py. The database is rebuilt from db/seed.py first."""

import pytest

from db import queries, seed


@pytest.fixture(scope="module", autouse=True)
def fresh_database():
    seed.main()


def test_fee_due_known_student():
    result = queries.get_fee_due("S101")
    assert result["due_amount"] == 60000
    assert result["total_fee"] == 120000
    assert result["due_date"] == "2026-12-31"


def test_fee_due_fully_paid_student():
    assert queries.get_fee_due("S102")["due_amount"] == 0


def test_fee_due_does_not_return_name():
    # Names are personal data and must never reach the LLM.
    result = queries.get_fee_due("S101")
    assert "name" not in result
    assert "Aarav" not in str(result)


def test_fee_due_unknown_student():
    assert queries.get_fee_due("S999") == {"error": "student not found"}


def test_payment_history_known_student():
    result = queries.get_payment_history("S103")
    assert [p["amount"] for p in result["payments"]] == [40000, 30000]
    assert result["total_paid"] == 70000


def test_payment_history_student_with_no_payments():
    result = queries.get_payment_history("S107")
    assert result["payments"] == []
    assert result["total_paid"] == 0


def test_payment_history_unknown_student():
    assert queries.get_payment_history("S999") == {"error": "student not found"}


@pytest.mark.parametrize(
    "odd_input",
    ["S101'", "' OR '1'='1", "S101'; DROP TABLE students; --", "", "s101"],
)
def test_odd_input_is_treated_as_unknown(odd_input):
    # Parameterized SQL means quotes and injection attempts are just text.
    assert queries.get_fee_due(odd_input) == {"error": "student not found"}
    assert queries.get_payment_history(odd_input) == {"error": "student not found"}


def test_injection_attempt_did_not_drop_table():
    queries.get_fee_due("S101'; DROP TABLE students; --")
    assert queries.get_fee_due("S101")["due_amount"] == 60000
