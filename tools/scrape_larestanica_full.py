#!/usr/bin/env python3
"""Full scrape of the Larestani Encyclopedia dictionary (all posts).

Source: http://larestaniencyclopedia.blogspot.com — Lari (لارستانی)
dictionary posts, each containing tables of entries:
  ID | Lari word | pronunciation | Persian | English.

Discovers every post URL via the Blogspot Atom feed (150 posts,
2011-12 -> 2014-03), scrapes each, dedupes by lemma.

Community-compiled; marked verified=false pending expert review.

Output: data/imports/larestanica_lexemes_full.json  ({"rows": [...]})
Post list snapshot: data/sources/larestanica_feed.json
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SITEMAP_URL = "http://larestaniencyclopedia.blogspot.com/sitemap.xml"
FEED_SNAPSHOT = ROOT / "data" / "sources" / "larestanica_sitemap.xml"
OUT = ROOT / "data" / "imports" / "larestanica_lexemes_full.json"
SOURCE = ("Larestani Encyclopedia dictionary (larestaniencyclopedia.blogspot.com), "
          "Lari section, full-post scrape — community compiled, needs expert review")

AR_DIACRITICS = re.compile("[\\u064B-\\u0652\\u0670\\u0640]")
UA = {"User-Agent": "Mozilla/5.0 (compatible; PreserveACH-research/1.0)"}


def clean(text: str) -> str:
    return AR_DIACRITICS.sub("", (text or "").replace("\xa0", " ").strip())


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def post_urls() -> list[str]:
    if FEED_SNAPSHOT.exists():
        xml = FEED_SNAPSHOT.read_text(encoding="utf-8")
    else:
        xml = fetch(SITEMAP_URL)
        FEED_SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        FEED_SNAPSHOT.write_text(xml, encoding="utf-8")
    return re.findall(r"<loc>([^<]+)</loc>", xml)


LABELS = {"واژه": "word", "تلفظ": "pron", "فارسی": "persian", "انگلیسی": "english"}


def entry_from_kv(table) -> dict | None:
    """Vertical key-value table: rows of (label, value)."""
    kv = {}
    for tr in table.find_all("tr"):
        cells = [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"])]
        if len(cells) < 2:
            continue
        label = cells[0].replace("(لارستانیکا)", "").strip()
        if label in LABELS:
            kv[LABELS[label]] = cells[1]
    word = kv.get("word")
    if not word or not re.search(r"[\u0600-\u06FF]", word):
        return None
    return {
        "lemma": word,
        "dialect": "Lari",
        "transliteration": kv.get("pron") or None,
        "pos": None,
        "ipa": None,
        "persian_gloss": kv.get("persian") or None,
        "english_gloss": kv.get("english") or None,
        "etymology": None,
        "source": SOURCE,
        "verified": False,
    }


def parse_page(url: str) -> list[dict]:
    soup = BeautifulSoup(fetch(url), "html.parser")
    rows = []
    # Format A: horizontal rows — ID | word | pron | persian | english
    for tr in soup.find_all("tr"):
        cells = [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"])]
        if len(cells) < 5:
            continue
        _id, word, pron, persian, english = cells[:5]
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
    if rows:
        return rows
    # Format B: one vertical key-value table per word
    for table in soup.find_all("table"):
        e = entry_from_kv(table)
        if e:
            rows.append(e)
    return rows


def main() -> int:
    urls = post_urls()
    print(f"{len(urls)} posts discovered")
    all_rows, seen = [], set()
    failures = []
    for i, url in enumerate(urls, 1):
        try:
            rows = parse_page(url)
        except Exception as exc:
            failures.append((url, str(exc)))
            print(f"[{i}/{len(urls)}] FAIL {url}: {exc}", file=sys.stderr)
            continue
        kept = 0
        for r in rows:
            if r["lemma"] in seen:
                continue
            seen.add(r["lemma"])
            all_rows.append(r)
            kept += 1
        print(f"[{i}/{len(urls)}] {len(rows)} parsed, {kept} new  ({url.rsplit('/',1)[-1]})")
        time.sleep(0.25)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"rows": all_rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {len(all_rows)} rows to {OUT}; failures={len(failures)}")
    for u, e in failures:
        print("FAIL", u, e, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
