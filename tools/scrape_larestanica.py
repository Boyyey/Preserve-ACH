#!/usr/bin/env python3
"""Scrape the Larestani Encyclopedia dictionary tables into import JSON.

Source: http://larestaniencyclopedia.blogspot.com — Lari (لارستانی) dictionary
with columns: ID | Lari word | pronunciation | Persian | English.
Community-compiled; marked verified=false pending expert review.

Output: data/imports/larestanica_lexemes.json
"""
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "imports" / "larestanica_lexemes.json"
PAGES = {
    "http://larestaniencyclopedia.blogspot.com/p/id-1-aa-essa-slow-gradual-soft-slowly_5.html": "alef",
    "http://larestaniencyclopedia.blogspot.com/p/blog-page_5.html": "ghein",
    "http://larestaniencyclopedia.blogspot.com/p/blog-page_1509.html": "feh",
}
SOURCE = "Larestani Encyclopedia dictionary (larestaniencyclopedia.blogspot.com), Lari section — community compiled, needs expert review"

AR_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670\u0640]")


def clean(t: str) -> str:
    return AR_DIACRITICS.sub("", (t or "").replace("\n", " ").strip())


def parse_page(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=60).read()
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for tr in soup.find_all("tr"):
        cells = [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"])]
        if len(cells) < 5:
            continue
        _id, word, pron, persian, english = cells[0], cells[1], cells[2], cells[3], cells[4]
        if not word or word.isdigit() or not re.search(r"[\u0600-\u06FF]", word):
            continue
        rows.append({
            "lemma": word,
            "dialect": "Lari",
            "transliteration": pron or None,
            "pos": None,
            "ipa": None,
            "persian_gloss": persian or None,
            "english_gloss": english or None,
            "etymology": None,
            "source": SOURCE,
            "verified": False,
        })
    return rows


def main() -> int:
    all_rows, seen = [], set()
    for url, letter in PAGES.items():
        try:
            rows = parse_page(url)
        except Exception as exc:
            print(f"FAILED {url}: {exc}", file=sys.stderr)
            continue
        kept = 0
        for r in rows:
            key = r["lemma"]
            if key in seen:
                continue
            seen.add(key)
            all_rows.append(r)
            kept += 1
        print(f"{letter}: {len(rows)} parsed, {kept} new")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"rows": all_rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {len(all_rows)} rows to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
