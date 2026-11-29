# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```powershell
.venv\Scripts\Activate.ps1          # Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
python app.py                       # dev server with debug on, http://localhost:5001; creates and seeds the database
python -m pytest                    # all tests
python -m pytest tests/test_auth.py::test_name   # single test (example path)
```

Tests live in `tests/`; there is no linter or build step. The `app` fixture in `tests/conftest.py` (which `pytest-flask` builds `client` on) points `database.db.DB_PATH` at a temporary file before importing `app`, because the import initializes and seeds the database. Test modules must not import `app` at the top level. Use `python -m pytest` rather than bare `pytest` so the project root is on `sys.path` and `app` is importable.

## Architecture

Spendly is a server-rendered Flask expense tracker using Jinja templates, plain CSS and vanilla JS, with a SQLite database. All routes live in `app.py`; there are no blueprints or app factory.

### Data layer

- `database/db.py` uses the standard library `sqlite3` with no ORM. The database file is `expense_tracker.db` in the project root (gitignored), set by the `DB_PATH` constant.
- `get_db()` returns a new connection with `sqlite3.Row` rows and foreign keys enabled. The caller closes it: `with conn:` only commits or rolls back.
- `init_db()` creates the `users` and `expenses` tables if missing. It does not alter existing tables, so after a schema change delete the database file or migrate it.
- `seed_db()` does nothing if any user exists; otherwise it adds `demo@spendly.com` (password `demo123`) and 8 expenses dated in the current month.
- `app.py` calls `init_db()` and `seed_db()` inside `app.app_context()` at import time.
- `database/queries.py` holds the profile page's read queries (no Flask imports). Each function opens and closes its own connection and returns plain dicts.
- Use `?` placeholders for values in SQL, never string formatting.
- Expense categories are Food, Transport, Bills, Health, Entertainment, Shopping and Other; dates are `YYYY-MM-DD` text. The database enforces neither, so code that writes expenses has to validate them.

### Step-by-step scaffold

The project is a teaching scaffold that students fill in one numbered step at a time, so much of it is deliberately unimplemented. Implement a step only when asked. Step specs live in `.claude/specs/`.

- Step 1 (database setup) is implemented; see Data layer above.
- Step 2 (registration) is implemented: `POST /register` validates the form in `app.py` and inserts through `create_user()` in `database/db.py`. Emails are stored lowercased, so login must lowercase the address it looks up.
- Step 3 (login and logout) is implemented: a signed-in request has `session["user_id"]` and `session["user_name"]`, and a successful sign-in, `/login` and `/register` redirect it to `/profile`. `app.secret_key` comes from the `SECRET_KEY` environment variable; without it a random key is generated, so every restart signs users out.
- Step 4 (profile page design) is implemented: `/profile` requires sign-in. Its styles are in `static/css/profile.css` (`profile-` prefix), and `profile.html` loads Lucide icons from unpkg, pinned to a version with an integrity hash.
- Step 5 (profile page backend) is implemented: `/profile` shows the signed-in user's own data through `database/queries.py`. The summary and category breakdown cover all expenses, the table shows the 10 newest, and category percentages are adjusted to sum to 100. A session whose user no longer exists is cleared and sent to `/login`.
- `/expenses/...` are placeholder routes returning a "coming in Step N" string.

### Templates and styling

- Every page extends `templates/base.html` (navbar, footer, `style.css`, `main.js`) through the `title`, `head`, `content` and `scripts` blocks.
- `static/css/style.css` holds the design tokens (`:root` variables for color, font and radius) and shared styles.
- `static/css/landing.css` is loaded only by `landing.html` through the `head` block. Its classes use the `home-` prefix (plus `video-modal-*`), and hero sizes are multiples of `--u`, one pixel of the design mockup. The features and CTA sections of the landing page are still styled in `style.css`, whose `.hero*` and `.mock-*` rules are no longer used by any template.
- Page-specific JavaScript is currently inline in the template's `scripts` block (see the video modal in `landing.html`); `static/js/main.js` is empty.
- Amounts are shown in rupees (₹).
- `privacy.html` describes the third-party services the site uses and carries a "Last updated" date; keep both accurate when adding external resources.

## Commit messages

History uses `area: short description`, for example `landing: add how-it-works video modal`.
