import os
import secrets
import sqlite3

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database import queries
from database.db import create_user, get_db, get_user_by_email, init_db, seed_db

app = Flask(__name__)
# Without SECRET_KEY, a random key is used and every restart signs users out.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

with app.app_context():
    init_db()
    seed_db()

# ------------------------------------------------------------------ #
# Profile page data                                                   #
# ------------------------------------------------------------------ #

def _initials(name):
    """Return the first letters of the first and last words of a name, uppercased."""
    words = name.split()
    return "".join(word[0] for word in words[:1] + words[1:][-1:]).upper()


# --- BEGIN transaction history (subagent 1) ------------------------- #

def _transaction_history(user_id):
    """Return the user's most recent transactions, newest first, for the profile table."""
    return queries.get_recent_transactions(user_id)

# --- END transaction history ---------------------------------------- #


# --- BEGIN summary stats (subagent 2) ------------------------------- #

def _summary_stats(user_id):
    """Return the user's total spent, transaction count and top category."""
    return queries.get_summary_stats(user_id)

# --- END summary stats ---------------------------------------------- #


# --- BEGIN category breakdown (subagent 3) -------------------------- #

def _category_breakdown(user_id):
    """Return the user's per-category spending for the profile page, largest first."""
    return queries.get_category_breakdown(user_id)

# --- END category breakdown ----------------------------------------- #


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
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    user = queries.get_user_by_id(user_id)
    if user is None:
        # Keeping the session would loop: /login sends signed-in users back here.
        session.clear()
        return redirect(url_for("login"))
    user["initials"] = _initials(user["name"])

    return render_template(
        "profile.html",
        user=user,
        summary=_summary_stats(user_id),
        transactions=_transaction_history(user_id),
        categories=_category_breakdown(user_id),
    )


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
