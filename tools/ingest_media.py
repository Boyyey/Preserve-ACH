#!/usr/bin/env python3
"""Ingest external media links and curated resource pages into the Library.

Adds Document records of kind="recording" (audio/video) or "research" whose
`description` carries the external URL — the Library page linkifies URLs,
so these appear as clickable media/resources without hosting the files.

Sources are real, publicly documented Achomi/Larestani media:
- YouTube: Achomi intelligibility video, Khodmoony TV channel (Larestani
  culture series, Mehregan Art Group), Shiraz University live talk.
- Instagram: same Shiraz talk (live recording).
- UBC Wiki: Larestani Language Knowledgebase (curated bibliography).
- gerishna.com: review of Mousavi's «60 گویش اچمی» dialect study.
- shayantadayon.blogspot.com: Achomi language overview post.

All verified=False — community review pending.

Run from backend/:  .venv/Scripts/python ../tools/ingest_media.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from bs4 import BeautifulSoup  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.models import AccessLevel, ConsentStatus, Document  # noqa: E402

WEB = Path(__file__).resolve().parent.parent / "data" / "sources" / "web"

MEDIA = [
    {
        "title": "Achomi (Larestani): Can Persian Speakers Understand It? — YouTube",
        "kind": "recording",
        "language": "en",
        "url": "https://www.youtube.com/watch?v=1SpcVsyB6nQ",
        "note": ("YouTube video comparing Achomi (Larestani) speech with "
                 "Persian — useful for hearing the mutual intelligibility gap."),
    },
    {
        "title": "Khodmoony TV — YouTube channel (Larestani culture series)",
        "kind": "recording",
        "language": "lrl",
        "url": "https://www.youtube.com/channel/UCyOOHrAIE2JSHhztZeqKlhQ",
        "note": ("YouTube channel of the «مجله تصویری خودمونی» series by "
                 "Mehregan Art Group (2012–): segments on Khodmooni "
                 "(Larestani) culture, traditions, food, wedding customs "
                 "and language. Documented by the UBC Larestani Language "
                 "Knowledgebase."),
    },
    {
        "title": "زبان اچُمی (لارستانی-خودْمونی) — گفتگوی زنده دانشگاه شیراز — YouTube",
        "kind": "recording",
        "language": "fa",
        "url": "https://www.youtube.com/watch?v=GFfzM11g_Yw",
        "note": ("Full recording of a live Instagram conversation on the "
                 "Achomi (Larestani-Khodmooni) language of Fars province, "
                 "by the History Scientific Association of Shiraz University "
                 "(Esfand 1400 / 2022). Instagram: "
                 "https://www.instagram.com/p/CZzX7Ouqkui/"),
    },
    {
        "title": "Larestani Language Knowledgebase — UBC Wiki",
        "kind": "research",
        "language": "en",
        "url": "https://wiki.prod.apps.ctlt.ubc.ca/Documentation:Larestani_Language_Knowledgebase",
        "note": ("Community-built knowledgebase collating linguistic and "
                 "cultural resources on Lārestāni (a.k.a. Lari, Khodmooni, "
                 "Achomi): texts, secondary sources, websites and videos."),
    },
]

DOCS = [
    {
        "title": "«درآمدی بر شصت گویش زبان اچمی» — بررسی کتاب (هفت‌برکه)",
        "kind": "research",
        "language": "fa",
        "file": "gerishna_60dialects_book.html",
        "url": "https://7berkeh.ir/archives/126563",
        "note": ("Review of Seyed Qotbeddin Mousavi's «An Introduction to "
                 "Sixty Achomi Dialects» (Nasim Badgir, 280pp, 1401/2022): "
                 "documents 60 Achomi-speaking settlements across Shiraz, "
                 "Kuhestanak, Kazeroon, Khonj, Juyom, Evaz, Gerash, "
                 "Larestan, Bastak, Lengeh, Juyom, Hajibaba, Gaobandi, Mehr, "
                 "Lamerd and Deir — the source of most atlas settlement pins."),
        "selector": "article",
    },
    {
        "title": "زبان‌ها و گویش‌های استان فارس ۱: زبان اچُمی — شایان تدایون",
        "kind": "research",
        "language": "fa",
        "file": "shayantadayon_achomi_fars.html",
        "url": "https://shayantadayon.blogspot.com/2022/03/blog-post.html",
        "note": ("Blog post on the Achomi (Larestani-Khodmooni) language of "
                 "Fars province with links to the Shiraz University live "
                 "talk (YouTube + Instagram)."),
        "selector": ".post-body, article, .entry-content",
    },
]


def extract_text(path: Path, selector: str) -> str:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    node = soup.select_one(selector) or soup.body or soup
    for tag in node.select("script, style, noscript"):
        tag.decompose()
    return node.get_text("\n", strip=True)


def main() -> int:
    db = SessionLocal()
    created = skipped = 0
    try:
        items = [("media", m) for m in MEDIA] + [("doc", d) for d in DOCS]
        for kind, src in items:
            if db.query(Document).filter(Document.title == src["title"]).first():
                skipped += 1
                continue
            if kind == "media":
                desc = f"{src['note']}\nExternal media: {src['url']}"
                text = None
            else:
                html = WEB / src["file"]
                text = extract_text(html, src["selector"]) if html.exists() else None
                desc = (f"{src['note']}\nSource URL: {src['url']}"
                        + (f"\nArchived HTML: data/sources/web/{src['file']}" if html.exists() else ""))
            db.add(Document(
                title=src["title"],
                kind=src["kind"],
                language=src["language"],
                description=desc,
                transcription=text,
                access_level=AccessLevel.public,
                consent_status=ConsentStatus.granted,
                verified=False,
            ))
            created += 1
            print(f"OK {src['title'][:70]}")
        db.commit()
        print(f"created={created} skipped={skipped}")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
