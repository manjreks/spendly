# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```powershell
.venv\Scripts\Activate.ps1          # Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
python app.py                       # dev server with debug on, http://localhost:5001
python -m pytest                    # all tests
python -m pytest tests/test_auth.py::test_name   # single test (example path)
```

There are no tests, `conftest.py`, linter or build step yet. `pytest` and `pytest-flask` are installed from `requirements.txt`; `pytest-flask` needs an `app` fixture, which has to be written along with the first tests. Use `python -m pytest` rather than bare `pytest` so the project root is on `sys.path` and `app` is importable.

## Architecture

Spendly is a server-rendered Flask expense tracker using Jinja templates, plain CSS and vanilla JS, with SQLite as the intended database. All routes live in `app.py`; there are no blueprints or app factory.

### Step-by-step scaffold

The project is a teaching scaffold that students fill in one numbered step at a time, so much of it is deliberately unimplemented. Implement a step only when asked.

- `database/db.py` is only a comment describing Step 1: `get_db()` (SQLite connection with `row_factory` and foreign keys enabled), `init_db()` (`CREATE TABLE IF NOT EXISTS`) and `seed_db()` (development sample data). `expense_tracker.db` is the gitignored database filename.
- `/logout`, `/profile` and `/expenses/...` are placeholder routes returning a "coming in Step N" string.
- `login.html` and `register.html` POST to `/login` and `/register` and render an `error` variable, but those routes accept only GET, so submitting either form currently returns 405.

### Templates and styling

- Every page extends `templates/base.html` (navbar, footer, `style.css`, `main.js`) through the `title`, `head`, `content` and `scripts` blocks.
- `static/css/style.css` holds the design tokens (`:root` variables for color, font and radius) and shared styles.
- `static/css/landing.css` is loaded only by `landing.html` through the `head` block. Its classes use the `home-` prefix (plus `video-modal-*`), and hero sizes are multiples of `--u`, one pixel of the design mockup. The features and CTA sections of the landing page are still styled in `style.css`, whose `.hero*` and `.mock-*` rules are no longer used by any template.
- Page-specific JavaScript is currently inline in the template's `scripts` block (see the video modal in `landing.html`); `static/js/main.js` is empty.
- Amounts are shown in rupees (₹).
- `privacy.html` describes the third-party services the site uses and carries a "Last updated" date; keep both accurate when adding external resources.

## Commit messages

History uses `area: short description`, for example `landing: add how-it-works video modal`.
