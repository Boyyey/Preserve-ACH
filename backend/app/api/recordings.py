import csv
import io
import json
import shutil
import subprocess
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from ..auth import require_reviewer
from ..config import settings
from ..database import get_db
from ..models import AccessLevel, ConsentStatus, Dialect, Lexeme, PartOfSpeech, Recording
from ..schemas import RecordingCreate, RecordingOut, RecordingUploadMeta

router = APIRouter(prefix="/api/recordings", tags=["voice-archive"])

# Only public recordings are listed by default; the archive respects consent.
PUBLIC_ACCESS = {AccessLevel.public}
ALLOWED_AUDIO_EXT = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".webm"}


def _make_web_derivative(archival_rel: str, meta: RecordingUploadMeta) -> str | None:
    """Create a compressed web derivative for public+consented recordings.

    Uses ffmpeg (mp3 128k) when available; falls back to copying the original.
    The archival master is never touched.
    """
    if meta.access_level != AccessLevel.public or meta.consent_status != ConsentStatus.granted:
        return None
    src = Path(settings.media_dir) / archival_rel
    web_dir = Path(settings.media_dir) / "web"
    web_dir.mkdir(parents=True, exist_ok=True)
    dst = web_dir / f"{uuid.uuid4().hex}.mp3"
    if shutil.which("ffmpeg"):
        result = subprocess.run(
            ["ffmpeg", "-y", "-i", str(src), "-vn", "-codec:a", "libmp3lame",
             "-b:a", "128k", str(dst)],
            capture_output=True, timeout=300,
        )
        if result.returncode == 0 and dst.exists():
            return f"web/{dst.name}"
    # Fallback: serve a copy of the original
    fallback = web_dir / src.name
    shutil.copy2(src, fallback)
    return f"web/{fallback.name}"


def _save_upload(file: UploadFile, subdir: str) -> str:
    ext = Path(file.filename or "").suffix.lower() or ".bin"
    if ext not in ALLOWED_AUDIO_EXT:
        raise HTTPException(400, f"Unsupported audio format '{ext}'")
    media_root = Path(settings.media_dir)
    target_dir = media_root / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{ext}"
    with open(target_dir / name, "wb") as out:
        shutil.copyfileobj(file.file, out)
    return f"{subdir}/{name}"


@router.get("", response_model=list[RecordingOut])
def list_recordings(
    kind: str | None = None,
    dialect_id: int | None = None,
    q: str | None = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Recording).filter(
        Recording.access_level.in_(PUBLIC_ACCESS),
        Recording.consent_status == ConsentStatus.granted,
    )
    if kind:
        query = query.filter(Recording.kind == kind)
    if dialect_id is not None:
        query = query.filter(Recording.dialect_id == dialect_id)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Recording.title.ilike(like))
            | (Recording.transcript_achomi.ilike(like))
            | (Recording.transcript_english.ilike(like))
        )
    return query.order_by(Recording.recorded_at.desc().nullslast(), Recording.id.desc()).limit(limit).all()


@router.get("/{recording_id}", response_model=RecordingOut)
def get_recording(recording_id: int, db: Session = Depends(get_db)):
    rec = db.query(Recording).filter(Recording.id == recording_id).first()
    if not rec:
        raise HTTPException(404, "Recording not found")
    if rec.access_level != AccessLevel.public or rec.consent_status != ConsentStatus.granted:
        raise HTTPException(403, "This recording is not publicly accessible")
    return rec


@router.post("", response_model=RecordingOut, status_code=201)
def create_recording(payload: RecordingCreate, db: Session = Depends(get_db)):
    if payload.access_level == AccessLevel.public and payload.consent_status != ConsentStatus.granted:
        raise HTTPException(400, "Public recordings require granted consent")
    rec = Recording(**payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


@router.post("/upload", response_model=RecordingOut, status_code=201)
def upload_recording(
    file: UploadFile,
    meta: str,  # JSON-encoded RecordingUploadMeta as a form field
    db: Session = Depends(get_db),
    _reviewer: str = Depends(require_reviewer),
):
    """Ingest an audio file. The original is always stored uncompressed under
    media/archival/; a web derivative is only created for public+consented
    recordings under media/web/."""
    try:
        meta_obj = RecordingUploadMeta.model_validate_json(meta)
    except Exception as exc:
        raise HTTPException(400, f"Invalid metadata JSON: {exc}")

    if meta_obj.access_level == AccessLevel.public and meta_obj.consent_status != ConsentStatus.granted:
        raise HTTPException(400, "Public recordings require granted consent")

    archival_rel = _save_upload(file, "archival")
    web_rel = _make_web_derivative(archival_rel, meta_obj)

    rec = Recording(
        **meta_obj.model_dump(),
        audio_archival_path=archival_rel,
        audio_web_path=web_rel,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec
