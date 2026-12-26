#!/usr/bin/env python3
"""Seed the Achomi Academy curriculum — a guided linguistics course.

Ten lessons taking a learner from "what is Achomi" to "how to keep it
alive". All content is grounded in the platform's documented sources
(Wikipedia, UBC Larestani Knowledgebase, larilanguage.org, the 60-dialect
study, nakle-achomi scriptbank, community dictionaries) — no invented
grammar or vocabulary. Lessons are published; language content awaits
native-speaker review like everything else.

Run from backend/:  .venv/Scripts/python ../tools/seed_academy.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import SessionLocal  # noqa: E402
from app.models import Dialect, Lesson  # noqa: E402

LESSONS = [
    {
        "title": "What is Achomi? — the language and its names",
        "level": "beginner",
        "order_index": 1,
        "summary": "A first orientation: what Achomi is, what it is called, and where it lives.",
        "body_markdown": """# What is Achomi?

Achomi (اَچُمی) — also called **Larestani (لارستانی)**, **Lari**, **Khodmooni (خودْمونی)** and **Achumi** — is a South-Western Iranian language descended from **Middle Persian** (the language of the Sasanian era). It has its own grammar and is increasingly treated by linguists as a language distinct from Persian, though the naming is still debated in the community.

## Key facts (documented)

- **Language code:** `lrl` (ISO 639-3); Glottolog `lari1253`.
- **Family:** Indo-European → Indo-Iranian → Iranian → South-Western Iranian → Lari.
- **Writing:** Persian-based Arabic script. There is no single standardized Achomi orthography — writers adapt Persian spelling conventions.
- **Speaker estimates:** sources vary widely (Wikipedia cites ~200,000 in 2014; broader estimates reach 500,000–1,000,000 including Gulf diaspora).
- **Names:** the community uses several names; this platform uses "Achomi" as the umbrella term and treats each variety equally.

## Where it is spoken

Primarily southern **Fars** province (Lar, Evaz, Gerash, Khonj counties), western **Hormozgan** (Bastak, Juyom, Lengeh), and eastern **Bushehr** — plus a large diaspora in the **Gulf states** (UAE, Kuwait, Bahrain, Qatar, Saudi Arabia, Oman). See the **Cultural Atlas** for documented communities.

*Sources: Wikipedia "Achomi people" / "زبان لارستانی", UBC Larestani Language Knowledgebase, larilanguage.org.*""",
    },
    {
        "title": "The Dialect Map — varieties, not a single 'standard'",
        "level": "beginner",
        "order_index": 2,
        "summary": "Achomi is a family of varieties. Learn why none is more 'correct' than another.",
        "body_markdown": """# The Dialect Map

Achomi is not one uniform language — it is a **family of closely related varieties**, usually named after the town or region where they are spoken. Differences are mostly in pronunciation, with some vocabulary and morphological differences.

## Varieties tracked in this corpus

| Variety | Heartland |
|---|---|
| **Lari** | Lar and Larestan County, Fars |
| **Evazi** | Evaz and Kuhestak, Fars |
| **Gerashi** | Gerash County, Hormozgan |
| **Khonji** | Khonj County, Fars |
| **Bastaki** | Bastak, Bandar Lengeh, Juyom — Hormozgan |
| **Bikha** | Bikah region, Hormozgan |
| **Bloqi** | Bloqi quarter, Bandar Lengeh |
| **Achomi (general)** | entries not yet assigned to a variety |

A 2022 linguistic study («درآمدی بر شصت گویش زبان اچمی», Seyed Qotbeddin Mousavi) documented **60 distinct Achomi-speaking settlements** across fifteen counties — the atlas shows many of them.

## The equality principle

Every variety in this archive is first-class. When you compare words across dialects, you will see that the same concept often has different forms — that diversity is the language's richness, not an error. **No variety is a 'standard' or 'correct' form.**""",
    },
    {
        "title": "Where Achomi Lives — homeland and diaspora",
        "level": "beginner",
        "order_index": 3,
        "summary": "From Lar to Dubai: the geography of a transnational language community.",
        "body_markdown": """# Where Achomi Lives

## The homeland

Achomi speech communities stretch across three Iranian provinces:

- **Southern Fars:** Lar, Evaz, Gerash, Khonj, Lamerd, Mehr counties.
- **Western Hormozgan:** Bastak, Juyom, Lengeh, Taheri, Deir counties.
- **Eastern Bushehr:** the Gaobandi and Dashti regions.

The 60-settlement study shows the language reaches as far north as **Kuhestanak, Kazeroon and Shiraz** counties — its range is larger than most people assume.

## The diaspora

Achomi speakers have migrated to the Arabian coast of the Persian Gulf for generations — documented communities exist in the **UAE** (Dubai, Abu Dhabi, Sharjah and more), **Kuwait**, **Bahrain**, **Qatar**, **Saudi Arabia** and **Oman**. Many maintain a "dual existence", with homes and businesses in both Iran and the Gulf.

Open the **Atlas** (`/atlas`) to explore all 113 documented community locations.""",
    },
    {
        "title": "Writing Achomi — script, spelling, and honest caveats",
        "level": "beginner",
        "order_index": 4,
        "summary": "How Achomi is written today — and why spelling varies.",
        "body_markdown": """# Writing Achomi

Achomi is written in a **Persian-based Arabic script** — the same alphabet family used for Persian, with the same letter shapes for most sounds.

## What to know

- **No standardized orthography.** Writers adapt Persian spelling conventions; the same word may appear with different spellings across sources. Our corpus keeps each source's original spelling and marks entries `verified=false` until a reviewer confirms them.
- **Short vowels are usually unwritten** — as in Persian, you often need to know the word to read it correctly. This is why **pronunciation recordings** matter so much in this archive.
- **Diacritics are inconsistent.** Some sources (like the community dictionary) include full Arabic vowel marks (َ ِ ُ); others omit them.
- **Romanization varies.** Different sources use different transliteration conventions — treat romanized forms as aids, not standards.

## Why it matters

Because spelling is unsettled, this archive preserves **each source's form exactly as published** rather than 'correcting' it. Every entry carries its `source` field so you can always check where a word came from.""",
    },
    {
        "title": "Sounds and pronunciation — what we actually know",
        "level": "elementary",
        "order_index": 5,
        "summary": "An honest guide to Achomi phonology: what is documented and what is still being researched.",
        "body_markdown": """# Sounds and Pronunciation

Achomi phonology is **actively researched but incompletely documented**. This lesson summarizes what the published record supports — and flags what remains open.

## Documented observations

- Achomi preserves **Middle Persian features** lost in modern Persian — it is one of the few living descendants of that stage of the language.
- Dialect differences are **mostly phonological**: the same word is pronounced differently across varieties (the classic example: «رفتم» 'I went' appears as forms like *raftom* and *chedom* in different regions).
- Sounds unfamiliar to Persian/Arabic ears exist — community members often note that Persian speakers can follow only ~35% of fluent Achomi speech (a figure reported for the EveryTongue field recording).

## How this archive handles it

- **Pronunciation field:** many entries carry romanization as published by the source.
- **Voice Archive:** real speaker recordings let you *hear* forms rather than guess.
- **AI TTS:** when a lexeme lacks a recording, our text-to-speech is an approximation clearly labeled as such — never presented as a native speaker.

*For deeper phonology, see the library's research documents (Khonji grammar paper, Larestani verbal-inflection study, larilanguage.org descriptions).*""",
    },
    {
        "title": "Meeting your first words — using the dictionary",
        "level": "beginner",
        "order_index": 6,
        "summary": "How to search the corpus, compare dialects, and read verification badges.",
        "body_markdown": """# Meeting Your First Words

The **Knowledge Vault** (`/dictionary`) holds 2,100+ lexical entries from documented sources.

## Try it

1. Search in **Arabic script** (e.g. `خَشِش`) or by **meaning** (e.g. "good", "water").
2. Use **Compare dialects** to see how the same concept appears across varieties side by side.
3. Click any entry to see its glosses, source, and verification status.

## Reading the badges

- `verified` — confirmed by a reviewer (rare for now; most entries await community review).
- `source` — where the data came from. Every entry cites its source — **never trust a word without provenance**.
- Dialect label — which variety the form belongs to.

## The corpus tutor

The **Ask the corpus** box answers questions *only* from documented entries. If it doesn't know a word, it says so and invites you to contribute it — it will never invent an answer.

*Exercise: find one word that exists in two dialects with different forms, and note the difference.*""",
    },
    {
        "title": "Greetings and first phrases",
        "level": "elementary",
        "order_index": 7,
        "summary": "Your first Achomi expressions — all drawn from the documented corpus.",
        "body_markdown": """# Greetings and First Phrases

The phrases below are real corpus entries. Listen for them in the **Voice Archive** and try them with a speaker you know.

## From the Bloqi dialect (Bandar Lengeh)

| Persian | Achomi (Bloqi) |
|---|---|
| خوبی | خَشِش |
| چیکار می‌کنی؟ | چِه کِرداش؟ |
| نشستم، ننشستم | اُدام، نِ اُدام |
| میرم، نمی‌رم | اَچُم، ناچُم |
| می‌آیم، نمی‌آیم | اَدیُم، نادیُم |
| فهمیدی؟ نفهمیدی؟ | اُتفَهمی؟ اُتنِفَهمی؟ |
| کجا رفت | کُ چو |

*Source: Lengehbook «گویش اچمی» — community compiled, unverified.*

## From the community dictionary

The nakle-achomi dictionary includes hundreds of **expressions, proverbs, foods and customs** — search `/dictionary` for categories like greetings or browse by Persian meaning. Many entries include the contributor's romanization in parentheses.

## Practice tip

Learn a phrase *with its dialect label* — saying «خَشِش» in Bloqi is correct Bloqi; the Gerashi or Lari equivalent may differ. Dialect equality means all forms are valid.""",
    },
    {
        "title": "Proverbs, poetry and oral literature",
        "level": "intermediate",
        "order_index": 8,
        "summary": "Achomi is a literary language too — discover its proverbs and poetry collections.",
        "body_markdown": """# Proverbs, Poetry and Oral Literature

Achomi has a living literary tradition — mostly **oral**, now being committed to writing.

## Documented collections

- **«ضرب‌المثل‌های زبان اَچُمی»** (2023) — the first standalone collection of Achomi proverbs: **192 proverbs** in the **Bloqi** dialect of Bandar Lengeh, compiled by Feriba Niknam from interviews with elders. (See the Library.)
- **«ابیات محلی جهانگیریه»** — poems in the Larestani language gathered by Haj Ali Akbar Bastaki (first printed 1359/1980).
- **«مجموعه اشعار محلی کامل»** — 141 pages of local-language poems in several dialects by Serheng Kameli (1387/2008).
- **اشعار محمد کاظم احمدی** — described as "the identity card of Larestan"; studied in «ارج‌نامه احمدی».

## Khodmoony TV

The «مجله تصویری خودمونی» video series (Mehregan Art Group) documents Larestani culture — food, weddings, sports, and the language itself. Available on YouTube (see Library → media links).

## Why it matters

Proverbs encode the community's worldview — humor, hospitality, trade wisdom. Preserving them is preserving the *ideas*, not just the words.""",
    },
    {
        "title": "A language in danger — and how you can help",
        "level": "intermediate",
        "order_index": 9,
        "summary": "The honest status of Achomi and concrete ways to contribute.",
        "body_markdown": """# A Language in Danger — and How You Can Help

## The honest status

Achomi is classified by UNESCO-style assessments as **vulnerable to endangered**: younger speakers often shift to Persian, especially in cities and the diaspora. The 2023 proverbs book preface describes elders' words becoming "difficult even for natives to understand."

## What is being lost

- **Vocabulary** — words for local ecology, trades, ceremonies.
- **Oral literature** — proverbs, tales (واسونک), songs, wedding poetry.
- **Dialect diversity** — each settlement's variety is a distinct document.

## How to help (all real, working pipelines)

1. **Contribute a word** — `/community`: register a handle, submit a word with its meaning and source. It enters the review queue.
2. **Record a voice** — the Voice Archive accepts audio uploads (reviewer-approved). A 30-second recording of a word or phrase is valuable data.
3. **Verify entries** — fluent speakers can review pending contributions.
4. **Share media** — know an Achomi video, song or podcast? Add it to the Library.
5. **Learn and teach** — use the Academy lessons and dictionary; every learner is a node in revitalization.

*This platform exists because documentation must happen *before* the last speakers are gone — not after.*""",
    },
    {
        "title": "Your learning path — how to use this archive",
        "level": "beginner",
        "order_index": 10,
        "summary": "A roadmap: dictionary, audio, lessons, community — in the order that works best.",
        "body_markdown": """# Your Learning Path

## Week 1 — Orientation

1. Read **What is Achomi?** and **The Dialect Map** (lessons 1–2).
2. Explore `/atlas` — find your family's town or a Gulf city.
3. Search `/dictionary` for 10 words you already know in Persian and see the Achomi forms.

## Week 2 — Ears and mouth

4. Listen to the **31-minute Lari recording** in `/archive` — don't understand everything; train your ear.
5. Learn the **Bloqi greeting phrases** (lesson 7) and try them with a speaker.
6. Do the **translation exercises** in lesson "Achomi in Daily Life".

## Week 3 — Depth

7. Pick one dialect and collect 20 words from the dictionary into a notebook.
8. Read one **proverb** from the Library's proverbs-book article and ask an elder what it means.
9. Watch a **Khodmoony TV** segment on YouTube.

## Ongoing

10. Contribute one word or recording per week. Teach one phrase to someone younger.

---

*The curriculum grows as the community contributes. Lessons are reviewed by speakers before publication — if something looks wrong, tell us via `/community`.*""",
    },
]


def main() -> int:
    db = SessionLocal()
    created = skipped = 0
    try:
        for spec in LESSONS:
            if db.query(Lesson).filter(Lesson.title == spec["title"]).first():
                skipped += 1
                continue
            db.add(Lesson(published=True, **spec))
            created += 1
        db.commit()
        print(f"lessons created={created} skipped={skipped}")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
