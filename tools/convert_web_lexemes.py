#!/usr/bin/env python3
"""Convert supplementary web lexical sources into import JSON.

Sources (HTML snapshots preserved under data/sources/web/):
- Zosha Studios Achomi quizzes (quiz.zosha.net/achomi + /achomi/school):
  ~157 entries — Achomi word | romanization | English gloss.
  Secondary/community-level source; verified=false.
- Lengehbook «گویش اچمی» (lengehbook.ir/dialect-achomi): 7 Bloqi-dialect
  (Bandar Lengeh) Persian ↔ Achomi phrase pairs.

Output: data/imports/web_lexemes.json — {"rows": [...]} for
app.import_dataset / POST /api/import/lexemes.
"""
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "data" / "sources" / "web"
OUT = ROOT / "data" / "imports" / "web_lexemes.json"

AR_DIACRITICS = re.compile("[\\u064B-\\u0652\\u0670\\u0640]")


def clean(t: str) -> str:
    return AR_DIACRITICS.sub("", (t or "").replace("\xa0", " ").strip())


def zosha_rows() -> list[dict]:
    rows = []
    src = ("Zosha Studios Achomi vocabulary lists (quiz.zosha.net/achomi), "
           "basic Achomi (Larestani) — community level, needs expert review")
    for fname, tag in [("zosha_achomi_words.html", "common-100"),
                       ("zosha_achomi_school.html", "school")]:
        soup = BeautifulSoup((WEB / fname).read_text(encoding="utf-8"), "html.parser")
        for tr in soup.select("table tr"):
            cells = [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"])]
            if len(cells) < 3 or cells[0] in ("Achomi", "") or not re.search(r"[\u0600-\u06FF]", cells[0]):
                continue
            lemma, pron, eng = cells[0], cells[1] or None, cells[2] or None
            rows.append({
                "lemma": lemma,
                "dialect": "Achomi (general)",
                "transliteration": pron,
                "pos": None,
                "ipa": None,
                "persian_gloss": None,
                "english_gloss": eng,
                "etymology": f"zosha list: {tag}",
                "source": src,
                "verified": False,
            })
    return rows


def lengehbook_rows() -> list[dict]:
    soup = BeautifulSoup((WEB / "lengehbook_dialect_achomi.html").read_text(encoding="utf-8"), "html.parser")
    rows = []
    src = ("Lengehbook «گویش اچمی» dialect page (lengehbook.ir/dialect-achomi) — "
           "Bloqi dialect of Bandar Lengeh, community compiled, needs expert review")
    table = soup.find("table")
    if table is None:
        return rows
    for tr in table.find_all("tr"):
        cells = [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"])]
        if len(cells) < 2:
            continue
        persian, achomi = cells[0], cells[1]
        if not achomi or not re.search(r"[\u0600-\u06FF]", achomi):
            continue  # header row (زبان فارسی | گویش اچمی)
        rows.append({
            "lemma": achomi,
            "dialect": "Bloqi",
            "transliteration": None,
            "pos": "phrase",
            "ipa": None,
            "persian_gloss": persian or None,
            "english_gloss": None,
            "etymology": None,
            "source": src,
            "verified": False,
        })
    return rows


def main() -> int:
    rows = zosha_rows() + lengehbook_rows()
    # dedupe within this file by (lemma, dialect)
    seen, out = set(), []
    for r in rows:
        key = (r["lemma"], r["dialect"])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"rows": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {len(out)} rows to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
