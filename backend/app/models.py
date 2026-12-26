"""Linguistic corpus schema.

Design principles:
- Every lexical item is per-dialect. (lemma, dialect) is the natural key.
- Every linguistic claim carries `source` and `verified`.
- Media resources always carry consent and access metadata.
- Contributions go through a review workflow; nothing is silently canonical.
"""
import enum
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, DateTime, Enum, ForeignKey, Integer, JSON, String, Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ContributorRole(str, enum.Enum):
    native_speaker = "native_speaker"
    dialect_specialist = "dialect_specialist"
    linguist = "linguist"
    community_contributor = "community_contributor"
    learner = "learner"


class ContributionStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class AccessLevel(str, enum.Enum):
    public = "public"
    community = "community"
    restricted = "restricted"
    private = "private"


class ConsentStatus(str, enum.Enum):
    granted = "granted"
    pending = "pending"
    withdrawn = "withdrawn"


class PartOfSpeech(str, enum.Enum):
    noun = "noun"
    verb = "verb"
    adjective = "adjective"
    adverb = "adverb"
    pronoun = "pronoun"
    preposition = "preposition"
    conjunction = "conjunction"
    interjection = "interjection"
    numeral = "numeral"
    particle = "particle"
    phrase = "phrase"
    other = "other"


class Dialect(Base):
    __tablename__ = "dialects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)  # e.g. "Evazi"
    iso_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    region: Mapped[str | None] = mapped_column(String(200), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="documented")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    lexemes: Mapped[list["Lexeme"]] = relationship(back_populates="dialect")
    recordings: Mapped[list["Recording"]] = relationship(back_populates="dialect")


class Contributor(Base):
    __tablename__ = "contributors"

    id: Mapped[int] = mapped_column(primary_key=True)
    handle: Mapped[str] = mapped_column(String(100), unique=True)
    display_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    role: Mapped[ContributorRole] = mapped_column(Enum(ContributorRole), default=ContributorRole.community_contributor)
    dialect_id: Mapped[int | None] = mapped_column(ForeignKey("dialects.id"), nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    api_token: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    contributions: Mapped[list["Contribution"]] = relationship(
        back_populates="submitted_by_rel", foreign_keys="Contribution.submitted_by_id"
    )
    reviewed_contributions: Mapped[list["Contribution"]] = relationship(
        back_populates="reviewed_by_rel", foreign_keys="Contribution.reviewed_by_id"
    )


class Lexeme(Base):
    """A single word/phrase form in one dialect."""
    __tablename__ = "lexemes"
    __table_args__ = (UniqueConstraint("lemma", "dialect_id", name="uq_lemma_dialect"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    lemma: Mapped[str] = mapped_column(String(300), index=True)  # Achomi script or transliteration
    transliteration: Mapped[str | None] = mapped_column(String(300), nullable=True)
    dialect_id: Mapped[int] = mapped_column(ForeignKey("dialects.id"), index=True)
    pos: Mapped[PartOfSpeech | None] = mapped_column(Enum(PartOfSpeech), nullable=True)
    ipa: Mapped[str | None] = mapped_column(String(200), nullable=True)
    persian_gloss: Mapped[str | None] = mapped_column(Text, nullable=True)
    english_gloss: Mapped[str | None] = mapped_column(Text, nullable=True)
    etymology: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[str | None] = mapped_column(String(500), nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("contributors.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    dialect: Mapped[Dialect] = relationship(back_populates="lexemes")
    examples: Mapped[list["ExampleSentence"]] = relationship(back_populates="lexeme", cascade="all, delete-orphan")
    pronunciations: Mapped[list["Pronunciation"]] = relationship(back_populates="lexeme", cascade="all, delete-orphan")


class Pronunciation(Base):
    __tablename__ = "pronunciations"

    id: Mapped[int] = mapped_column(primary_key=True)
    lexeme_id: Mapped[int] = mapped_column(ForeignKey("lexemes.id"), index=True)
    ipa: Mapped[str] = mapped_column(String(200))
    audio_archival_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    audio_web_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    speaker_id: Mapped[int | None] = mapped_column(ForeignKey("contributors.id"), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    lexeme: Mapped[Lexeme] = relationship(back_populates="pronunciations")


class ExampleSentence(Base):
    __tablename__ = "example_sentences"

    id: Mapped[int] = mapped_column(primary_key=True)
    lexeme_id: Mapped[int | None] = mapped_column(ForeignKey("lexemes.id"), nullable=True, index=True)
    text_achomi: Mapped[str] = mapped_column(Text)
    text_persian: Mapped[str | None] = mapped_column(Text, nullable=True)
    text_english: Mapped[str | None] = mapped_column(Text, nullable=True)
    dialect_id: Mapped[int | None] = mapped_column(ForeignKey("dialects.id"), nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    source: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    lexeme: Mapped[Lexeme | None] = relationship(back_populates="examples")


class Recording(Base):
    """An audio/video resource in the Voice Archive."""
    __tablename__ = "recordings"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    kind: Mapped[str] = mapped_column(String(50), default="conversation")  # conversation, folktale, song, interview, ...
    dialect_id: Mapped[int | None] = mapped_column(ForeignKey("dialects.id"), nullable=True)
    speaker_id: Mapped[int | None] = mapped_column(ForeignKey("contributors.id"), nullable=True)
    # Archival (uncompressed master) and web (compressed derivative) are stored separately.
    audio_archival_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    audio_web_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transcript_achomi: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcript_persian: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcript_english: Mapped[str | None] = mapped_column(Text, nullable=True)
    context: Mapped[str | None] = mapped_column(Text, nullable=True)  # where/when/about
    recorded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    consent_status: Mapped[ConsentStatus] = mapped_column(Enum(ConsentStatus), default=ConsentStatus.pending)
    access_level: Mapped[AccessLevel] = mapped_column(Enum(AccessLevel), default=AccessLevel.private)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    dialect: Mapped[Dialect | None] = relationship(back_populates="recordings")


class Document(Base):
    """A preserved document in the Digital Library.

    Original files are stored unmodified under media/archival/documents/;
    `file_web_path` is an optional derivative. Transcriptions and metadata
    live alongside; the original is never replaced by its transcription.
    """
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    kind: Mapped[str] = mapped_column(String(50), default="other")  # book, poem, manuscript, research, recipe, recording, other
    language: Mapped[str] = mapped_column(String(50), default="achomi")
    dialect_id: Mapped[int | None] = mapped_column(ForeignKey("dialects.id"), nullable=True)
    contributor_id: Mapped[int | None] = mapped_column(ForeignKey("contributors.id"), nullable=True)
    file_archival_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_web_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(200), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcription: Mapped[str | None] = mapped_column(Text, nullable=True)
    access_level: Mapped[AccessLevel] = mapped_column(Enum(AccessLevel), default=AccessLevel.private)
    consent_status: Mapped[ConsentStatus] = mapped_column(Enum(ConsentStatus), default=ConsentStatus.pending)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    dialect: Mapped[Dialect | None] = relationship()


class Lesson(Base):
    """A curriculum unit in the Achomi Academy."""
    __tablename__ = "lessons"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    level: Mapped[str] = mapped_column(String(50), default="beginner")  # beginner, elementary, intermediate, advanced
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    body_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)
    dialect_id: Mapped[int | None] = mapped_column(ForeignKey("dialects.id"), nullable=True)
    # Lexeme ids this lesson teaches — exercises resolve against the corpus.
    lexeme_ids: Mapped[list] = mapped_column(JSON, default=list)
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    dialect: Mapped[Dialect | None] = relationship()


class Exercise(Base):
    """A practice exercise attached to an Academy lesson."""
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id"), index=True)
    kind: Mapped[str] = mapped_column(String(50), default="multiple_choice")  # multiple_choice, fill_blank, listening, matching
    question: Mapped[str] = mapped_column(Text)
    options: Mapped[list | None] = mapped_column(JSON, nullable=True)  # for multiple_choice
    answer: Mapped[str] = mapped_column(Text)
    lexeme_id: Mapped[int | None] = mapped_column(ForeignKey("lexemes.id"), nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    lesson: Mapped[Lesson] = relationship()


class Reviewer(Base):
    """A language-council reviewer account.

    Reviewers are created via POST /api/reviewers using the bootstrap
    REVIEWER_API_KEYS env key; afterwards they authenticate with their own
    per-account token via X-API-Key.
    """
    __tablename__ = "reviewers"

    id: Mapped[int] = mapped_column(primary_key=True)
    handle: Mapped[str] = mapped_column(String(100), unique=True)
    display_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    api_token: Mapped[str] = mapped_column(String(100), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CommunitySite(Base):
    """A geographic community where an Achomi variety is/was spoken.

    Coordinates are approximate by design — dialect areas are gradients,
    not rigid boundaries.
    """
    __tablename__ = "community_sites"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    latitude: Mapped[float] = mapped_column()
    longitude: Mapped[float] = mapped_column()
    dialect_id: Mapped[int | None] = mapped_column(ForeignKey("dialects.id"), nullable=True)
    country: Mapped[str] = mapped_column(String(100), default="Iran")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    dialect: Mapped[Dialect | None] = relationship()


class LinguisticRelation(Base):
    """Edge in the linguistic-relationship graph (roots, derivations, dialect cognates)."""
    __tablename__ = "linguistic_relations"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_type: Mapped[str] = mapped_column(String(50))  # lexeme, example_sentence, recording
    source_id: Mapped[int] = mapped_column(Integer)
    target_type: Mapped[str] = mapped_column(String(50))
    target_id: Mapped[int] = mapped_column(Integer)
    relation_type: Mapped[str] = mapped_column(String(100))  # cognate_of, derived_from, dialect_variant_of, ...
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)


class Contribution(Base):
    """Community-submitted material awaiting review."""
    __tablename__ = "contributions"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(50))  # word, sentence, recording, correction, other
    payload: Mapped[dict] = mapped_column(JSON)
    status: Mapped[ContributionStatus] = mapped_column(Enum(ContributionStatus), default=ContributionStatus.pending)
    submitted_by_id: Mapped[int | None] = mapped_column(ForeignKey("contributors.id"), nullable=True)
    reviewed_by_id: Mapped[int | None] = mapped_column(ForeignKey("contributors.id"), nullable=True)
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    submitted_by_rel: Mapped[Contributor | None] = relationship(foreign_keys=[submitted_by_id], back_populates="contributions")
    reviewed_by_rel: Mapped[Contributor | None] = relationship(foreign_keys=[reviewed_by_id], back_populates="reviewed_contributions")
