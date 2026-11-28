# Spec: Login and Logout

## Overview
Let a registered user sign in to Spendly and sign out again. `login.html` already POSTs `email` and `password` to `/login`, but the route accepts only GET, so submitting it returns 405, and `/logout` is a placeholder string. This step checks the submitted credentials against the `users` table, remembers the signed-in user in Flask's signed session cookie, clears that session on logout, and makes the navbar reflect whether someone is signed in. It builds on the accounts created in Step 2 and provides the identity that the profile page and every expense feature depend on.

## Depends on
- Step 1: Database setup (`users` table, `get_db()`, `init_db()`, `seed_db()`)
- Step 2: Registration (`create_user()`, lowercased emails, hashed passwords)

## Routes
No new URL paths. Two existing routes change, and `/register` gains a signed-in redirect:

- `GET /login` — show the sign-in form; redirect to `/` if already signed in — public
- `POST /login` — check the credentials, start a session, redirect to `/` — public
- `GET /logout` — clear the session, redirect to `/` — public (harmless when not signed in)
- `GET /register`, `POST /register` — unchanged for visitors; redirect to `/` if already signed in, without creating a user — public

All redirects use `url_for("landing")`. Step 4 may change where a successful sign-in lands.

`POST /login` behaviour:

| Case | Response | Error message |
| --- | --- | --- |
| Correct email and password | 302 redirect to `url_for("landing")`, session set | none |
| Email or password missing or empty (email also if only whitespace) | 400, form re-rendered | `All fields are required.` |
| Email not registered | 401, form re-rendered | `Invalid email or password.` |
| Wrong password | 401, form re-rendered | `Invalid email or password.` |

An unknown email and a wrong password must produce the same message and status.

## Database changes
No database changes. The `users` table in `database/db.py` already has `id`, `name`, `email` and `password_hash`.

Add one function to `database/db.py`:

- `get_user_by_email(email)` — returns the matching row (`id`, `name`, `email`, `password_hash`) or `None`, and closes the connection.

## Session
- `app.secret_key` comes from the `SECRET_KEY` environment variable. If it is unset or empty, generate a random key with `secrets.token_hex(32)` at startup. With a generated key, every restart (including a debug reload) signs users out; this is acceptable for development.
- A successful sign-in clears the session, then stores `user_id` and `user_name`. Nothing else goes in the session.
- Set `SESSION_COOKIE_SAMESITE` to `"Lax"`. Keep Flask's default `HttpOnly` setting.
- The cookie is not permanent: no "remember me" option.

## Templates
- **Create:** none
- **Modify:**
  - `templates/base.html` — when `session.user_id` is set, the navbar shows the user's name and a "Sign out" link to `url_for('logout')` in place of "Sign in" and "Get started". The "Sign out" link uses the `nav-cta` class so it stays visible below 600px, where other nav links are hidden.
  - `templates/login.html` — post to `url_for('login')` and refill the `email` input after an error. The password input is never refilled. The existing `error` block stays as it is.
  - `templates/privacy.html` — state that signing in sets a cookie which keeps the user signed in and holds their account ID and name; set "Last updated" to the date of the change.

## Files to change
- `app.py` — secret key and cookie setting; accept GET and POST on `/login`; verify with `check_password_hash`; implement `/logout`; redirect signed-in users away from `/login` and `/register`; import `os`, `secrets`, `session`, `check_password_hash` and `get_user_by_email`
- `database/db.py` — add `get_user_by_email()`
- `templates/base.html` — signed-in navbar state
- `templates/login.html` — form action and preserved email
- `templates/privacy.html` — sign-in cookie and date
- `static/css/style.css` — style for the user's name in the navbar; hide it below 600px
- `CLAUDE.md` — update the "Step-by-step scaffold" notes: Step 3 is implemented, `/logout` is no longer a placeholder, remove the note that `/login` returns 405, and mention `SECRET_KEY`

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
- SQL stays in `database/db.py`; the route calls `get_user_by_email()`
- Verify passwords with `werkzeug.security.check_password_hash`; never compare hashes or plain text directly
- Strip surrounding whitespace from `email` and lowercase it before the lookup
- Do not strip or otherwise alter the password
- Do not apply the registration length or email format checks at sign-in: the seeded `demo123` password is shorter than 8 characters and must work
- Read form values with `request.form.get(..., "")` so a missing field produces the error message above
- Never hardcode a secret key in the source
- Never log the password, send it back to the template or put it or its hash in the session
- Use Flask's built-in `session`; do not add Flask-Login or another extension
- Do not implement flash messages, a login-required decorator, the profile page or any expense route

## Definition of done
- [ ] `python app.py` starts without errors, with and without `SECRET_KEY` set
- [ ] Signing in as `demo@spendly.com` / `demo123` lands on `/` and the navbar shows `Demo User` and "Sign out"
- [ ] Signing in as `  DEMO@Spendly.com  ` with the same password also works
- [ ] A newly registered account can sign in with its password
- [ ] A wrong password shows `Invalid email or password.`, returns 401 and leaves the navbar signed out
- [ ] An unregistered email shows the same message and status
- [ ] After a failed attempt the email is still filled in and the password field is empty
- [ ] A POST with a missing field, sent outside the browser, returns 400 with `All fields are required.`, not a server error
- [ ] The signed-in navbar persists across `/`, `/terms` and `/privacy`
- [ ] Visiting `/login` or `/register` while signed in redirects to `/`
- [ ] "Sign out" lands on `/` with "Sign in" and "Get started" back in the navbar
- [ ] Visiting `/logout` while signed out redirects to `/` without an error
- [ ] At a window width below 600px, a signed-in user can still see and use "Sign out"
- [ ] In browser dev tools the session cookie is `HttpOnly` with `SameSite=Lax`
- [ ] Editing the session cookie's value signs the user out instead of causing an error
- [ ] `/privacy` mentions the sign-in cookie and shows the new "Last updated" date
