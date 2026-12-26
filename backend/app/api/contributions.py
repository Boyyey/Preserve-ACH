from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..auth import optional_contributor, require_reviewer
from ..database import get_db
from ..models import Contributor, Contribution, ContributionStatus, Lexeme
from ..schemas import ContributionCreate, ContributionOut, ContributionReview

router = APIRouter(prefix="/api/contributions", tags=["community"])

# On approval of a `word` contribution, materialize it as an unverified Lexeme
# so community review remains the gate to canonical data.
@router.post("", response_model=ContributionOut, status_code=201)
def submit_contribution(
    payload: ContributionCreate,
    db: Session = Depends(get_db),
    contributor: Contributor | None = Depends(optional_contributor),
):
    # A valid Bearer token attributes the contribution; an explicit
    # submitted_by_id in the payload is only honored for backwards compat.
    data = payload.model_dump()
    data["submitted_by_id"] = contributor.id if contributor else payload.submitted_by_id
    contribution = Contribution(**data)
    db.add(contribution)
    db.commit()
    db.refresh(contribution)
    return contribution


@router.get("", response_model=list[ContributionOut])
def list_contributions(
    status: ContributionStatus | None = None,
    type: str | None = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Contribution)
    if status:
        query = query.filter(Contribution.status == status)
    if type:
        query = query.filter(Contribution.type == type)
    return query.order_by(Contribution.id.desc()).limit(limit).all()


@router.post("/{contribution_id}/review", response_model=ContributionOut)
def review_contribution(
    contribution_id: int,
    review: ContributionReview,
    db: Session = Depends(get_db),
    _reviewer: str = Depends(require_reviewer),
):
    contribution = db.query(Contribution).filter(Contribution.id == contribution_id).first()
    if not contribution:
        raise HTTPException(404, "Contribution not found")

    contribution.status = review.status
    contribution.review_note = review.review_note
    contribution.reviewed_by_id = review.reviewed_by_id
    contribution.reviewed_at = datetime.now(timezone.utc)

    if review.status == ContributionStatus.approved and contribution.type == "word":
        p = contribution.payload
        lexeme = Lexeme(
            lemma=p["lemma"],
            dialect_id=p["dialect_id"],
            transliteration=p.get("transliteration"),
            persian_gloss=p.get("persian_gloss"),
            english_gloss=p.get("english_gloss"),
            ipa=p.get("ipa"),
            source=f"community contribution #{contribution.id}",
            verified=False,
        )
        db.add(lexeme)

    db.commit()
    db.refresh(contribution)
    return contribution
