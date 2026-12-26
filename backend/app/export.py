"""Export the linguistic corpus to interoperable open formats.

The dataset must be able to survive independent of this application.
Run: python -m app.export
Outputs to data/exports/: lexemes.csv, lexemes.json, dialects.json,
recordings.json (public only), linguistic_relations.json.
"""
import csv
import json
from pathlib import Path

from .config import settings
from .database import SessionLocal
from .models import Dialect, Lexeme, LinguisticRelation, Recording


def _jsonable(rows):
    out = []
    for r in rows:
        d = {c.name: getattr(r, c.name) for c in r.__table__.columns}
        out.append({k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in d.items()})
    return out


def main():
    out_dir = Path(settings.export_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    db = SessionLocal()
    try:
        lexemes = db.query(Lexeme).order_by(Lexeme.lemma).all()
        dialects = db.query(Dialect).order_by(Dialect.name).all()
        relations = db.query(LinguisticRelation).all()
        recordings = db.query(Recording).filter(Recording.access_level == "public").all()

        with open(out_dir / "lexemes.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "lemma", "transliteration", "dialect_id", "pos", "ipa",
                        "persian_gloss", "english_gloss", "etymology", "source", "verified"])
            for x in lexemes:
                w.writerow([x.id, x.lemma, x.transliteration, x.dialect_id,
                            x.pos.value if x.pos else None, x.ipa, x.persian_gloss,
                            x.english_gloss, x.etymology, x.source, x.verified])

        for name, rows in [
            ("lexemes.json", lexemes),
            ("dialects.json", dialects),
            ("linguistic_relations.json", relations),
            ("recordings_public.json", recordings),
        ]:
            (out_dir / name).write_text(
                json.dumps(_jsonable(rows), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        print(f"Exported corpus to {out_dir}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
