#!/usr/bin/env python3
"""Ingest saved web sources into the Digital Library as Document records.

Sources (HTML snapshots preserved under data/sources/web/ for provenance):
  - ibna.ir news article on «ضرب‌المثل‌های زبان اَچُمی» (Bloqi/Bandar Lengeh
    Achomi proverbs collection by Feriba Niknam, 192 proverbs)
  - gapolap.blogfa.com posts reviewing Larestani poetry collections
    (posts 171, 522, 321)
  - en.wikipedia.org/wiki/Achomi_people (community/diaspora reference)

All documents are public + consent=granted as published web content, but
verified=False — bibliographic claims await community review.

Run from backend/:  ../backend/.venv/Scripts/python ../tools/ingest_web_docs.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from bs4 import BeautifulSoup  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.models import AccessLevel, ConsentStatus, Dialect, Document  # noqa: E402

SRC = Path(__file__).resolve().parent.parent / "data" / "sources" / "web"

SOURCES = [
    {
        "file": "ibna_proverbs_book.html",
        "title": "«ضرب‌المثل‌های زبان اَچُمی» منتشر شد — خبرگزاری ایبنا",
        "kind": "research",
        "language": "fa",
        "dialect": "Bastaki",
        "url": "https://www.ibna.ir/news/342652/",
        "note": ("News article (31 Tir 1402 / 2023) on the publication of "
                 "«ضرب المثل‌های زبان اَچُمی», the first standalone written "
                 "collection of Achomi proverbs — 192 proverbs in the "
                 "Bloqi dialect of Bandar Lengeh, compiled by Feriba "
                 "Niknam from interviews with elders. Includes discussion "
                 "of language endangerment and the Bandar Lengeh "
                 "Bloqi/Lari/Khori migration history."),
        "selector": "article",
    },
    {
        "file": "gapolap_post171.html",
        "title": "ابیات محلی جهانگیریه — نقد و معرفی (گپ و لپ لارستان)",
        "kind": "book",
        "language": "fa",
        "dialect": "Achomi (general)",
        "url": "https://gapolap.blogfa.com/post/171",
        "note": ("Bibliographic review of «ابیات محلی جهانگیریه», a "
                 "collection of poems in the Larestani language gathered "
                 "by Haj Ali Akbar Bastaki — first printed summer 1359 "
                 "(1980), reprinted 1362. Part of a series documenting "
                 "books written in Lari/Larestani."),
        "selector": "div#content",
    },
    {
        "file": "gapolap_post522.html",
        "title": "مجموعه اشعار محلی کامل سرهنگ کاملی — نقد و معرفی (گپ و لپ لارستان)",
        "kind": "book",
        "language": "fa",
        "dialect": "Achomi (general)",
        "url": "https://gapolap.blogfa.com/post/522",
        "note": ("Bibliographic note on «مجموعه اشعار محلی کامل», a 141-page "
                 "collection (1387/2008) of local-language poems in several "
                 "Larestani dialects by Serheng Kameli, published by his "
                 "daughter with a foreword by Abbas Anjom."),
        "selector": "div#content",
    },
    {
        "file": "gapolap_post321.html",
        "title": "کتاب و اشعار مرحوم محمد کاظم احمدی / ارج‌نامه احمدی — گپ و لپ لارستان",
        "kind": "book",
        "language": "fa",
        "dialect": "Achomi (general)",
        "url": "https://gapolap.blogfa.com/post/321",
        "note": ("Bibliographic/literary article on the poems of the late "
                 "Mohammad Kazem Ahmadi of Larestan — described as the "
                 "'identity card of Larestan' — via the commemorative "
                 "volume «ارج‌نامه احمدی», with an essay by Lotfali "
                 "Khanji."),
        "selector": "div#content",
    },
    {
        "file": "wikipedia_achomi_people.html",
        "title": "Achomi people — Wikipedia",
        "kind": "research",
        "language": "en",
        "dialect": None,
        "url": "https://en.wikipedia.org/wiki/Achomi_people",
        "note": ("Wikipedia article on the Achomi people: homeland in "
                 "Irahistan/Larestan (Lar, Bastak, Khonj, Gerash, "
                 "Eshkanan, Galehdar), population estimate ~500,000–1,000,000, "
                 "documented diaspora in GCC countries (Bahrain, Kuwait, "
                 "UAE, Qatar, Oman, Saudi Arabia) and notable presence in "
                 "Shiraz. Languages: Achomi, Farsi, Gulf Arabic."),
        "selector": "div#mw-content-text",
    },
]


def extract_text(path: Path, selector: str) -> str:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    node = soup.select_one(selector)
    if node is None:
        node = soup.body or soup
    # strip scripts/styles/nav noise
    for tag in node.select("script, style, noscript, nav, footer, header"):
        tag.decompose()
    return node.get_text("\n", strip=True)


def main() -> int:
    db = SessionLocal()
    created = skipped = 0
    try:
        dialects = {d.name: d for d in db.query(Dialect).all()}
        for src in SOURCES:
            html = SRC / src["file"]
            if not html.exists():
                print(f"MISSING {src['file']} — skipped")
                continue
            if db.query(Document).filter(Document.title == src["title"]).first():
                print(f"SKIP (exists) {src['title'][:60]}")
                skipped += 1
                continue
            text = extract_text(html, src["selector"])
            dialect = dialects.get(src["dialect"]) if src["dialect"] else None
            db.add(Document(
                title=src["title"],
                kind=src["kind"],
                language=src["language"],
                dialect_id=dialect.id if dialect else None,
                description=(f"{src['note']}\nSource URL: {src['url']}\n"
                             f"Archived HTML: data/sources/web/{src['file']}"),
                transcription=text,
                access_level=AccessLevel.public,
                consent_status=ConsentStatus.granted,
                verified=False,
            ))
            created += 1
            print(f"OK {src['title'][:60]}: {len(text)} chars")
        db.commit()
        print(f"created={created} skipped={skipped}")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
