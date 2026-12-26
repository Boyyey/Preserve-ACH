"""Minimal reviewer authentication.

Contributors self-register via /api/contributors. Actions that mutate the
canonical corpus (approving contributions, marking verified, bulk imports)
require an API key passed as `X-API-Key`, configured via REVIEWER_API_KEYS
(comma-separated) in the environment.
"""
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import Contributor, Reviewer


def require_reviewer(
    x_api_key: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> str:
    keys = [k.strip() for k in settings.reviewer_api_keys.split(",") if k.strip()]
    if x_api_key and (x_api_key in keys or db.query(Reviewer).filter(Reviewer.api_token == x_api_key).first()):
        return x_api_key
    if not keys and not db.query(Reviewer).first():
        raise HTTPException(503, "Reviewer authentication is not configured")
    raise HTTPException(401, "Invalid or missing API key")


def optional_contributor(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Contributor | None:
    """Resolve `Authorization: Bearer <token>` to a registered contributor."""
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization[7:].strip()
    if not token:
        return None
    return db.query(Contributor).filter(Contributor.api_token == token).first()
