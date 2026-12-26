from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, selectinload

from ..auth import require_reviewer
from ..database import get_db
from ..models import Exercise, Lesson, Lexeme
from ..schemas import ExerciseCreate, ExerciseOut, LessonOut, LexemeOut

router = APIRouter(prefix="/api/lessons", tags=["academy"])


@router.get("", response_model=list[LessonOut])
def list_lessons(
    level: str | None = None,
    published_only: bool = True,
    db: Session = Depends(get_db),
):
    query = db.query(Lesson)
    if published_only:
        query = query.filter(Lesson.published.is_(True))
    if level:
        query = query.filter(Lesson.level == level)
    return query.order_by(Lesson.level, Lesson.order_index, Lesson.id).all()


@router.get("/{lesson_id}", response_model=LessonOut)
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson or not lesson.published:
        raise HTTPException(404, "Lesson not found")
    return lesson


@router.get("/{lesson_id}/vocabulary", response_model=list[LexemeOut])
def lesson_vocabulary(lesson_id: int, db: Session = Depends(get_db)):
    """Resolve the lexemes a lesson teaches against the live corpus."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson or not lesson.published:
        raise HTTPException(404, "Lesson not found")
    if not lesson.lexeme_ids:
        return []
    return (
        db.query(Lexeme)
        .options(selectinload(Lexeme.examples), selectinload(Lexeme.pronunciations))
        .filter(Lexeme.id.in_(lesson.lexeme_ids))
        .all()
    )


@router.get("/{lesson_id}/exercises", response_model=list[ExerciseOut])
def list_exercises(lesson_id: int, db: Session = Depends(get_db)):
    return (
        db.query(Exercise)
        .filter(Exercise.lesson_id == lesson_id)
        .order_by(Exercise.order_index, Exercise.id)
        .all()
    )


@router.post("/exercises", response_model=ExerciseOut, status_code=201)
def create_exercise(
    payload: ExerciseCreate,
    db: Session = Depends(get_db),
    _reviewer: str = Depends(require_reviewer),
):
    lesson = db.query(Lesson).filter(Lesson.id == payload.lesson_id).first()
    if not lesson:
        raise HTTPException(404, "Lesson not found")
    if payload.kind == "multiple_choice" and not payload.options:
        raise HTTPException(400, "multiple_choice exercises require options")
    exercise = Exercise(**payload.model_dump())
    db.add(exercise)
    db.commit()
    db.refresh(exercise)
    return exercise
