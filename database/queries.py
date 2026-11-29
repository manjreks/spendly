"""Read queries for the profile page.

Each function opens its own connection and closes it before returning.
"""

from datetime import date

from database.db import get_db


def get_user_by_id(user_id):
    """Return a dict with name, email and member_since, or None if there is no such user."""
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return None
    # created_at starts with YYYY-MM-DD, whatever time format follows.
    joined = date.fromisoformat(row["created_at"][:10])
    return {
        "name": row["name"],
        "email": row["email"],
        "member_since": joined.strftime("%B %Y"),
    }


# --- BEGIN transaction history (subagent 1) ------------------------- #

def get_recent_transactions(user_id, limit=10):
    """Return up to limit of a user's expenses as dicts, newest date first.

    Each dict has date, description, category and amount. A missing or empty
    description is returned as an em dash.
    """
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT date, description, category, amount FROM expenses "
            "WHERE user_id = ? ORDER BY date DESC, id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    finally:
        conn.close()

    return [
        {
            "date": row["date"],
            "description": row["description"] or "—",
            "category": row["category"],
            "amount": row["amount"],
        }
        for row in rows
    ]

# --- END transaction history ---------------------------------------- #


# --- BEGIN summary stats (subagent 2) ------------------------------- #

def get_summary_stats(user_id):
    """Return a dict with total_spent, transaction_count and top_category over all the user's expenses.

    top_category is the category with the largest total, the first by name on a tie.
    A user with no expenses gets zeros and "—".
    """
    conn = get_db()
    try:
        # One statement, so all three figures come from the same snapshot.
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS transaction_count,
                COALESCE(SUM(amount), 0) AS total_spent,
                (
                    SELECT category FROM expenses
                    WHERE user_id = ?
                    GROUP BY category
                    ORDER BY ROUND(SUM(amount), 2) DESC, category ASC
                    LIMIT 1
                ) AS top_category
            FROM expenses
            WHERE user_id = ?
            """,
            (user_id, user_id),
        ).fetchone()
    finally:
        conn.close()

    if row["transaction_count"] == 0:
        return {"total_spent": 0, "transaction_count": 0, "top_category": "—"}
    return {
        "total_spent": round(row["total_spent"], 2),
        "transaction_count": row["transaction_count"],
        "top_category": row["top_category"],
    }

# --- END summary stats ---------------------------------------------- #


# --- BEGIN category breakdown (subagent 3) -------------------------- #

def get_category_breakdown(user_id):
    """Return a list of dicts with name, amount and pct, one per category the user has spent in.

    The largest amount comes first, with ties ordered by name. pct is the integer
    share of the user's total; the first row absorbs the rounding remainder so the
    values sum to 100. If the total is zero, every pct is 0.
    """
    conn = get_db()
    try:
        # Order by the rounded sum so float noise cannot break a tie between equal amounts.
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses "
            "WHERE user_id = ? GROUP BY category "
            "ORDER BY ROUND(SUM(amount), 2) DESC, category ASC",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()

    total = sum(row["total"] for row in rows)
    breakdown = [
        {
            "name": row["category"],
            "amount": round(row["total"], 2),
            "pct": round(row["total"] / total * 100) if total else 0,
        }
        for row in rows
    ]
    if total:
        breakdown[0]["pct"] += 100 - sum(item["pct"] for item in breakdown)
    return breakdown

# --- END category breakdown ----------------------------------------- #
