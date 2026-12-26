"""Achomi AI endpoints.

Honesty policy:
- /ai/ask and /ai/translate answer ONLY from documented corpus entries.
- /ai/asr uses OpenAI Whisper (multilingual, Persian-biased) when installed —
  experimental for Achomi; output is a hypothesis, not ground truth.
- /ai/tts serves real speaker recordings first; otherwise an approximate
  gTTS rendering of the transliteration, clearly flagged as non-native.
"""
import io
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile
from fastapi.responses import RedirectResponse, StreamingResponse
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from ..config import settings
from ..database import get_db
from ..models import ExampleSentence, Lexeme
from ..schemas import LexemeOut

router = APIRouter(prefix="/api/ai", tags=["ai"])

_whisper_model = None


def _get_whisper():
    global _whisper_model
    if _whisper_model is None:
        try:
            import whisper  # type: ignore
        except ImportError as exc:
            raise HTTPException(503, "Whisper is not installed; ASR unavailable") from exc
        _whisper_model = whisper.load_model("tiny")
    return _whisper_model


class AskRequest(BaseModel):
    question: str
    dialect_id: int | None = None
    limit: int = 5


class AskResponse(BaseModel):
    answer: str
    matches: list[LexemeOut]
    note: str


@router.post("/ask", response_model=AskResponse)
def ask(question_payload: AskRequest, db: Session = Depends(get_db)):
    """Retrieval-based tutor: finds corpus entries relevant to the question."""
    q = question_payload.question.strip()
    if not q:
        raise HTTPException(400, "Empty question")
    like = f"%{q}%"
    query = (
        db.query(Lexeme)
        .options(selectinload(Lexeme.examples), selectinload(Lexeme.pronunciations))
        .filter(or_(
            Lexeme.lemma.ilike(like),
            Lexeme.transliteration.ilike(like),
            Lexeme.persian_gloss.ilike(like),
            Lexeme.english_gloss.ilike(like),
        ))
    )
    if question_payload.dialect_id is not None:
        query = query.filter(Lexeme.dialect_id == question_payload.dialect_id)
    matches = query.limit(question_payload.limit).all()

    if not matches:
        return AskResponse(
            answer=(
                "I couldn't find that in the documented corpus yet. "
                "This entry may not have been contributed — please add it via "
                "the Community page so it can be reviewed and preserved."
            ),
            matches=[],
            note="retrieval-based tutor; no generative model",
        )

    lines = []
    for m in matches:
        gloss = m.english_gloss or m.persian_gloss or "(no gloss)"
        lines.append(f"• {m.lemma} — {gloss}" + (f" [{m.ipa}]" if m.ipa else ""))
    return AskResponse(
        answer="From the documented corpus:\n" + "\n".join(lines),
        matches=matches,
        note="retrieval-based tutor; answers only from verified corpus entries",
    )


class TranslateRequest(BaseModel):
    text: str
    target: str = "en"  # "en" or "fa"
    dialect_id: int | None = None


class TranslateResult(BaseModel):
    query: str
    target: str
    exact_match: LexemeOut | None
    related: list[LexemeOut]
    note: str


@router.post("/translate", response_model=TranslateResult)
def translate(payload: TranslateRequest, db: Session = Depends(get_db)):
    """Dictionary-based translation: looks the text up as an Achomi form
    (exact lemma match first, then substring) and returns documented glosses.
    This is lookup, not statistical MT — coverage equals corpus coverage."""
    text = payload.text.strip()
    if not text:
        raise HTTPException(400, "Empty text")
    if payload.target not in {"en", "fa"}:
        raise HTTPException(400, "target must be 'en' or 'fa'")

    base = db.query(Lexeme).options(
        selectinload(Lexeme.examples), selectinload(Lexeme.pronunciations)
    )
    if payload.dialect_id is not None:
        base = base.filter(Lexeme.dialect_id == payload.dialect_id)

    exact = base.filter(Lexeme.lemma == text).first()
    like = f"%{text}%"
    related = (
        base.filter(or_(Lexeme.lemma.ilike(like), Lexeme.transliteration.ilike(like)))
        .limit(10).all()
    )
    gloss_field = "english_gloss" if payload.target == "en" else "persian_gloss"
    return TranslateResult(
        query=text,
        target=payload.target,
        exact_match=exact,
        related=[m for m in related if not exact or m.id != exact.id],
        note=f"corpus lookup only; '{gloss_field}' shown where documented",
    )


@router.post("/asr")
async def asr(file: UploadFile):
    """Experimental Achomi ASR via Whisper 'tiny'.

    Whisper has no Achomi training data; expect Persian-biased output.
    Requires `pip install openai-whisper` and a one-time model download.
    """
    suffix = Path(file.filename or "").suffix.lower() or ".wav"
    if suffix not in {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".webm"}:
        raise HTTPException(400, f"Unsupported audio format '{suffix}'")
    audio_bytes = await file.read()
    tmp = Path(settings.media_dir) / "asr_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    tmp_file = tmp / f"{id(audio_bytes)}{suffix}"
    tmp_file.write_bytes(audio_bytes)
    try:
        model = _get_whisper()
        result = model.transcribe(str(tmp_file), fp16=False)
        return {
            "transcript": result.get("text", "").strip(),
            "language": result.get("language"),
            "note": "experimental Whisper 'tiny' output — Achomi unsupported; treat as hypothesis requiring native-speaker verification",
        }
    finally:
        tmp_file.unlink(missing_ok=True)


@router.get("/tts/{lexeme_id}")
def tts(lexeme_id: int, db: Session = Depends(get_db)):
    """Serve real pronunciation audio if recorded; otherwise an approximate
    gTTS rendering of the transliteration (Persian phonotactics, NOT a native
    Achomi voice — flagged via X-TTS-Engine header)."""
    lexeme = (
        db.query(Lexeme)
        .options(selectinload(Lexeme.pronunciations))
        .filter(Lexeme.id == lexeme_id)
        .first()
    )
    if not lexeme:
        raise HTTPException(404, "Lexeme not found")
    for p in lexeme.pronunciations:
        if p.audio_web_path:
            return RedirectResponse(f"/media/{p.audio_web_path}")

    text = lexeme.transliteration or lexeme.lemma
    try:
        from gtts import gTTS  # type: ignore
    except ImportError as exc:
        raise HTTPException(503, "No pronunciation recording and gTTS not installed") from exc
    # 'ur' is the closest available Perso-Arabic phonology in gTTS ('fa' was
    # dropped from Google's endpoint). Output is an approximation only.
    buf = io.BytesIO()
    gTTS(text=text, lang="ur", slow=True).write_to_fp(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="audio/mpeg",
        headers={
            "X-TTS-Engine": "gtts-approx-ur",
            "X-TTS-Warning": "approximate synthesis via Urdu-phonology engine; not a native Achomi voice",
        },
    )
