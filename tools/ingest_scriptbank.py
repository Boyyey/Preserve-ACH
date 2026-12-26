#!/usr/bin/env python3
"""Ingest the nakle-achomi curated scriptbank into Academy exercises.

Source: data/sources/nakle_achomi/south_culture_v1.tsv — 150 Persian→Achomi
translation items with English help text, curated for the Achomi (Lari)
speech-corpus project. Each row becomes a fill_blank exercise under a
dedicated lesson; unverified pending community review.

The talk/village prompt banks (south_everyday_talk_v1.tsv,
south_village_daily_v1.tsv) contain Persian/English prompts WITHOUT Achomi
answers — they are future exercise prompts awaiting community translation,
so they are not imported as exercises.

Run from backend/:  .venv/Scripts/python ../tools/ingest_scriptbank.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import SessionLocal  # noqa: E402
from app.models import Dialect, Exercise, Lesson  # noqa: E402

TSV = Path(__file__).resolve().parent.parent / "data" / "sources" / "nakle_achomi" / "south_culture_v1.tsv"
LESSON_TITLE = "Achomi in Daily Life — translation practice (scriptbank pilot)"


def main() -> int:
    db = SessionLocal()
    try:
        dialect = db.query(Dialect).filter(Dialect.name == "Lari").first()
        lesson = db.query(Lesson).filter(Lesson.title == LESSON_TITLE).first()
        if lesson is None:
            lesson = Lesson(
                title=LESSON_TITLE,
                level="elementary",
                order_index=10,
                summary=("150 Persian→Achomi translation items curated by the "
                         "nakle-achomi speech-corpus project (culture/village "
                         "themes). Answers are community-curated, pending review."),
                body_markdown=(
                    "# Achomi in Daily Life\n\n"
                    "Translation practice drawn from the nakle-achomi "
                    "scriptbank (`south_culture_v1`): everyday Achomi sentences "
                    "about village and cultural life, with Persian prompts and "
                    "English help text.\n\n"
                    "*Source: nakle-achomi project, culture selection v1 — "
                    "community curated, unverified.*"
                ),
                dialect_id=dialect.id if dialect else None,
                published=True,
            )
            db.add(lesson)
            db.flush()

        existing = db.query(Exercise).filter(Exercise.lesson_id == lesson.id).count()
        if existing:
            print(f"Lesson already has {existing} exercises — skipping")
            return 0

        with TSV.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        n = 0
        for i, r in enumerate(rows):
            achomi = (r.get("target_achomi") or "").strip()
            if not achomi:
                continue
            fa = (r.get("persian_text") or "").strip()
            en = (r.get("english_text") or "").strip()
            db.add(Exercise(
                lesson_id=lesson.id,
                kind="fill_blank",
                question=f"{fa}\n\n_{en}_" if en else fa,
                answer=achomi,
                order_index=i,
            ))
            n += 1
        db.commit()
        print(f"Created lesson #{lesson.id} with {n} exercises")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
