from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import academy, ai, community, contributions, importers, lexicon, library, meta, recordings, reviewers
from .config import settings
from .database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Achomi Digital Civilization API",
    description="Linguistic corpus, voice archive, and community platform for Achomi.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

media_root = Path(settings.media_dir)
media_root.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=media_root), name="media")

app.include_router(lexicon.router)
app.include_router(recordings.router)
app.include_router(contributions.router)
app.include_router(community.router)
app.include_router(importers.router)
app.include_router(library.router)
app.include_router(academy.router)
app.include_router(ai.router)
app.include_router(reviewers.router)
app.include_router(meta.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
