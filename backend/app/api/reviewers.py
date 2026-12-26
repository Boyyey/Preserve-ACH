import secrets

from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Reviewer

router = APIRouter(prefix="/api/reviewers", tags=["review"])


class ReviewerCreate(BaseModel):
    handle: str
    display_name: str | None = None


class ReviewerOut(BaseModel):
    id: int
    handle: str
    display_name: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ReviewerCreated(ReviewerOut):
    api_token: str


def _env_keys() -> list[str]:
    return [k.strip() for k in settings.reviewer_api_keys.split(",") if k.strip()]


@router.post("", response_model=ReviewerCreated, status_code=201)
def create_reviewer(
    payload: ReviewerCreate,
    x_api_key: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    """Bootstrap: only the env REVIEWER_API_KEYS may create the first reviewers.
    Reviewer tokens cannot mint further reviewers (council-controlled)."""
    if not x_api_key or x_api_key not in _env_keys():
        raise HTTPException(403, "Reviewer creation requires a bootstrap key")
    if db.query(Reviewer).filter(Reviewer.handle == payload.handle).first():
        raise HTTPException(409, "Handle already taken")
    reviewer = Reviewer(
        handle=payload.handle,
        display_name=payload.display_name,
        api_token=secrets.token_urlsafe(24),
    )
    db.add(reviewer)
    db.commit()
    db.refresh(reviewer)
    return reviewer


@router.get("", response_model=list[ReviewerOut])
def list_reviewers(db: Session = Depends(get_db)):
    return db.query(Reviewer).order_by(Reviewer.id).all()
