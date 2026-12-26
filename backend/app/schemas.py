from datetime import datetime

from pydantic import BaseModel, ConfigDict

from .models import (
    AccessLevel, ConsentStatus, ContributorRole, ContributionStatus, PartOfSpeech,
)


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Dialects ---
class DialectOut(ORMModel):
    id: int
    name: str
    iso_code: str | None
    region: str | None
    description: str | None
    status: str


class DialectCreate(BaseModel):
    name: str
    iso_code: str | None = None
    region: str | None = None
    description: str | None = None


# --- Lexemes ---
class PronunciationOut(ORMModel):
    id: int
    ipa: str
    audio_archival_path: str | None
    audio_web_path: str | None
    speaker_id: int | None
    note: str | None


class ExampleSentenceOut(ORMModel):
    id: int
    text_achomi: str
    text_persian: str | None
    text_english: str | None
    verified: bool
    source: str | None


class LexemeOut(ORMModel):
    id: int
    lemma: str
    transliteration: str | None
    dialect_id: int
    pos: PartOfSpeech | None
    ipa: str | None
    persian_gloss: str | None
    english_gloss: str | None
    etymology: str | None
    source: str | None
    verified: bool
    examples: list[ExampleSentenceOut] = []
    pronunciations: list[PronunciationOut] = []


class LexemeCreate(BaseModel):
    lemma: str
    dialect_id: int
    transliteration: str | None = None
    pos: PartOfSpeech | None = None
    ipa: str | None = None
    persian_gloss: str | None = None
    english_gloss: str | None = None
    etymology: str | None = None
    source: str | None = None
    verified: bool = False
    examples: list["ExampleSentenceIn"] = []


class ExampleSentenceIn(BaseModel):
    text_achomi: str
    text_persian: str | None = None
    text_english: str | None = None
    verified: bool = False
    source: str | None = None


LexemeCreate.model_rebuild()


# --- Recordings ---
class RecordingOut(ORMModel):
    id: int
    title: str
    kind: str
    dialect_id: int | None
    speaker_id: int | None
    audio_archival_path: str | None
    audio_web_path: str | None
    duration_seconds: int | None
    transcript_achomi: str | None
    transcript_persian: str | None
    transcript_english: str | None
    context: str | None
    recorded_at: datetime | None
    consent_status: ConsentStatus
    access_level: AccessLevel
    verified: bool


class RecordingCreate(BaseModel):
    title: str
    kind: str = "conversation"
    dialect_id: int | None = None
    speaker_id: int | None = None
    audio_web_path: str | None = None
    duration_seconds: int | None = None
    transcript_achomi: str | None = None
    transcript_persian: str | None = None
    transcript_english: str | None = None
    context: str | None = None
    recorded_at: datetime | None = None
    consent_status: ConsentStatus = ConsentStatus.pending
    access_level: AccessLevel = AccessLevel.private


# --- Contributions ---
class ContributorOut(ORMModel):
    id: int
    handle: str
    display_name: str | None
    role: ContributorRole
    dialect_id: int | None
    verified: bool


class ContributionCreate(BaseModel):
    type: str  # word | sentence | recording | correction | other
    payload: dict
    submitted_by_id: int | None = None


class ContributionOut(ORMModel):
    id: int
    type: str
    payload: dict
    status: ContributionStatus
    submitted_by_id: int | None
    review_note: str | None
    created_at: datetime
    reviewed_at: datetime | None


class ContributionReview(BaseModel):
    status: ContributionStatus
    review_note: str | None = None
    reviewed_by_id: int | None = None


# --- Community sites (atlas) ---
class CommunitySiteOut(ORMModel):
    id: int
    name: str
    latitude: float
    longitude: float
    dialect_id: int | None
    country: str
    description: str | None
    notes: str | None
    verified: bool


class CommunitySiteCreate(BaseModel):
    name: str
    latitude: float
    longitude: float
    dialect_id: int | None = None
    country: str = "Iran"
    description: str | None = None
    notes: str | None = None


# --- Contributors ---
class ContributorCreate(BaseModel):
    handle: str
    display_name: str | None = None
    role: ContributorRole = ContributorRole.community_contributor
    dialect_id: int | None = None


class RecordingUploadMeta(BaseModel):
    title: str
    kind: str = "conversation"
    dialect_id: int | None = None
    speaker_id: int | None = None
    transcript_achomi: str | None = None
    transcript_persian: str | None = None
    transcript_english: str | None = None
    context: str | None = None
    recorded_at: datetime | None = None
    consent_status: ConsentStatus = ConsentStatus.pending
    access_level: AccessLevel = AccessLevel.private


# --- Library documents ---
class DocumentOut(ORMModel):
    id: int
    title: str
    kind: str
    language: str
    dialect_id: int | None
    file_archival_path: str | None
    file_web_path: str | None
    mime_type: str | None
    description: str | None
    transcription: str | None
    access_level: AccessLevel
    consent_status: ConsentStatus
    verified: bool
    created_at: datetime


class DocumentUploadMeta(BaseModel):
    title: str
    kind: str = "other"
    language: str = "achomi"
    dialect_id: int | None = None
    contributor_id: int | None = None
    description: str | None = None
    transcription: str | None = None
    access_level: AccessLevel = AccessLevel.private
    consent_status: ConsentStatus = ConsentStatus.pending


# --- Academy lessons ---
class LessonOut(ORMModel):
    id: int
    title: str
    level: str
    order_index: int
    summary: str | None
    body_markdown: str | None
    dialect_id: int | None
    lexeme_ids: list
    published: bool


# --- Exercises ---
class ExerciseOut(ORMModel):
    id: int
    lesson_id: int
    kind: str
    question: str
    options: list | None
    answer: str
    lexeme_id: int | None
    order_index: int


class ExerciseCreate(BaseModel):
    lesson_id: int
    kind: str = "multiple_choice"
    question: str
    options: list | None = None
    answer: str
    lexeme_id: int | None = None
    order_index: int = 0


class ContributorCreated(ContributorOut):
    api_token: str
