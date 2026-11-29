"""Step 5: the profile page reads from the database."""

import re
from datetime import date

import pytest

from database.db import create_user, get_db, get_user_by_email
from database.queries import (
    get_category_breakdown,
    get_recent_transactions,
    get_summary_stats,
    get_user_by_id,
)

CATEGORIES_LARGEST_FIRST = [
    "Shopping", "Bills", "Food", "Health", "Entertainment", "Other", "Transport",
]


def run_sql(sql, params=()):
    conn = get_db()
    try:
        with conn:
            conn.execute(sql, params)
    finally:
        conn.close()


def add_expense(user_id, amount, category, day, description=None):
    run_sql(
        "INSERT INTO expenses (user_id, amount, category, date, description) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, amount, category, day, description),
    )


def sign_in(client, email="demo@spendly.com", password="demo123"):
    response = client.post("/login", data={"email": email, "password": password})
    assert response.status_code == 302


@pytest.fixture
def seed_user_id(app):
    return get_user_by_email("demo@spendly.com")["id"]


@pytest.fixture
def empty_user_id(app):
    return create_user("Asha", "asha@example.com", "password123")


# --- get_user_by_id -------------------------------------------------- #

def test_user_by_id(seed_user_id):
    run_sql(
        "UPDATE users SET created_at = ? WHERE id = ?",
        ("2026-01-15 10:30:00", seed_user_id),
    )
    assert get_user_by_id(seed_user_id) == {
        "name": "Demo User",
        "email": "demo@spendly.com",
        "member_since": "January 2026",
    }


def test_user_by_id_unknown(app):
    assert get_user_by_id(9999) is None


# --- get_summary_stats ----------------------------------------------- #

def test_summary_stats(seed_user_id):
    assert get_summary_stats(seed_user_id) == {
        "total_spent": 5770.00,
        "transaction_count": 8,
        "top_category": "Shopping",
    }


def test_summary_stats_without_expenses(empty_user_id):
    assert get_summary_stats(empty_user_id) == {
        "total_spent": 0,
        "transaction_count": 0,
        "top_category": "—",
    }


def test_top_category_tie_goes_to_first_name(empty_user_id):
    add_expense(empty_user_id, 100, "Transport", "2026-01-01")
    add_expense(empty_user_id, 100, "Bills", "2026-01-02")
    assert get_summary_stats(empty_user_id)["top_category"] == "Bills"
    assert get_category_breakdown(empty_user_id)[0]["name"] == "Bills"


# --- get_recent_transactions ----------------------------------------- #

def test_recent_transactions(seed_user_id):
    transactions = get_recent_transactions(seed_user_id)
    assert len(transactions) == 8
    for transaction in transactions:
        assert set(transaction) == {"date", "description", "category", "amount"}
    dates = [transaction["date"] for transaction in transactions]
    assert dates == sorted(dates, reverse=True)


def test_recent_transactions_without_expenses(empty_user_id):
    assert get_recent_transactions(empty_user_id) == []


def test_recent_transactions_limited_to_newest_ten(empty_user_id):
    for day in range(1, 13):
        add_expense(empty_user_id, day, "Food", date(2026, 1, day).isoformat(), "Meal")

    transactions = get_recent_transactions(empty_user_id)

    assert [t["amount"] for t in transactions] == list(range(12, 2, -1))
    assert get_summary_stats(empty_user_id)["transaction_count"] == 12
    assert get_summary_stats(empty_user_id)["total_spent"] == 78
    assert get_category_breakdown(empty_user_id)[0]["amount"] == 78


def test_same_day_transactions_newest_entry_first(empty_user_id):
    add_expense(empty_user_id, 1, "Food", "2026-01-01", "first")
    add_expense(empty_user_id, 2, "Food", "2026-01-01", "second")
    descriptions = [t["description"] for t in get_recent_transactions(empty_user_id)]
    assert descriptions == ["second", "first"]


@pytest.mark.parametrize("description", [None, ""])
def test_missing_description_shows_dash(empty_user_id, description):
    add_expense(empty_user_id, 10, "Food", "2026-01-01", description)
    assert get_recent_transactions(empty_user_id)[0]["description"] == "—"


# --- get_category_breakdown ------------------------------------------ #

def test_category_breakdown(seed_user_id):
    categories = get_category_breakdown(seed_user_id)

    assert [c["name"] for c in categories] == CATEGORIES_LARGEST_FIRST
    amounts = [c["amount"] for c in categories]
    assert amounts == [1800, 1450, 1100, 600, 400, 300, 120]
    percentages = [c["pct"] for c in categories]
    assert percentages == [32, 25, 19, 10, 7, 5, 2]
    assert all(isinstance(pct, int) for pct in percentages)


@pytest.mark.parametrize("amounts", [[1, 1, 1], [1, 1, 1, 1, 1, 1], [995, 1, 1, 1, 1, 1]])
def test_category_percentages_sum_to_100(empty_user_id, amounts):
    for category, amount in zip(CATEGORIES_LARGEST_FIRST, amounts):
        add_expense(empty_user_id, amount, category, "2026-01-01")
    categories = get_category_breakdown(empty_user_id)
    assert sum(c["pct"] for c in categories) == 100


def test_category_breakdown_zero_total(empty_user_id):
    add_expense(empty_user_id, 0, "Food", "2026-01-01")
    assert get_category_breakdown(empty_user_id) == [
        {"name": "Food", "amount": 0, "pct": 0}
    ]


def test_category_breakdown_without_expenses(empty_user_id):
    assert get_category_breakdown(empty_user_id) == []


# --- GET /profile ---------------------------------------------------- #

def test_profile_requires_sign_in(client):
    response = client.get("/profile")
    assert response.status_code == 302
    assert response.headers["Location"] == "/login"


def test_profile_for_seed_user(client, seed_user_id):
    run_sql(
        "UPDATE users SET created_at = ? WHERE id = ?",
        ("2026-01-15 10:30:00", seed_user_id),
    )
    sign_in(client)
    response = client.get("/profile")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Demo User" in page
    assert "demo@spendly.com" in page
    assert ">DU<" in page
    assert "Member since January 2026" in page
    assert "₹5,770.00" in page
    assert re.search(r'profile-stat-value">8<', page)
    assert re.search(r'profile-stat-value">Shopping<', page)

    dates = re.findall(r'<td class="profile-date">([\d-]+)</td>', page)
    assert len(dates) == 8
    assert dates == sorted(dates, reverse=True)

    names = re.findall(r'profile-category-name">(\w+)<', page)
    assert names == CATEGORIES_LARGEST_FIRST
    widths = re.findall(r"width: (\d+)%", page)
    assert widths == ["32", "25", "19", "10", "7", "5", "2"]


@pytest.mark.usefixtures("empty_user_id")
def test_profile_for_new_user(client):
    sign_in(client, "asha@example.com", "password123")
    response = client.get("/profile")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Asha" in page
    assert ">A<" in page
    assert "₹0.00" in page
    assert re.search(r'profile-stat-value">0<', page)
    assert re.search(r'profile-stat-value">—<', page)
    assert "profile-date" not in page
    assert "profile-category-name" not in page
    # Nothing belonging to the demo user leaks through
    assert "Demo User" not in page
    assert "Groceries" not in page


def test_profile_with_stale_session(client):
    with client.session_transaction() as session:
        session["user_id"] = 9999
        session["user_name"] = "Gone"

    response = client.get("/profile")

    assert response.status_code == 302
    assert response.headers["Location"] == "/login"
    assert client.get("/login").status_code == 200
