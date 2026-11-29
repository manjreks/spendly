# Spec: Profile Page Design

## Overview
Replace the `/profile` placeholder with a designed page where a signed-in user sees their account details, a spending summary, recent transactions and a breakdown by category. This step builds the interface only: the route passes hardcoded sample data to the template, and nothing is read from the database. Settling the layout and the shape of the data first means a later step can swap the sample values for real queries without redesigning the page. It is the first page that only signed-in users can open, and it builds on the sessions added in Step 3.

## Depends on
- Step 1: Database setup (the sample data mirrors the seeded demo user and expenses)
- Step 2: Registration (accounts that can sign in)
- Step 3: Login and Logout (`session["user_id"]`, `session["user_name"]`, signed-in navbar)

## Routes
No new URL paths. The existing placeholder route is implemented:

- `GET /profile` — show the profile page; redirect to `url_for("login")` if not signed in — logged-in

Signed-in users now land on the profile page, replacing the redirects to `/` from Step 3:

- `POST /login` — a successful sign-in redirects to `url_for("profile")`
- `GET /login`, `GET /register`, `POST /register` — redirect signed-in users to `url_for("profile")`

`/` still shows the landing page to everyone, and `/logout` still redirects to `/`.

### Sample data
The route passes these four variables to the template. Amounts are numbers, not formatted strings.

`user`

| Key | Value |
| --- | --- |
| `name` | `Demo User` |
| `email` | `demo@spendly.com` |
| `initials` | `DU` |
| `member_since` | `November 2026` |

`summary`

| Key | Value |
| --- | --- |
| `total_spent` | `5770.00` |
| `transaction_count` | `8` |
| `top_category` | `Shopping` |

`transactions` — a list of `date`, `description`, `category`, `amount`, newest first:

| date | description | category | amount |
| --- | --- | --- | --- |
| 2026-11-27 | Groceries | Food | 850.00 |
| 2026-11-23 | Gift | Other | 300.00 |
| 2026-11-19 | Clothes | Shopping | 1800.00 |
| 2026-11-15 | Movie ticket | Entertainment | 400.00 |
| 2026-11-11 | Pharmacy | Health | 600.00 |
| 2026-11-08 | Electricity bill | Bills | 1450.00 |
| 2026-11-05 | Metro recharge | Transport | 120.00 |
| 2026-11-02 | Lunch | Food | 250.00 |

`categories` — a list of `name`, `amount`, `percent` (share of the total, rounded), largest first:

| name | amount | percent |
| --- | --- | --- |
| Shopping | 1800.00 | 31 |
| Bills | 1450.00 | 25 |
| Food | 1100.00 | 19 |
| Health | 600.00 | 10 |
| Entertainment | 400.00 | 7 |
| Other | 300.00 | 5 |
| Transport | 120.00 | 2 |

## Database changes
No database changes. This step does not query the database, and `database/db.py` is not modified.

## Templates
- **Create:** `templates/profile.html`, with these sections:
  1. **Account header** — initials avatar, name, email and "Member since"
  2. **Summary** — three stat cards: total spent, number of transactions, top category
  3. **Recent transactions** — table with Date, Description, Category (as a badge) and Amount columns
  4. **Spending by category** — one row per category with its name, amount and a bar whose width is its `percent`
- **Modify:**
  - `templates/base.html` — the signed-in user's name in the navbar becomes a link to `url_for('profile')`, keeping the `nav-user` class
  - `templates/privacy.html` — state that the profile page loads icons from the unpkg CDN, which receives technical information such as the visitor's IP address; set "Last updated" to the date of the change

## Files to change
- `app.py` — implement `/profile`: redirect signed-out visitors, pass the sample data, render `profile.html`; move the route out of the placeholder section; redirect signed-in users to `/profile` from sign-in and registration
- `templates/base.html` — link the user's name to the profile page
- `templates/privacy.html` — icon CDN and date
- `static/css/style.css` — style the navbar name as a link and keep it visible below 600px; add any new color tokens to `:root`
- `CLAUDE.md` — update the "Step-by-step scaffold" notes: Step 4 is implemented with hardcoded data, and `/profile` is no longer a placeholder

## Files to create
- `templates/profile.html`
- `static/css/profile.css`

## New dependencies
No new pip packages. The profile page loads the Lucide icon library from the unpkg CDN.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Do not query the database or add functions to `database/db.py`
- Define the sample data in `app.py` and render it with Jinja loops; do not type the values into the template
- Put page styles in `static/css/profile.css`, loaded through the `head` block, with every class prefixed `profile-`
- Follow `.claude/skills/frontend-design/SKILL.md` for layout and spacing, but use the existing colors, fonts and radii in `style.css` instead of the skill's default palette and type
- New colors are allowed only as `:root` variables in `style.css`
- Show amounts with the rupee sign, thousands separators and two decimals (`₹5,770.00`), with `font-variant-numeric: tabular-nums`; right-align the amount column
- Load Lucide only on the profile page, through the `scripts` block, pinned to a specific version rather than `@latest`
- Icons are decorative: every card and section keeps a text label, so the page still makes sense if the CDN is unreachable
- No other external resources, no chart library and no inline `style` attributes except the bar width
- Do not implement profile editing, date filters, pagination or any expense route

## Definition of done
- [ ] `python app.py` starts without errors
- [ ] Visiting `/profile` while signed out redirects to `/login`
- [ ] Signing in lands on `/profile`
- [ ] Visiting `/login` or `/register` while signed in redirects to `/profile`
- [ ] Signed in as `demo@spendly.com` / `demo123`, `/profile` shows the account header, three stat cards, the transaction table and the category breakdown
- [ ] The header shows `DU`, `Demo User`, `demo@spendly.com` and `Member since November 2026`
- [ ] The cards show `₹5,770.00`, `8` and `Shopping`
- [ ] The table lists 8 transactions, newest first, each with a category badge and a right-aligned rupee amount
- [ ] The breakdown lists 7 categories, largest first, with visibly proportional bars
- [ ] Clicking the name in the navbar opens `/profile`
- [ ] At a window width below 768px the sections stack, and any table overflow scrolls inside the table area, not the whole page
- [ ] At a window width below 600px the name link and "Sign out" are both visible and usable
- [ ] Icons appear on the profile page, and the browser console shows no errors
- [ ] With the CDN blocked in dev tools, all text and figures are still readable
- [ ] `/privacy` mentions the icon CDN and shows the new "Last updated" date
- [ ] `/`, `/login`, `/register`, `/terms` and `/privacy` look and behave as before, apart from the navbar name link and the signed-in redirects
