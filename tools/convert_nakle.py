#!/usr/bin/env python3
"""Convert the nakle-achomi Achomi–Persian dictionary dump into our import format.

Sources (all community-contributed, auto-parsed — marked verified=false):
- data/sources/achomi_dictionary_nakle.json  (1,538 entries, Telegram group «فرهنگ و زبان خومونی»)
- data/sources/manual.tsv                    (hand-curated additions, same project)
- data/sources/corrections.tsv               ('add' actions only; 'fix' merges skipped)

Output: data/imports/nakle_lexemes.json — {"rows": [...]} for /api/import/lexemes
or app.import_dataset.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources"
OUT = ROOT / "data" / "imports" / "nakle_lexemes.json"

SOURCE_DICT = "Achomi-Persian dictionary draft, Telegram group «فرهنگ و زبان خومونی», nakle-achomi project (needs expert review)"
SOURCE_MANUAL = "nakle-achomi manual_entries.tsv (community curated)"
SOURCE_CORRECTIONS = "nakle-achomi corrections.tsv 'add' rows (community curated)"

TYPE_TO_POS = {
    "word": "other",
    "expression": "phrase",
    "proverb": "phrase",
    "food": "other",
    "custom": "other",
}

AR_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670\u0640]")


def clean(text: str) -> str:
    return AR_DIACRITICS.sub("", (text or "").strip())


def senses_to_gloss(senses: list) -> str:
    parts = []
    for s in senses or []:
        fa = clean(s.get("persian", ""))
        if fa:
            parts.append(fa)
    return "؛ ".join(dict.fromkeys(parts))


def dedupe_key(lemma: str) -> str:
    return clean(lemma)


def main() -> int:
    rows = []
    seen = {}

    def add(lemma, translit, gloss_fa, gloss_en, pos, source):
        lemma = clean(lemma)
        if not lemma:
            return
        key = dedupe_key(lemma)
        if key in seen:
            return
        seen[key] = True
        rows.append({
            "lemma": lemma,
            "dialect": "Achomi (general)",
            "transliteration": (translit or "").strip() or None,
            "pos": TYPE_TO_POS.get(pos, "other") if pos else None,
            "ipa": None,
            "persian_gloss": gloss_fa or None,
            "english_gloss": gloss_en or None,
            "etymology": None,
            "source": source,
            "verified": False,
        })

    # 1. Main JSON dump
    data = json.loads((SOURCES / "achomi_dictionary_nakle.json").read_text(encoding="utf-8"))
    for e in data["entries"]:
        add(
            e.get("headword", ""),
            e.get("romanization", ""),
            senses_to_gloss(e.get("senses", [])),
            "",
            e.get("type"),
            SOURCE_DICT,
        )

    # 2. manual_entries.tsv: headword, type, meaning, romanization, action, original_headword
    with open(SOURCES / "manual.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            add(r.get("headword", ""), r.get("romanization", ""), r.get("meaning", ""), "", r.get("type"), SOURCE_MANUAL)

    # 3. corrections.tsv 'add' rows: action, match, headword, meaning, variants, romanization, type
    with open(SOURCES / "corrections.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if (r.get("action") or "").strip() != "add":
                continue
            add(r.get("headword", ""), r.get("romanization", ""), r.get("meaning", ""), "", r.get("type"), SOURCE_CORRECTIONS)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
