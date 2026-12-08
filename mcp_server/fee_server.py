"""MCP server exposing the fee database as tools for AI agents.

Run it (stdio transport, used by the Fee Agent in Phase 6):
    python mcp_server/fee_server.py

The docstrings on the tools matter: the LLM reads them to decide which tool to call.
"""

import sys
from pathlib import Path

# Let this file import db/ even when started from another folder (as MCP clients do).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from db import queries  # noqa: E402

mcp = FastMCP("fee-helpdesk")


@mcp.tool()
def get_fee_due(student_id: str) -> dict:
    """Get a student's current fee status.

    Use this for questions like "how much do I owe?", "what is my due date?" or
    "what is my total fee?".

    Args:
        student_id: the student's ID, for example "S101".

    Returns:
        student_id, course, year, total_fee (INR), due_amount (INR still unpaid)
        and due_date (YYYY-MM-DD), or {"error": "student not found"}.
    """
    return queries.get_fee_due(student_id)


@mcp.tool()
def get_payment_history(student_id: str) -> dict:
    """Get every payment a student has made, oldest first.

    Use this for questions like "what have I paid?", "when was my last payment?"
    or "show my receipts".

    Args:
        student_id: the student's ID, for example "S101".

    Returns:
        student_id, payments (list of payment_id, amount in INR, paid_on as
        YYYY-MM-DD) and total_paid (INR), or {"error": "student not found"}.
    """
    return queries.get_payment_history(student_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
