# Spec: Registration

## Overview
Make the existing sign-up form work so that a visitor can create a Spendly account. `register.html` already POSTs `name`, `email` and `password` to `/register`, but the route accepts only GET, so submitting it returns 405. This step validates the submitted values, stores a new user with a hashed password in the `users` table from Step 1, and sends the visitor to the sign-in page. It is the first step that writes user input to the database, and it provides the accounts that sign-in and every later logged-in feature depend on. It does not sign the user in: sessions, `SECRET_KEY` and `POST /login` are out of scope.

## Depends on
- Step 1: Database setup (`users` table, `get_db()`, `init_db()`)

## Routes
No new URL paths. One existing route gains a method:

- `GET /register` — show the registration form (unchanged) — public
- `POST /register` — validate the form, create the user, redirect to `/login` — public

`POST /register` behaviour:

| Case | Response | Error message |
| --- | --- | --- |
| Valid input | 302 redirect to `url_for("login")` | none |
| Any field missing or empty (name and email also if only whitespace) | 400, form re-rendered | `All fields are required.` |
| Email not in `local@domain` form | 400, form re-rendered | `Enter a valid email address.` |
| Password shorter than 8 characters | 400, form re-rendered | `Password must be at least 8 characters.` |
| Email already registered | 400, form re-rendered | `An account with that email already exists.` |

Checks run in the order listed, and only the first failure is shown.

## Database changes
No database changes. The `users` table in `database/db.py` already has `name`, `email` (`UNIQUE NOT NULL`), `password_hash` and `created_at`.

Add one function to `database/db.py`:

- `create_user(name, email, password)` — hashes the password, inserts the row in a transaction, returns the new user's `id`, and closes the connection. It lets `sqlite3.IntegrityError` propagate when the email is already taken.

## Templates
- **Create:** none
- **Modify:** `templates/register.html` — refill the `name` and `email` inputs with the submitted values when the form is re-rendered with an error. The password input is never refilled. The existing `error` block stays as it is.

## Files to change
- `app.py` — accept GET and POST on `/register`; add validation and the redirect; import `request`, `redirect`, `url_for`, `sqlite3` and `create_user`
- `database/db.py` — add `create_user()`
- `templates/register.html` — preserve `name` and `email` after an error
- `CLAUDE.md` — update the "Step-by-step scaffold" notes: Step 2 is implemented, and only `/login` still returns 405 on submit

## Files to create
None.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- SQL stays in `database/db.py`; the route calls `create_user()`
- Validate on the server; the HTML `required` and `type="email"` attributes are not enough
- Read form values with `request.form.get(..., "")` so a missing field produces the error message above
- Strip surrounding whitespace from `name` and `email`, and lowercase `email` before saving, so that differently cased copies of one address cannot both register
- Do not strip or otherwise alter the password
- Detect a duplicate email by catching `sqlite3.IntegrityError`, not by a separate lookup before the insert
- Never log the password, send it back to the template or store it in plain text
- Rely on Jinja autoescaping for refilled values; do not use the `safe` filter
- Do not implement login, logout, sessions or flash messages

## Definition of done
- [ ] `python app.py` starts without errors and `http://localhost:5001/register` shows the form
- [ ] Submitting a new name, email and 8+ character password lands on `/login` with no error
- [ ] The new row in `users` has a `password_hash` that is not the plain password, and `created_at` is set
- [ ] Registering `demo@spendly.com` shows `An account with that email already exists.` and adds no row
- [ ] Registering `  DEMO@Spendly.com  ` is rejected as the same duplicate
- [ ] A 7-character password shows `Password must be at least 8 characters.` and adds no row
- [ ] A name made only of spaces shows `All fields are required.`
- [ ] A POST with a missing field, sent outside the browser, returns 400 with the form, not a server error
- [ ] A POST with email `abc`, sent outside the browser, shows `Enter a valid email address.`
- [ ] After any error, name and email are still filled in and the password field is empty
- [ ] `GET /login`, `/`, `/terms` and `/privacy` still load as before
