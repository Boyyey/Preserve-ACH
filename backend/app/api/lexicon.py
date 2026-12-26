import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Query, UploadFile
from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from ..auth import require_reviewer
from ..config import settings
from ..database import get_db
from ..models import Dialect, ExampleSentence, Lexeme, LinguisticRelation, PartOfSpeech, Pronunciation
from ..schemas import DialectCreate, DialectOut, LexemeCreate, LexemeOut, PronunciationOut

router = APIRouter(prefix="/api", tags=["lexicon"])


@router.get("/dialects", response_model=list[DialectOut])
def list_dialects(db: Session = Depends(get_db)):
    return db.query(Dialect).order_by(Dialect.name).all()


@router.post("/dialects", response_model=DialectOut, status_code=201)
def create_dialect(payload: DialectCreate, db: Session = Depends(get_db)):
    if db.query(Dialect).filter(Dialect.name == payload.name).first():
        raise HTTPException(409, "Dialect already exists")
    dialect = Dialect(**payload.model_dump())
    db.add(dialect)
    db.commit()
    db.refresh(dialect)
    return dialect


@router.get("/words", response_model=list[LexemeOut])
def search_words(
    q: str | None = None,
    dialect_id: int | None = None,
    pos: PartOfSpeech | None = None,
    verified_only: bool = False,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Lexeme).options(
        selectinload(Lexeme.examples), selectinload(Lexeme.pronunciations)
    )
    if q:
        like = f"%{q}%"
        query = query.filter(or_(
            Lexeme.lemma.ilike(like),
            Lexeme.transliteration.ilike(like),
            Lexeme.persian_gloss.ilike(like),
            Lexeme.english_gloss.ilike(like),
        ))
    if dialect_id is not None:
        query = query.filter(Lexeme.dialect_id == dialect_id)
    if pos is not None:
        query = query.filter(Lexeme.pos == pos)
    if verified_only:
        query = query.filter(Lexeme.verified.is_(True))
    return query.order_by(Lexeme.lemma).limit(limit).all()


@router.get("/words/compare")
def compare_lemma(lemma: str, db: Session = Depends(get_db)):
    """Dialect comparison: show every recorded form of a concept/lemma."""
    rows = (
        db.query(Lexeme)
        .options(selectinload(Lexeme.pronunciations))
        .filter(Lexeme.lemma.ilike(f"%{lemma}%"))
        .order_by(Lexeme.dialect_id)
        .all()
    )
    if not rows:
        # fall back: compare by shared gloss
        rows = (
            db.query(Lexeme)
            .options(selectinload(Lexeme.pronunciations))
            .filter(or_(
                Lexeme.persian_gloss.ilike(f"%{lemma}%"),
                Lexeme.english_gloss.ilike(f"%{lemma}%"),
            ))
            .order_by(Lexeme.dialect_id)
            .all()
        )
    return rows


@router.get("/words/{lexeme_id}", response_model=LexemeOut)
def get_word(lexeme_id: int, db: Session = Depends(get_db)):
    lexeme = (
        db.query(Lexeme)
        .options(selectinload(Lexeme.examples), selectinload(Lexeme.pronunciations))
        .filter(Lexeme.id == lexeme_id)
        .first()
    )
    if not lexeme:
        raise HTTPException(404, "Word not found")
    return lexeme


@router.post("/words", response_model=LexemeOut, status_code=201)
def create_word(payload: LexemeCreate, db: Session = Depends(get_db)):
    exists = (
        db.query(Lexeme)
        .filter(Lexeme.lemma == payload.lemma, Lexeme.dialect_id == payload.dialect_id)
        .first()
    )
    if exists:
        raise HTTPException(409, "This form already exists for this dialect; submit a correction instead")
    data = payload.model_dump(exclude={"examples"})
    examples = [ExampleSentence(**ex.model_dump()) for ex in payload.examples]
    lexeme = Lexeme(**data, examples=examples)
    db.add(lexeme)
    db.commit()
    db.refresh(lexeme)
    return (
        db.query(Lexeme)
        .options(selectinload(Lexeme.examples), selectinload(Lexeme.pronunciations))
        .filter(Lexeme.id == lexeme.id)
        .one()
    )


@router.get("/sentences", response_model=list[dict])
def search_sentences(q: str | None = None, limit: int = Query(50, le=200), db: Session = Depends(get_db)):
    query = db.query(ExampleSentence)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(
            ExampleSentence.text_achomi.ilike(like),
            ExampleSentence.text_persian.ilike(like),
            ExampleSentence.text_english.ilike(like),
        ))
    return query.order_by(ExampleSentence.id.desc()).limit(limit).all()


# --- Pronunciations & linguistic graph ---
@router.post("/words/{lexeme_id}/pronunciations", response_model=PronunciationOut, status_code=201)
def upload_pronunciation(
    lexeme_id: int,
    file: UploadFile,
    ipa: str = Form(...),
    speaker_id: int | None = Form(default=None),
    note: str | None = Form(default=None),
    db: Session = Depends(get_db),
    _reviewer: str = Depends(require_reviewer),
):
    """Attach a speaker-recorded pronunciation to a lexeme.

    Archival master under media/archival/pronunciations/, web copy under
    media/web/ for immediate playback.
    """
    lexeme = db.query(Lexeme).filter(Lexeme.id == lexeme_id).first()
    if not lexeme:
        raise HTTPException(404, "Lexeme not found")
    ext = Path(file.filename or "").suffix.lower() or ".wav"
    if ext not in {".wav", ".mp3", ".flac", ".ogg", ".m4a"}:
        raise HTTPException(400, f"Unsupported audio format '{ext}'")

    root = Path(settings.media_dir)
    arch_dir = root / "archival" / "pronunciations"
    arch_dir.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{ext}"
    arch_rel = f"archival/pronunciations/{name}"
    with open(arch_dir / name, "wb") as out:
        shutil.copyfileobj(file.file, out)

    web_dir = root / "web"
    web_dir.mkdir(parents=True, exist_ok=True)
    web_rel = f"web/{name}"
    shutil.copy2(arch_dir / name, web_dir / name)

    pron = Pronunciation(
        lexeme_id=lexeme_id, ipa=ipa, speaker_id=speaker_id, note=note,
        audio_archival_path=arch_rel, audio_web_path=web_rel,
    )
    db.add(pron)
    db.commit()
    db.refresh(pron)
    return pron


@router.get("/graph/{lexeme_id}")
def lexeme_graph(lexeme_id: int, db: Session = Depends(get_db)):
    """Linguistic-relationship view for one lexeme.

    Returns explicit relations plus *candidate* dialect siblings — lexemes in
    other dialects sharing the same glosses. Candidates are heuristic and are
    flagged as such; verified relations come only from linguistic_relations.
    """
    lexeme = (
        db.query(Lexeme)
        .options(selectinload(Lexeme.pronunciations))
        .filter(Lexeme.id == lexeme_id)
        .first()
    )
    if not lexeme:
        raise HTTPException(404, "Lexeme not found")

    relations = (
        db.query(LinguisticRelation)
        .filter(
            or_(
                (LinguisticRelation.source_type == "lexeme") & (LinguisticRelation.source_id == lexeme_id),
                (LinguisticRelation.target_type == "lexeme") & (LinguisticRelation.target_id == lexeme_id),
            )
        )
        .all()
    )

    siblings = []
    if lexeme.persian_gloss or lexeme.english_gloss:
        conds = []
        if lexeme.persian_gloss:
            conds.append(Lexeme.persian_gloss == lexeme.persian_gloss)
        if lexeme.english_gloss:
            conds.append(Lexeme.english_gloss == lexeme.english_gloss)
        siblings = (
            db.query(Lexeme)
            .filter(Lexeme.id != lexeme_id, Lexeme.dialect_id != lexeme.dialect_id, or_(*conds))
            .limit(50)
            .all()
        )

    return {
        "lexeme": lexeme,
        "relations": relations,
        "candidate_dialect_siblings": siblings,
        "note": "candidate siblings are heuristic (shared gloss); only `relations` are curated",
    }
