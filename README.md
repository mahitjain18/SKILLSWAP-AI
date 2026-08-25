# SkillSwap AI

"Find the Right Person. Build the Right Team. Learn Together."

A working web app: profiles, natural-language "Discover" search, explainable
compatibility scoring, team builder with skill-gap analysis, and a mutual
SkillSwap matcher — built with Flask + SQLite, no external services required.

## 1. Setup

```bash
# from inside the skillswap-ai folder
python -m venv venv

# activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

## 2. Run it

```bash
python app.py
```

This automatically creates `database.db` (SQLite) with all tables on first run.
Open **http://127.0.0.1:5000** in your browser.

## 3. Load demo data (recommended before a demo)

In a second terminal (with the venv activated):

```bash
python seed_demo_data.py
```

This creates 5 sample users with realistic skills, so Discover / Match
Results / Team Analysis / SkillSwap all have real data to show off.
All demo accounts use the password `password123` — e.g. log in as
`ananya@example.com` / `password123`.

## 4. Demo flow to show judges

1. Register a new account (or log in as a demo user).
2. Go to **Profile → Edit Profile** and add some skills (comma-separated).
3. Go to **Discover**, type something like:
   *"I need someone who knows frontend and can help with my AI project."*
4. Click **Find Matches** → see ranked people with compatibility % and
   explained reasons.
5. Go to **Teams**, create a team, type project requirements mentioning
   skills (e.g. "We need Python, Frontend, UI/UX").
6. See the **Team Analysis** page: covered vs. missing skills, and
   recommended people to fill the gaps.
7. Go to **SkillSwap** to see mutual teach/learn matches.

## Project structure

```
app.py                 Main Flask app + dashboard/landing routes
config.py               Secret key + database path
seed_demo_data.py       Optional: populate sample users for demos

models/
  db.py                 SQLite connection + query/execute helpers
  schema.sql             Table definitions

logic/
  nlp_parser.py          Rule-based natural-language -> skills extraction
  skill_normalizer.py    "ReactJS"/"React.js" -> "React" etc.
  matching.py             Compatibility scoring, team gap analysis, SkillSwap matching

routes/
  auth_routes.py          Register / Login / Logout
  profile_routes.py       View / edit profile
  discover_routes.py      Discover + Match Results
  team_routes.py           Team Builder + Team Analysis
  skillswap_routes.py     SkillSwap page
  helpers.py               current_user() + @login_required decorator

templates/               All HTML pages (Jinja2, extend base.html)
static/css/style.css      All styling
static/js/main.js         Small progressive-enhancement touches
```

## How the "AI" works (kept simple on purpose)

`logic/nlp_parser.py` scans free text for a list of known skill keywords
(regex word-boundary matching) and simple phrases like "one year" or
"beginner" to guess experience level. No ML model, no API key, no cost —
which means it's 100% explainable to judges and works completely offline.
If you want to upgrade it later, replace the body of `parse_request()`
with a call to an LLM API; nothing else in the app needs to change.

## Common errors & fixes

- **`ModuleNotFoundError: No module named 'flask'`** — you forgot to
  activate the virtual environment, or run `pip install -r requirements.txt`.
- **`sqlite3.OperationalError: no such table`** — delete `database.db` and
  restart `python app.py` (it recreates tables automatically via `init_db()`).
- **Port already in use** — another process is using port 5000; stop it,
  or run `app.run(debug=True, port=5001)` in `app.py`.
- **Changes to a template not showing up** — make sure Flask is running
  with `debug=True` (already set in `app.py`), then hard-refresh the browser.

## GitHub workflow for a 4-person team

1. One person creates the repo and pushes this initial code to `main`.
2. Everyone else: `git clone <repo-url>`.
3. For each feature, create a branch: `git checkout -b your-name-feature`.
4. Commit often with clear messages: `git commit -m "Add team analysis page"`.
5. Push your branch: `git push origin your-name-feature`, then open a Pull
   Request into `main`. Get a quick look from one teammate before merging.
6. Before you start work each session: `git checkout main && git pull`,
   then branch again from the latest code.
7. Because each person mostly owns different folders (routes vs. templates
   vs. logic vs. models), merge conflicts should be rare — if one happens,
   whoever's branch is merging second resolves it locally before pushing.
