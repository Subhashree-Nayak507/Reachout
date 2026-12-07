# Reachout

A cold-email tool for reaching founders of Indian startups. Add your CV, get a ranked list of founders with the
reason each one fits, read their background, edit a short email, send a test to yourself, and track what happens next.

No API keys. Free and open-source tools only. It never emails a founder: test sends go to your own address.

## Run it locally

You need Python 3.10+ and Node 18+.

```bash
cd backend
pip install -r requirements.txt
cd ../frontend
npm install
npm run build
cd ../backend
uvicorn main:app --reload
```

Open http://localhost:8000 and upload a CV (or type a few lines).

For frontend work run `npm run dev` inside `frontend/` (port 5173). It proxies `/api` to port 8000.

### Test sends (optional)

Without setup, a test send saves a `.eml` file in `backend/storage/outbox/`. To get a real test email in your inbox,
copy `backend/.env.example` to `backend/.env` and fill in `SELF_EMAIL` and your SMTP details (a Gmail app password works).
The recipient is always `SELF_EMAIL` (set it in `.env`; it defaults to the address in `config.py`). `.env` is git-ignored.

## How it is built

```text
backend/                 FastAPI, SQLite, scikit-learn
  main.py                app, session cookie, static frontend
  config.py              paths and settings
  database.py             SQLite schema (outreach, events)
  schemas.py              request bodies
  models/                data access: startup, profile (one file per session), outreach
  controllers/            API routes: profile, matches, outreach
  services/               logic: cv_parser, matcher, drafter, verifier, mailer, vocabulary
  data/startups.json     the database: 30 startups, 56 founders
  scripts/check_emails.py  runs the email check on the whole database
  tests/test_flow.py     end-to-end tests
frontend/                React + Vite
  src/pages              Profile, Matches, Person, Tracker
  src/components         Sidebar, Score, Chip, StatusBadge
```

Each browser gets its own session cookie, so on a hosted copy two visitors never see each other's CV or outreach.

## How it works

1. **Background.** The CV is read with pypdf. Education, experience, projects (with stack and a measured result) and
   skills are found with section headings, a fixed vocabulary and a few patterns.
2. **People.** Each founder is scored out of 100: shared tags with the startup (a tag from your own summary counts double),
   TF-IDF similarity between your profile and what the startup does, a bonus when one project covers two or more of the
   startup's tags, and a small bonus for a CTO, who usually hires engineers. The reason shown names the project and the
   skills behind the score.
3. **Email.** The draft is built from facts in your CV and the startup record only. A line about the founder appears only
   where a verifiable fact is stored. An optional local Ollama model can tighten the wording (`OLLAMA_URL`).
4. **Tracker.** Statuses: drafted, test sent, replied, meeting, no response, rejected. Every change is logged.

## Founder emails

See `services/verifier.py`. For each founder the tool builds four likely patterns (`first@`, `first.last@`, `firstlast@`,
`flast@`), looks up the domain's MX record, and (only with `VERIFY_SMTP=1`) asks the mail server whether it would accept
each address. A random junk address is tried on the same domain, so catch-all domains are flagged as unreliable.
Nothing is ever sent. SMTP probing needs outbound port 25, which many home and cloud networks block.

To run it on the whole database and get a summary:

```bash
cd backend
python scripts/check_emails.py
VERIFY_SMTP=1 python scripts/check_emails.py --limit 20
```

## About the data

The 30 startups and 56 founders in `backend/data/startups.json` are a hand-compiled starting sample from public
sources, not a verified dataset. Check a record against the company's own website or LinkedIn before using it
for real outreach.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest -q
```
