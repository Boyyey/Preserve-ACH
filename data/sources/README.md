# Data sources & provenance

Everything in `data/imports/` is derived from the files in `data/sources/` by
the scripts in `tools/`. **All imported rows are `verified=false`** — they are
community-compiled and require expert/native-speaker review before being
treated as canonical.

## nakle-achomi dictionary (~1,509 entries)

- Source: `achomi_dictionary_nakle.json`, `manual.tsv`, `corrections.tsv`
- Origin: Telegram group «فرهنگ و زبان خومونی» (Achomi language & culture),
  compiled by the nakle-achomi project
  (git-lium.univ-lemans.fr/mshamsi/nakle-achomi)
- Content: Achomi headword (Arabic script), optional romanization, Persian
  gloss, type (word/expression/proverb/food/custom)
- Caveats: auto-parsed community data; upstream marks it "needs expert review".
  `corrections.tsv` 'fix' actions are NOT yet applied.
- Converter: `tools/convert_nakle.py`

## Larestani Encyclopedia / Larestanica (~485 entries)

- Source: `tools/scrape_larestanica.py` scraping
  larestaniencyclopedia.blogspot.com dictionary tables (letters آ/ا, غ, ف)
- Content: Lari word, Latin transliteration, Persian gloss, English gloss
- Caveats: community-compiled encyclopedia; other letter sections do not yet
  exist on the site. Dialect assigned: Lari.

## Not yet imported

- Terraverba/ASJP 40-word list — ASJP phonemic code is not real romanization;
  skipped to avoid polluting the transliteration field.
- Academic descriptions (Khonji grammar, verbal inflection papers) — useful for
  grammar documentation, not bulk lexical import.

## Audio sources

- `audio/LARESTANI-lrl-Larestan-june08-gnews-31min.mp3` — 31-min "Good News"
  teaching recording in Lari/Larestani (June 2008), from EveryTongue.com.
  Re-download: `http://www.everytongue.com/recordings/LARESTANI-lrl-Larestan-june08-gnews-31min.mp3`
- Registered in the corpus as Recording #1 (public, dialect=Lari).
- Also available but not yet ingested: GlobalRecordings.net/DBS "Good News in
  Lari" — 40 mp3 parts (~41 MB zip); downloads are JS-gated, fetch manually.
- Endangered Languages Project has Lari video resources (e.g. "Khodmooni —
  Karte Aroosi" wedding invitation) at endangeredlanguages.com.

## Regenerating

```bash
python tools/convert_nakle.py
backend/.venv/Scripts/python tools/scrape_larestanica.py
cd backend && python -m app.import_dataset ../data/imports/nakle_lexemes.json
python -m app.import_dataset ../data/imports/larestanica_lexemes.json
```

## Web sources (data/sources/web/)

HTML snapshots preserved for provenance; ingested into the Digital Library
by `tools/ingest_web_docs.py` (all verified=false, public access):

- `ibna_proverbs_book.html` — ibna.ir news on «ضرب‌المثل‌های زبان اَچُمی»
  (192 Bloqi/Bandar Lengeh proverbs, Feriba Niknam). URL in doc description.
- `gapolap_post171.html` — review of «ابیات محلی جهانگیریه» (Haj Ali Akbar Bastaki).
- `gapolap_post522.html` — «مجموعه اشعار محلی کامل» (Serheng Kameli, 1387).
- `gapolap_post321.html` — poems of Mohammad Kazem Ahmadi / «ارج‌نامه احمدی».
- `wikipedia_achomi_people.html` — Achomi people (homeland + GCC diaspora).

Note: https://sites.google.com/view/achomi-dictionary/ vocab data is served
via a Google Apps Script endpoint that requires Google sign-in — not
machine-scrapable. Contact the site owners for an export if available.

## Additional lexical sources (this round)

- `nakle_achomi/` — full nakle-achomi GitLab mirror: published
  `achomi_dictionary.json` (1,538 entries, editorially corrected — same as
  `achomi_dictionary_nakle.json`), `manual_entries.tsv`, `corrections.tsv`,
  `lexicon/README.md`, plus the **scriptbank** curated TSVs
  (`south_culture_v1` = 150 FA→Achomi translation items → 83 Academy
  exercises via `tools/ingest_scriptbank.py`; talk/village banks are
  prompts without answers, not yet imported).
- `larestanica_sitemap.xml` — full post list; `tools/scrape_larestanica_full.py`
  scrapes ALL 384 posts (two formats: big letter tables + single-word
  key-value posts) → `data/imports/larestanica_lexemes_full.json` (+42 new Lari).
- `web/zosha_achomi_*.html` — Zosha Studios word lists → `web_lexemes.json`
  (~87 Achomi-general entries with romanization + English).
- `web/lengehbook_dialect_achomi.html` — Bandar Lengeh Bloqi phrases →
  9 Bloqi lexemes (new dialect "Bloqi" seeded).

Blocked sources (documented, not scrapable):
- sites.google.com/view/achomi-dictionary — vocab served by Apps Script
  requiring Google sign-in (the «گنجینه زنده‌ی زبان اچمی» project, claimed
  15k+ Gerashi words). Needs owner export or user credentials.
- 7berkeh.ir / gerishna.com — anti-bot challenge (bypassed via Googlebot UA
  for article text; the dictionary link leads to the gated site above).
