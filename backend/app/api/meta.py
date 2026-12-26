import csv
import io
import json

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse, Response
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Dialect, Lexeme, Recording

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    return {
        "dialects": db.query(Dialect).count(),
        "lexemes": db.query(Lexeme).count(),
        "verified_lexemes": db.query(Lexeme).filter(Lexeme.verified.is_(True)).count(),
        "recordings": db.query(Recording).count(),
        "public_recordings": db.query(Recording).filter(Recording.access_level == "public").count(),
        "lexemes_per_dialect": dict(
            db.query(Lexeme.dialect_id, func.count(Lexeme.id)).group_by(Lexeme.dialect_id).all()
        ),
    }


@router.get("/search")
def global_search(q: str = Query(min_length=1), limit: int = Query(20, le=100), db: Session = Depends(get_db)):
    like = f"%{q}%"
    words = db.query(Lexeme).filter(or_(
        Lexeme.lemma.ilike(like), Lexeme.transliteration.ilike(like),
        Lexeme.persian_gloss.ilike(like), Lexeme.english_gloss.ilike(like),
    )).limit(limit).all()
    recordings = db.query(Recording).filter(or_(
        Recording.title.ilike(like), Recording.transcript_achomi.ilike(like),
    )).limit(limit).all()
    return {"words": words, "recordings": recordings}


@router.get("/export/lexemes.csv")
def export_csv(db: Session = Depends(get_db)):
    rows = db.query(Lexeme).order_by(Lexeme.lemma).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "id", "lemma", "transliteration", "dialect_id", "pos", "ipa",
        "persian_gloss", "english_gloss", "etymology", "source", "verified",
    ])
    for w in rows:
        writer.writerow([
            w.id, w.lemma, w.transliteration, w.dialect_id, w.pos.value if w.pos else None,
            w.ipa, w.persian_gloss, w.english_gloss, w.etymology, w.source, w.verified,
        ])
    return Response(buf.getvalue(), media_type="text/csv")


@router.get("/export/lexemes.json")
def export_json(db: Session = Depends(get_db)):
    rows = db.query(Lexeme).order_by(Lexeme.lemma).all()
    return PlainTextResponse(
        json.dumps([w.__dict__ for w in rows], default=str, ensure_ascii=False, indent=2),
        media_type="application/json",
    )
