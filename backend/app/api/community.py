import secrets

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CommunitySite, Contributor
from ..schemas import (
    CommunitySiteCreate, CommunitySiteOut, ContributorCreate, ContributorCreated, ContributorOut,
)

router = APIRouter(prefix="/api", tags=["community"])


# --- Contributors ---
@router.post("/contributors", response_model=ContributorCreated, status_code=201)
def register_contributor(payload: ContributorCreate, db: Session = Depends(get_db)):
    if db.query(Contributor).filter(Contributor.handle == payload.handle).first():
        raise HTTPException(409, "Handle already taken")
    contributor = Contributor(**payload.model_dump())
    contributor.api_token = secrets.token_urlsafe(24)
    db.add(contributor)
    db.commit()
    db.refresh(contributor)
    return contributor


@router.get("/contributors", response_model=list[ContributorOut])
def list_contributors(verified_only: bool = False, limit: int = Query(100, le=500), db: Session = Depends(get_db)):
    query = db.query(Contributor)
    if verified_only:
        query = query.filter(Contributor.verified.is_(True))
    return query.order_by(Contributor.id).limit(limit).all()


# --- Community sites (atlas) ---
@router.get("/community-sites", response_model=list[CommunitySiteOut])
def list_community_sites(db: Session = Depends(get_db)):
    return db.query(CommunitySite).order_by(CommunitySite.name).all()


@router.post("/community-sites", response_model=CommunitySiteOut, status_code=201)
def create_community_site(payload: CommunitySiteCreate, db: Session = Depends(get_db)):
    site = CommunitySite(**payload.model_dump())
    db.add(site)
    db.commit()
    db.refresh(site)
    return site
