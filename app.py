import os
import secrets
import sqlite3

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import create_user, get_db, get_user_by_email, init_db, seed_db

app = Flask(__name__)
# Without SECRET_KEY, a random key is used and every restart signs users out.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

with app.app_context():
    init_db()
    seed_db()

# Hardcoded data for the profile page design. It is not read from the database.
SAMPLE_PROFILE = {
    "user": {
        "name": "Demo User",
        "email": "demo@spendly.com",
        "initials": "DU",
        "member_since": "November 2026",
    },
    "summary": {
        "total_spent": 5770.00,
        "transaction_count": 8,
        "top_category": "Shopping",
    },
    # Newest first
    "transactions": [
        {"date": "2026-11-27", "description": "Groceries", "category": "Food", "amount": 850.00},
        {"date": "2026-11-23", "description": "Gift", "category": "Other", "amount": 300.00},
        {"date": "2026-11-19", "description": "Clothes", "category": "Shopping", "amount": 1800.00},
        {"date": "2026-11-15", "description": "Movie ticket", "category": "Entertainment", "amount": 400.00},
        {"date": "2026-11-11", "description": "Pharmacy", "category": "Health", "amount": 600.00},
        {"date": "2026-11-08", "description": "Electricity bill", "category": "Bills", "amount": 1450.00},
        {"date": "2026-11-05", "description": "Metro recharge", "category": "Transport", "amount": 120.00},
        {"date": "2026-11-02", "description": "Lunch", "category": "Food", "amount": 250.00},
    ],
    # Largest first; percent is the rounded share of total_spent
    "categories": [
        {"name": "Shopping", "amount": 1800.00, "percent": 31},
        {"name": "Bills", "amount": 1450.00, "percent": 25},
        {"name": "Food", "amount": 1100.00, "percent": 19},
        {"name": "Health", "amount": 600.00, "percent": 10},
        {"name": "Entertainment", "amount": 400.00, "percent": 7},
        {"name": "Other", "amount": 300.00, "percent": 5},
        {"name": "Transport", "amount": 120.00, "percent": 2},
    ],
}


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


def _registration_error(name, email, password):
    """Return the first validation error message, or None if the input is valid."""
    if not name or not email or not password:
        return "All fields are required."
    local, _, domain = email.partition("@")
    if not local or not domain or "@" in domain or email.split() != [email]:
        return "Enter a valid email address."
    if len(password) < 8:
        return "Password must be at least 8 characters."
    return None


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    error = _registration_error(name, email, password)
    if error is None:
        try:
            create_user(name, email, password)
        except sqlite3.IntegrityError:
            error = "An account with that email already exists."
        else:
            return redirect(url_for("login"))

    return render_template("register.html", error=error, name=name, email=email), 400


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        return render_template("login.html", error="All fields are required.", email=email), 400

    user = get_user_by_email(email)
    # One message for both cases, so sign-in does not reveal which emails exist.
    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template("login.html", error="Invalid email or password.", email=email), 401

    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return redirect(url_for("profile"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    return render_template("profile.html", **SAMPLE_PROFILE)


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
