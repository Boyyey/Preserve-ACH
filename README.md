# Preserve-ACH — Achomi Digital Civilization
![Achomi](assets/image.png)

An open-source digital infrastructure for the preservation, documentation,
learning, and revitalization of the Achomi (Larestani) language and its culture.

**Mission:** Make Achomi fully documentable, learnable, digitally usable, and
accessible to future generations. Document · Preserve · Learn · Revitalize.

## Repository layout

```
backend/    FastAPI + SQLAlchemy + PostgreSQL — the linguistic corpus API
frontend/   Next.js + TypeScript + Tailwind — the public platform
data/       Interoperable exports (CSV/JSON/WAV/XML) of the linguistic dataset
docker-compose.yml   Local/dev deployment of the full stack
```

## Quick start (development, no Docker needed)

SQLite works out of the box — no database server required.

```bash
# Backend
cd backend
python -m venv .venv && .venv\Scripts\activate   # Windows (use .venv/bin/activate on macOS/Linux)
pip install -r requirements-dev.txt
cp .env.example .env                             # DATABASE_URL=sqlite:///./achomi.db
alembic upgrade head
python -m app.seed                               # dialects, 41 community sites, welcome lesson
python -m app.import_dataset ../data/imports/nakle_lexemes.json      # ~1,500 entries
python -m app.import_dataset ../data/imports/larestanica_lexemes.json # ~485 Lari entries
cd .. && backend\.venv\Scripts\python tools\ingest_web_docs.py      # library docs (ibna, gapolap, wikipedia)

# Then every day, just run:
start-dev.bat        # opens backend + frontend in two separate consoles
```

Or individually: `start-backend.bat` (http://localhost:8000) and
`start-frontend.bat` (http://localhost:3000).

API docs: http://localhost:8000/docs

### With Docker/Postgres (production-like)

```bash
docker compose up postgres          # or full stack: docker compose up
cd backend && alembic upgrade head && python -m app.seed
# set DATABASE_URL=postgresql+psycopg://achomi:achomi@localhost:5432/achomi in backend/.env
```

## Tests

```bash
cd backend && pytest tests/ -q      # 11 tests covering auth, import, review, consent
```

The site is bilingual: a **EN | فارسی** toggle in the header switches the UI
between English and Persian (RTL). The preference is stored in a cookie.

## Architecture

One integrated platform sharing a single linguistic corpus. The corpus is the
source of truth; the website, mobile apps, and developer API are all consumers
of it. All linguistic data is exportable in open formats (CSV, JSON, WAV,
XML-based annotation) so the data survives independent of this codebase.

See `AGENTS.md` for contributor and agent guidance.

## About the language

Achomi, also known as Lari, Larestani, and Khodmuni, is a
Southwestern Iranian language descended from Middle Persian, spoken across
southern Fars and western Hormozgan — and by diaspora communities in the
Gulf. It is not one uniform language: Evazi, Gerashi, Lari, Khonji, Bastaki,
Bikha and other varieties are all preserved here as equals.

![Achomi language genealogy](assets/Achomi_language_genealogy.png)

*Genealogy of the Achomi language* — `assets/Achomi_language_genealogy.png`

![Achomi](assets/image.png)
