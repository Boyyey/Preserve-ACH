"""Load a prepared import JSON file ({"rows": [...]}) into the corpus.

Same rules as /api/import/lexemes: every row needs lemma + dialect + source;
verified stays false unless --verify is passed (reviewer use only).

Usage: python -m app.import_dataset ../data/imports/nakle_lexemes.json [--verify]
"""
import argparse
import json
import sys
from pathlib import Path

from .database import SessionLocal
from .models import Dialect, Lexeme, PartOfSpeech


def coerce_pos(value):
    if not value:
        return None
    try:
        return PartOfSpeech(str(value).strip().lower())
    except ValueError:
        return PartOfSpeech.other


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", help="Path to import JSON ({'rows': [...]})")
    parser.add_argument("--verify", action="store_true", help="Mark imported rows verified (reviewer only)")
    args = parser.parse_args()

    data = json.loads(Path(args.path).read_text(encoding="utf-8"))
    rows = data["rows"] if isinstance(data, dict) and "rows" in data else data
    if not isinstance(rows, list):
        print("Expected a list or {'rows': [...]}", file=sys.stderr)
        return 1

    db = SessionLocal()
    try:
        dialects_by_name = {d.name.lower(): d.id for d in db.query(Dialect).all()}
        created = updated = skipped = 0
        errors = []
        for i, row in enumerate(rows, start=1):
            lemma = (row.get("lemma") or "").strip()
            dialect_ref = row.get("dialect_id") or row.get("dialect")
            if not lemma or not dialect_ref or not (row.get("source") or "").strip():
                errors.append(f"row {i}: missing lemma/dialect/source")
                skipped += 1
                continue
            dialect_id = int(dialect_ref) if str(dialect_ref).isdigit() else dialects_by_name.get(str(dialect_ref).strip().lower())
            if dialect_id is None:
                errors.append(f"row {i}: unknown dialect '{dialect_ref}'")
                skipped += 1
                continue

            fields = dict(
                transliteration=(row.get("transliteration") or "").strip() or None,
                pos=coerce_pos(row.get("pos")),
                ipa=(row.get("ipa") or "").strip() or None,
                persian_gloss=(row.get("persian_gloss") or "").strip() or None,
                english_gloss=(row.get("english_gloss") or "").strip() or None,
                etymology=(row.get("etymology") or "").strip() or None,
                source=(row.get("source") or "").strip(),
                verified=bool(row.get("verified")) or args.verify,
            )
            existing = db.query(Lexeme).filter(Lexeme.lemma == lemma, Lexeme.dialect_id == dialect_id).first()
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
                updated += 1
            else:
                db.add(Lexeme(lemma=lemma, dialect_id=dialect_id, **fields))
                created += 1
        db.commit()
        print(f"created={created} updated={updated} skipped={skipped} errors={len(errors)}")
        for e in errors[:20]:
            print(" ", e)
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
