# AGENTS.md — Project guidance for AI agents and contributors

## What this project is

Preserve-ACH is an open-source digital infrastructure for preserving,
documenting, learning, and revitalizing the Achomi (Larestani) language.
It is not "just an app" — the linguistic corpus is the product. Treat data
integrity, dialect fidelity, and community governance as first-class concerns.

## Hard rules

- **Never fabricate linguistic data.** Do not invent Achomi words, translations,
  IPA, etymologies, or dialect forms. Seed data must come from documented
  sources or be marked `unverified`. AI-generated content must be flagged.
- **Dialect equality.** Achomi varieties (Evazi, Gerashi, Lari, Khonji,
  Bastaki, Bikha, …) are first-class. Never collapse dialects into a single
  "standard" form; preserve per-dialect forms side by side.
- **Consent and rights.** Recordings and documents require consent metadata.
  Nothing sensitive is public by default; access is controlled by permission
  flags on each resource.
- **No commits/pushes unless the user explicitly asks.** Do not add
  attribution trailers or "Generated with" footers to commits.
- **License:** code is MIT; linguistic datasets carry their own community-
  approved licenses — keep them separate.

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy 2.x, Alembic, PostgreSQL, Pydantic v2.
- Frontend: Next.js (App Router), TypeScript, Tailwind CSS.
- Data interchange: CSV, JSON, WAV, XML (TEI-inspired linguistic annotation).

## Commands

- Backend dev: `cd backend && uvicorn app.main:app --reload`
- Migrations: `alembic upgrade head` (canonical schema; `create_all` in main.py is a dev fallback only)
- Seed: `python -m app.seed`
- Export corpus: `python -m app.export`
- Import prepared dataset: `python -m app.import_dataset ../data/imports/<file>.json [--verify]`
- Rebuild datasets from sources: `python tools/convert_nakle.py`, `python tools/scrape_larestanica.py`, `python tools/scrape_larestanica_full.py`, `python tools/convert_web_lexemes.py`
- Library/scriptbank ingestion: `python tools/ingest_web_docs.py`, `python tools/ingest_scriptbank.py`, `python tools/seed_larilanguage.py`
- Tests: `pytest tests/` (uses `test_api.db`, `REVIEWER_API_KEYS=test-bootstrap-key`)
- Reviewer accounts: bootstrap via `REVIEWER_API_KEYS` env → `POST /api/reviewers`; reviewers then use their own `X-API-Key` token
- Reviewer actions (approve contributions, verified imports, audio upload) require `X-API-Key` matching `REVIEWER_API_KEYS`
- Frontend dev: `cd frontend && npm run dev`
- Typecheck: `cd frontend && npx tsc --noEmit`

## Schema conventions

- Every lexical item is per-dialect: `(lemma, dialect)` is the natural key.
- Every linguistic claim should carry `source` and `verified` fields.
- Audio/video resources always carry `consent_status` and `access_level`.
