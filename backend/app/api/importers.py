"""Bulk import of documented lexical data.

Accepts CSV or JSON uploads of lexeme rows. Every row MUST carry `source`
(documentation provenance) — rows without it are rejected. `verified` defaults
to false and is only honored when the caller presents a valid reviewer API key
(`X-API-Key` header matching REVIEWER_API_KEYS).

CSV columns: lemma,dialect_id,transliteration,pos,ipa,persian_gloss,english_gloss,etymology,source,verified
(`dialect` name may be used instead of dialect_id)

JSON: {"rows": [ {same fields} ]}  or  [ {...}, ... ]
"""
import csv
import io
import json

from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Dialect, Lexeme, PartOfSpeech

router = APIRouter(prefix="/api/import", tags=["import"])


def _coerce_pos(value: str | None) -> PartOfSpeech | None:
    if not value:
        return None
    try:
        return PartOfSpeech(value.strip().lower())
    except ValueError:
        return PartOfSpeech.other


def _row_to_lexeme(row: dict, dialects_by_name: dict[str, int], can_verify: bool) -> tuple[Lexeme | None, str | None]:
    lemma = (row.get("lemma") or "").strip()
    if not lemma:
        return None, "missing lemma"
    dialect_ref = row.get("dialect_id") or row.get("dialect")
    if not dialect_ref:
        return None, "missing dialect"
    dialect_id = int(dialect_ref) if str(dialect_ref).isdigit() else dialects_by_name.get(str(dialect_ref).strip().lower())
    if dialect_id is None:
        return None, f"unknown dialect '{dialect_ref}'"
    if not (row.get("source") or "").strip():
        return None, "missing source (provenance is required)"

    return Lexeme(
        lemma=lemma,
        dialect_id=dialect_id,
        transliteration=(row.get("transliteration") or "").strip() or None,
        pos=_coerce_pos(row.get("pos")),
        ipa=(row.get("ipa") or "").strip() or None,
        persian_gloss=(row.get("persian_gloss") or "").strip() or None,
        english_gloss=(row.get("english_gloss") or "").strip() or None,
        etymology=(row.get("etymology") or "").strip() or None,
        source=(row.get("source") or "").strip(),
        verified=bool(row.get("verified")) and can_verify,
    ), None


@router.post("/lexemes")
async def import_lexemes(
    file: UploadFile,
    x_api_key: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    filename = (file.filename or "").lower()
    raw = await file.read()

    rows: list[dict] = []
    if filename.endswith(".csv"):
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        rows = [dict(r) for r in reader]
    elif filename.endswith(".json"):
        data = json.loads(raw.decode("utf-8"))
        rows = data["rows"] if isinstance(data, dict) and "rows" in data else data
        if not isinstance(rows, list):
            raise HTTPException(400, "JSON must be a list or {'rows': [...]}")
    else:
        raise HTTPException(400, "Upload a .csv or .json file")

    reviewer_keys = [k.strip() for k in settings.reviewer_api_keys.split(",") if k.strip()]
    can_verify = bool(x_api_key) and x_api_key in reviewer_keys

    dialects_by_name = {d.name.lower(): d.id for d in db.query(Dialect).all()}

    created = updated = skipped = 0
    errors: list[str] = []
    for i, row in enumerate(rows, start=2 if filename.endswith(".csv") else 1):
        lexeme, err = _row_to_lexeme(row, dialects_by_name, can_verify)
        if err:
            errors.append(f"row {i}: {err}")
            skipped += 1
            continue
        existing = (
            db.query(Lexeme)
            .filter(Lexeme.lemma == lexeme.lemma, Lexeme.dialect_id == lexeme.dialect_id)
            .first()
        )
        if existing:
            for f in ("transliteration", "pos", "ipa", "persian_gloss", "english_gloss",
                      "etymology", "source", "verified"):
                setattr(existing, f, getattr(lexeme, f))
            updated += 1
        else:
            db.add(lexeme)
            created += 1
    db.commit()
    return {"created": created, "updated": updated, "skipped": skipped, "errors": errors[:50]}
