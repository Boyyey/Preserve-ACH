# Achomi–Persian dictionary from the Telegram group

`telegram_to_dictionary.py` turns a Telegram export of the group «فرهنگ و زبان خومونی» (`result.json`) into a draft dictionary. It uses only the Python standard library.

```bash
python3 lexicon/telegram_to_dictionary.py result.json --out lexicon/output
```

## Output (`lexicon/output/`)

| File | Content |
|---|---|
| `achomi_dictionary.json` | Structured entries (schema below) |
| `achomi_dictionary.csv` | One row per entry; opens in Excel or LibreOffice (UTF-8) |
| `achomi_dictionary.md` | Readable dictionary, sorted in Persian alphabetical order with letter headings; words still without a meaning show «(معنی ثبت نشده)» |
| `needs_review.csv` | The few entries worth a second look (no meaning yet, meaning taken from replies, very long expressions), plus messages that could not be parsed. All of them are also in the dictionary |

## Entry schema

```json
{"id": "ach-00123", "headword": "بِزَلَه", "variants": [], "romanization": "bezelah",
 "type": "word | expression | proverb | food | custom",
 "senses": [{"persian": "درز یا فاصله خیلی کم", "literal": "", "notes": []}],   // always one merged meaning
 "sources": [{"message_id": 1234, "date": "2025-04-02"}], "review": []}
```

- **Romanisation:** kept only when the contributor wrote one, e.g. «( borm )».
- **Variants:** come from «… یا …» ("… or …").
- **Literal meaning:** comes from «معنی تحت اللفظی» ("literal meaning").
- **Repeated headwords** (same spelling without diacritics, same type) are merged into one entry with **one meaning**. Explanations that repeat each other (identical, contained in a longer one, or sharing most words) are reduced to the fullest one. Different but complementary explanations are joined with «؛».
- **Local games are left out:** messages tagged #بازی‌های محلی, and entries whose meaning describes a game or its rules. Words that merely mention a game (e.g. «مُچ», a bone used in a game) are kept.
- **Questions without a meaning** take the meaning from replies when one exists, and are flagged.

## Suggestions from the website

Contributors suggest new words and corrections in the «واژه‌نامه» tab, and adjudicators or admins moderate them under **Admin → Lexicon**. Approved suggestions:
- **On the website, right away:** they appear in the dictionary and the daily quiz.
- **After a re-import:** `import-lexicon` keeps website words and re-applies approved corrections.
- **For the generated dictionary and the book:** export them and append them to `manual_entries.tsv`:
  ```bash
  cd backend && python -m app.cli export-lexicon-suggestions --out ../lexicon/suggestions.tsv
  tail -n +2 ../lexicon/suggestions.tsv >> ../lexicon/manual_entries.tsv
  ```
  Corrections use `action` `correct` with `original_headword`.

## Manual additions and corrections

Use `manual_entries.tsv` (tab-separated: `headword`, `type`, `meaning`, `romanization`, `action`, `original_headword`). The dictionary script merges it in on every run, so changes survive regenerating from a new Telegram export.

- **New entry:** fill in `headword` and `type` (`word`, `expression` or `proverb`). Leave `meaning` empty if it is unknown; the entry then goes to the appendix of words without a meaning.
- **Mark an existing entry as unknown:** set `action` to `unknown`. This clears the meaning taken from the group, for example a comment like «نمیدونم» ("I don't know").

### Editorial corrections (`corrections.tsv`)

Larger editing passes (spelling with diacritics, merging duplicates, deleting entries, fixing meanings) go in `corrections.tsv`. The script applies it on every run, after everything else, in file order. Columns: `action`, `match`, `headword`, `meaning`, `variants`, `romanization`, `type`.

| action | effect |
|---|---|
| `fix` | The entries named in `match` become one entry. Several are separated by `\|`. Diacritics and spaces are ignored unless the name starts with `=`, which requires the exact spelling. Each filled column replaces the value; an empty column keeps it; `-` clears it. Without a `meaning`, the merged meanings are combined; `<longest>` keeps only the fullest one. |
| `delete` | Removes the matched entries. |
| `add` | Adds a new entry. |

- Variants are written `a \| b` and shown in brackets after the headword, e.g. «پِرِستوک (پِرِستوگ)».
- Rows that match nothing are printed as `WARNING` and listed in `needs_review.csv`.

### Publishing a new version to the website

`lexicon/achomi_dictionary.json` is the published copy that the server imports (`lexicon/output/` is not in git). After regenerating:
```bash
cp lexicon/output/achomi_dictionary.json lexicon/achomi_dictionary.json   # commit and push
# on the server:
git pull && cd backend && python -m app.cli import-lexicon ../lexicon/achomi_dictionary.json
```
Then rebuild the book on **Admin → Lexicon** (or run `python -m app.cli build-book`).
- Words added on the website and approved website corrections are kept.
- A website correction whose entry was renamed in `corrections.tsv` no longer finds that entry, so the editorial version wins.

Copy headwords from `achomi_dictionary.md`, not from the PDF. Text copied out of a PDF often comes out with its words in reverse order.

## Printable book (PDF)

`make_book.py` typesets `achomi_dictionary.md` as an A4 book, «فرهنگ اَچُمی – فارسی، گویش بلغانی». It contains:
- a cover, a title page and an imprint page;
- the contents, with page numbers;
- an introduction on the language, its origin, its dialects, and Bolghan and the Bolghani dialect;
- the dictionary in two columns with letter headings;
- the proverbs;
- an appendix of words still without a meaning.

```bash
pip install playwright pypdf reportlab      # and a local Google Chrome
python lexicon/make_book.py lexicon/output/achomi_dictionary.md --out lexicon/output/book
```

- **Typesetting:** Chrome typesets the Persian text with the Vazirmatn font (Farsi digits) from `frontend/node_modules`. Page numbers are stamped afterwards in Persian digits.
- **Editing:** change the title, compilers, edition or website in the `BOOK` block at the top of the script, and the introduction text in `intro_html()`.

## Book built by the website

Once the dictionary has been imported, admins can rebuild the book directly on the server, either on **Admin → Lexicon** or with `python -m app.cli build-book`:
- **Source:** it uses the website's lexicon (imported dictionary + approved new words, with all approved corrections applied), so `result.json` is not needed on the server.
- **Same typesetting:** it calls `make_book.build_book()`, the same code as the command line.
- **Download:** the latest edition is downloadable by everyone at `/api/public/book`.

## Daily quiz on the website

The platform shows 3 entries a day as open questions (just the word, to make visitors curious) and yesterday's 3 with their meanings. Each day's words are recorded, so re-importing a regenerated dictionary does not change today's or yesterday's words. Load the dictionary into the platform with:

```bash
cd backend && python -m app.cli import-lexicon ../lexicon/output/achomi_dictionary.json   # or .md
```

- **Excluded entries:** those without a meaning, or with a review flag, are left out of the quiz.

## Privacy and status

- The export (`result.json`) contains members' names and Telegram ids and is git-ignored. The dictionary keeps only message ids and dates, never names.
- The entries are community contributions, parsed automatically. Check them with the group, and ask the members before publishing.
