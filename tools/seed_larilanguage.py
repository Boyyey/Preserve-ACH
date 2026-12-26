#!/usr/bin/env python3
"""Scrape larilanguage.org linguistic descriptions into Document records.

The site is MuhammEd Ourang's Lari Language Archives — grammar/phonology/
morphology/syntax descriptions of Lari and its dialects. Public web content;
we store the text as transcription with source attribution, verified=false.

Run from backend/:  ../.venv/Scripts/python ../tools/seed_larilanguage.py
(or with DATABASE_URL set appropriately)
"""
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from bs4 import BeautifulSoup  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.models import AccessLevel, ConsentStatus, Document, Dialect  # noqa: E402

PAGES = {
    "Language and People": "https://larilanguage.org/lari-language/language-and-people/",
    "Studies on Lari Dialects": "https://larilanguage.org/studies-on-lari-dialects/",
    "Phonology": "https://larilanguage.org/phonology/",
    "Nouns": "https://larilanguage.org/nouns/",
    "Verbs": "https://larilanguage.org/verbs/",
    "Adjectives": "https://larilanguage.org/adjectives/",
    "Adverbs": "https://larilanguage.org/adverbs/",
    "Prepositions": "https://larilanguage.org/prepositions/",
    "Syntax": "https://larilanguage.org/syntax/",
    "About the Archive": "https://larilanguage.org/about/",
}

SOURCE_NOTE = (
    "Lari Language Archives (larilanguage.org) by MuhammEd Ourang — "
    "linguistic descriptions of Lari and its dialects. Public web content; "
    "text stored as transcription, needs expert review."
)


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=60).read()
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "form"]):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.body
    text = main.get_text("\n", strip=True) if main else ""
    # collapse excess blank lines
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return "\n".join(lines)


# Bibliographic references — metadata-only entries pointing at external sources.
BIBLIO = [
    ("Lari Basic Vocabulary (Larestani Studies 1)",
     "Kamioka, K. & Yamada, M. (1979), Institute for the Study of Languages and Cultures of Asia and Africa. 232 pp. Basic vocabulary of Lari.",
     "https://intlibrary.ir/download/lari-basic-vocabulary,-78898/"),
    ("Comparative Vocabulary of Khonji & Lari (Larestani Studies 2)",
     "Kamioka, K., Rahbar, A. & Hamidi, A. A. (1986). Comparative vocabulary of Khonji and Lari dialects.",
     "https://sites.google.com/site/soyouwanttolearnalanguage/languagee-books4"),
    ("The Khonji Dialect of Larestan",
     "Borjian, H. — Journal of Iranian Linguistics. Description of Khonj variety: phonology, noun phrases, verb inflection, ergativity.",
     "https://journals.ysu.am/JIL/article/view/11921"),
    ("A Descriptive Typological Analysis of Verbal Inflection in Larestani",
     "Shafaei, I. & Assi, S. M. (2021), Language Studies 12(1), 147-173. IHCS.",
     "https://languagestudy.ihcs.ac.ir/article_7034_1f50d0737a738a9ba3206543d1102cbc.pdf"),
    ("The Dialects of Lar (The State of Research)",
     "Overview of Lari dialects, South-Western New Iranian — Brill, Iranian Studies.",
     "https://brill.com/view/journals/ic/13/2/article-p335_9.xml"),
    ("A Reference Grammar of Aheli: A dialect of the Lari language",
     "UNSW thesis — reference grammar of the Aheli variety.",
     "https://unsworks.unsw.edu.au/entities/publication/a491971c-a4d0-47d6-b711-c8b64d4ac541"),
    ("Glottolog — Larestani (lari1253)",
     "Glottolog languoid entry: classification, dialect list, endangerment status.",
     "https://glottolog.org/resource/languoid/id/lari1253"),
    ("Endangered Languages Project — Lari",
     "ELP languoid page: dialects (Khonj, Gerash, Evaz, Lari, Bastak, Bikha), vitality, community resources.",
     "https://www.endangeredlanguages.com/node/39446"),
    ("Achomi language — Wikipedia",
     "Overview: name variants (Achomi/Lari/Larestani/Khodmuni), dialects, diaspora.",
     "https://en.wikipedia.org/wiki/Achomi_language"),
]


def main() -> int:
    db = SessionLocal()
    try:
        dialect = db.query(Dialect).filter(Dialect.name == "Lari").first()
        created = skipped = failed = 0
        for title, url in PAGES.items():
            full_title = f"Lari Language Archives — {title}"
            if db.query(Document).filter(Document.title == full_title).first():
                skipped += 1
                continue
            try:
                text = fetch_text(url)
            except Exception as exc:
                print(f"FAILED {url}: {exc}")
                failed += 1
                continue
            if len(text) < 200:
                print(f"TOO SHORT {url}: {len(text)} chars")
                failed += 1
                continue
            db.add(Document(
                title=full_title,
                kind="research",
                language="en",
                dialect_id=dialect.id if dialect else None,
                description=f"{SOURCE_NOTE}\nSource URL: {url}",
                transcription=text,
                access_level=AccessLevel.public,
                consent_status=ConsentStatus.granted,
                verified=False,
            ))
            created += 1
            print(f"OK {title}: {len(text)} chars")

        for title, desc, url in BIBLIO:
            full_title = f"Bibliography — {title}"
            if db.query(Document).filter(Document.title == full_title).first():
                skipped += 1
                continue
            db.add(Document(
                title=full_title,
                kind="research",
                language="en",
                dialect_id=dialect.id if dialect else None,
                description=f"{desc}\nExternal source: {url}",
                access_level=AccessLevel.public,
                consent_status=ConsentStatus.granted,
                verified=False,
            ))
            created += 1
            print(f"OK bib: {title}")
        db.commit()
        print(f"created={created} skipped={skipped} failed={failed}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
