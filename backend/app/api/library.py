import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from ..auth import require_reviewer
from ..config import settings
from ..database import get_db
from ..models import AccessLevel, ConsentStatus, Document
from ..schemas import DocumentOut, DocumentUploadMeta

router = APIRouter(prefix="/api/documents", tags=["library"])

ALLOWED_DOC_EXT = {
    ".pdf", ".epub", ".txt", ".md", ".jpg", ".jpeg", ".png", ".tif", ".tiff",
    ".mp3", ".wav", ".mp4", ".doc", ".docx", ".odt",
}


def _save_doc(file: UploadFile, subdir: str) -> tuple[str, str]:
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_DOC_EXT:
        raise HTTPException(400, f"Unsupported document format '{ext}'")
    root = Path(settings.media_dir) / "documents" / subdir
    root.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{ext}"
    with open(root / name, "wb") as out:
        shutil.copyfileobj(file.file, out)
    return f"documents/{subdir}/{name}", file.content_type or "application/octet-stream"


@router.get("", response_model=list[DocumentOut])
def list_documents(
    kind: str | None = None,
    q: str | None = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Document).filter(
        Document.access_level == AccessLevel.public,
        Document.consent_status == ConsentStatus.granted,
    )
    if kind:
        query = query.filter(Document.kind == kind)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Document.title.ilike(like)) | (Document.description.ilike(like))
        )
    return query.order_by(Document.created_at.desc()).limit(limit).all()


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    if doc.access_level != AccessLevel.public or doc.consent_status != ConsentStatus.granted:
        raise HTTPException(403, "This document is not publicly accessible")
    return doc


@router.post("/upload", response_model=DocumentOut, status_code=201)
def upload_document(
    file: UploadFile,
    meta: str,
    db: Session = Depends(get_db),
    _reviewer: str = Depends(require_reviewer),
):
    """Ingest a document. The original file is preserved unmodified under
    media/documents/archival/; public+consented items also get a web copy."""
    try:
        meta_obj = DocumentUploadMeta.model_validate_json(meta)
    except Exception as exc:
        raise HTTPException(400, f"Invalid metadata JSON: {exc}")

    archival_rel, mime = _save_doc(file, "archival")
    web_rel = None
    if meta_obj.access_level == AccessLevel.public and meta_obj.consent_status == ConsentStatus.granted:
        src = Path(settings.media_dir) / archival_rel
        dst = Path(settings.media_dir) / "documents" / "web" / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        web_rel = f"documents/web/{dst.name}"

    doc = Document(
        **meta_obj.model_dump(),
        file_archival_path=archival_rel,
        file_web_path=web_rel,
        mime_type=mime,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc
