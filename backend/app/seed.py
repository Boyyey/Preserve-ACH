"""Seed the corpus with documented dialect metadata.

IMPORTANT: Only genuinely documented data belongs here. Do not fabricate
Achomi lexical items — collect them from speakers/sources and mark them
verified only when confirmed. The seed currently contains dialect records and
a small set of *illustrative placeholder* lexemes marked verified=False and
source="placeholder" so the schema can be exercised end-to-end.
"""
import sys

from .database import Base, SessionLocal, engine
from .models import CommunitySite, Dialect, Lesson, Lexeme, PartOfSpeech

DIALECTS = [
    {"name": "Evazi", "region": "Evaz, Larestan County, Fars", "status": "vulnerable"},
    {"name": "Gerashi", "region": "Gerash County, Hormozgan", "status": "vulnerable"},
    {"name": "Lari", "region": "Lar, Larestan County, Fars", "status": "vulnerable"},
    {"name": "Khonji", "region": "Khonj, Larestan County, Fars", "status": "documented"},
    {"name": "Bastaki", "region": "Bandar Lengeh / Bastak region, Hormozgan", "status": "documented"},
    {"name": "Bikha", "region": "Bikah region, Hormozgan", "status": "documented"},
    {"name": "Bloqi", "region": "Bloqi & Amirabad quarters, Bandar Lengeh, Hormozgan", "status": "documented"},
    # Undifferentiated entries not yet assigned to a specific variety.
    {"name": "Achomi (general)", "region": "Achomi-speaking regions (unspecified variety)", "status": "documented"},
]

# (name, lat, lon, dialect_name, country, description)
# Approximate locations of communities associated with each variety.
# Coordinates are approximate; dialect areas are gradients, not boundaries.
# Gulf entries document the well-attested Achomi diaspora (Wikipedia: GCC
# countries Bahrain, Kuwait, UAE, Qatar, Oman, Saudi Arabia).
COMMUNITY_SITES = [
    # --- Iran: Lari ---
    ("Lar", 27.66, 54.33, "Lari", "Iran", "Lar — the historical and demographic centre of the Larestani language area."),
    ("Lamerd", 27.22, 55.35, "Lari", "Iran", "Lamerd — Larestan County."),
    ("Mehr", 27.55, 55.55, "Lari", "Iran", "Mehr — Larestan County."),
    ("Faryab", 28.03, 54.20, "Lari", "Iran", "Faryab — Larestan County."),
    ("Aheli", 27.57, 54.28, "Lari", "Iran", "Aheli — Larestan County."),
    ("Suq", 27.75, 54.35, "Lari", "Iran", "Suq (Soq) — Larestan County."),
    # --- Iran: Evazi ---
    ("Evaz", 27.79, 54.52, "Evazi", "Iran", "Evaz — centre of the Evazi variety."),
    ("Kuhestak", 27.46, 54.48, "Evazi", "Iran", "Kuhestak — Larestan County."),
    ("Dozar", 27.30, 54.20, "Evazi", "Iran", "Dozar — Larestan County."),
    ("Ashkanan", 27.80, 54.50, "Evazi", "Iran", "Ashkanan (Eshkanan) — Larestan County."),
    ("Galehdar", 27.90, 54.10, "Evazi", "Iran", "Galehdar — Larestan County."),
    # --- Iran: Gerashi ---
    ("Gerash", 27.65, 54.76, "Gerashi", "Iran", "Gerash — centre of the Gerashi variety."),
    ("Parstuban", 27.55, 53.95, "Gerashi", "Iran", "Parstuban — Gerash County."),
    ("Khami", 27.75, 54.90, "Gerashi", "Iran", "Khami — Gerash County (approximate)."),
    # --- Iran: Khonji ---
    ("Khonj", 27.96, 53.47, "Khonji", "Iran", "Khonj — centre of the Khonji variety."),
    ("Khamir", 27.95, 53.85, "Khonji", "Iran", "Khamir — Khonj County."),
    ("Banaruiyeh", 28.10, 53.45, "Khonji", "Iran", "Banaruiyeh — Khonj County."),
    ("Deh-now", 28.05, 53.60, "Khonji", "Iran", "Deh-now — Khonj County (approximate)."),
    # --- Iran: Bastaki ---
    ("Bastak", 26.71, 54.42, "Bastaki", "Iran", "Bastak — historical centre of the Bastaki variety."),
    ("Bandar Lengeh", 26.53, 54.87, "Bastaki", "Iran", "Bandar Lengeh — major coastal Achomi city."),
    ("Sirik", 27.70, 56.47, "Bastaki", "Iran", "Sirik — Bastak County."),
    ("Juyom", 27.85, 56.90, "Bastaki", "Iran", "Juyom — Bastak County."),
    ("Dayyeri", 26.90, 54.70, "Bastaki", "Iran", "Dayyeri — Bastak County."),
    ("Rostagi", 27.10, 54.50, "Bastaki", "Iran", "Rostagi — Bastak County."),
    ("Bikha", 26.95, 54.35, "Bastaki", "Iran", "Bikha (Bikah) — Bastak County."),
    ("Chah Dokht", 26.94, 55.87, "Bastaki", "Iran", "Chah Dokht — Bastak County."),
    ("Parzyun", 26.24, 56.20, "Bastaki", "Iran", "Parzyun — Bastak County."),
    ("Kuhestak-Bastak", 27.35, 56.95, "Bastaki", "Iran", "Kuhestak (Hormozgan) — Bastak County (approximate)."),
    # --- Iran: other notable Achomi presence ---
    ("Shiraz", 29.59, 52.58, "Achomi (general)", "Iran", "Shiraz — notable Achomi-speaking community per Wikipedia."),
    ("Bandar Abbas", 27.18, 56.27, "Achomi (general)", "Iran", "Bandar Abbas — coastal Iranian community."),
    ("Bushehr", 28.92, 50.82, "Achomi (general)", "Iran", "Bushehr — eastern Bushehr province Achomi presence."),
    # --- Iran: documented settlements (Mousavi, «60 گویش اچمی», 2022) ---
    # Coordinates approximate; county-level precision only.
    ("Nodan", 30.52, 52.02, "Achomi (general)", "Iran", "Nodan — Kuhestanak County, Fars (60-dialect study)."),
    ("Dosiran", 30.60, 52.12, "Achomi (general)", "Iran", "Dosiran — Kuhestanak County, Fars."),
    ("Samghan", 30.45, 51.95, "Achomi (general)", "Iran", "Samghan — Kuhestanak County, Fars."),
    ("Dikank", 30.55, 52.18, "Achomi (general)", "Iran", "Dikank — Kuhestanak County, Fars."),
    ("Mahbudi", 29.55, 52.72, "Achomi (general)", "Iran", "Mahbudi — Kazeroon County, Fars."),
    ("Shekoft", 29.62, 52.55, "Achomi (general)", "Iran", "Shekoft — Shiraz County, Fars."),
    ("Kerebas", 29.58, 52.62, "Achomi (general)", "Iran", "Kerebas — Shiraz County, Fars."),
    ("Sabok", 29.68, 52.42, "Achomi (general)", "Iran", "Sabok — Shiraz County, Fars."),
    ("Karyan", 28.02, 53.52, "Khonji", "Iran", "Karyan — Khonj County."),
    ("Balqan", 27.92, 53.58, "Khonji", "Iran", "Balqan — Khonj County."),
    ("Ruydar", 27.95, 57.05, "Bastaki", "Iran", "Ruydar — Juyom County, Hormozgan."),
    ("Gilar", 27.82, 54.58, "Evazi", "Iran", "Gilar — Evaz County, Fars."),
    ("Kureh", 27.72, 54.42, "Evazi", "Iran", "Kureh — Evaz County, Fars."),
    ("Bidshahr", 27.92, 54.38, "Evazi", "Iran", "Bidshahr — Evaz County, Fars."),
    ("Fishur", 27.62, 54.28, "Evazi", "Iran", "Fishur — Evaz County, Fars."),
    ("Kahneh", 27.78, 54.62, "Evazi", "Iran", "Kahneh — Evaz County, Fars."),
    ("Ard", 27.62, 54.82, "Gerashi", "Iran", "Ard — Gerash County."),
    ("Fedagh", 27.72, 54.88, "Gerashi", "Iran", "Fedagh — Gerash County."),
    ("Latifi", 27.72, 54.42, "Lari", "Iran", "Latifi — Larestan County."),
    ("Khur", 27.62, 54.22, "Lari", "Iran", "Khur — Larestan County."),
    ("Emadshahr", 27.52, 54.30, "Lari", "Iran", "Emadshahr — Larestan County."),
    ("Gaobast", 27.42, 54.15, "Lari", "Iran", "Gaobast — Larestan County."),
    ("Dehkuyeh", 27.80, 54.48, "Lari", "Iran", "Dehkuyeh — Larestan County."),
    ("Hormod Mehrkhuyi", 27.85, 54.05, "Lari", "Iran", "Hormod Mehrkhuyi — Larestan County."),
    ("Kermastaj", 27.55, 53.95, "Lari", "Iran", "Kermastaj — Larestan County."),
    ("Zahed Mahmoud", 27.60, 54.02, "Lari", "Iran", "Zahed Mahmoud — Larestan County."),
    ("Mardnu", 26.62, 54.52, "Bastaki", "Iran", "Mardnu — Bastak County."),
    ("Fotouiyeh", 26.82, 54.45, "Bastaki", "Iran", "Fotouiyeh — Bastak County."),
    ("Zangard", 26.52, 54.30, "Bastaki", "Iran", "Zangard — Bastak County."),
    ("Deheng", 26.62, 54.62, "Bastaki", "Iran", "Deheng — Bastak County."),
    ("Kouhkerd", 26.92, 54.48, "Bastaki", "Iran", "Kouhkerd — Bastak County."),
    ("Kouhiij", 27.02, 54.62, "Bastaki", "Iran", "Kouhiij — Bastak County."),
    ("Jenah", 26.42, 54.20, "Bastaki", "Iran", "Jenah — Bastak County."),
    ("Hengouiyeh", 26.72, 54.30, "Bastaki", "Iran", "Hengouiyeh — Bastak County."),
    ("Rostaq", 26.52, 54.88, "Bastaki", "Iran", "Rostaq — Lengeh County."),
    ("Guzayr", 26.62, 54.80, "Bastaki", "Iran", "Guzayr — Lengeh County."),
    ("Kouy-e-Boloki", 26.535, 54.875, "Bloqi", "Iran", "Kouy-e-Boloki — Bloqi quarter, Bandar Lengeh."),
    ("Lamzan", 26.42, 54.92, "Bastaki", "Iran", "Lamzan — Lengeh County."),
    ("Pedl", 26.32, 54.70, "Bastaki", "Iran", "Pedl — Lengeh County."),
    ("Tarm", 26.72, 57.25, "Achomi (general)", "Iran", "Tarm — Taheri County, Hormozgan."),
    ("Gehkom", 26.82, 57.05, "Achomi (general)", "Iran", "Gehkom — Taheri County, Hormozgan."),
    ("Bordstan", 27.35, 56.65, "Achomi (general)", "Iran", "Bordstan — Deir County, Hormozgan."),
    ("Buchir", 28.92, 51.62, "Achomi (general)", "Iran", "Buchir — Bushehr Province, Gaobandi region."),
    ("Hoshneiz", 28.82, 51.72, "Achomi (general)", "Iran", "Hoshneiz — Bushehr Province, Gaobandi region."),
    ("Behdeh", 28.85, 51.68, "Achomi (general)", "Iran", "Behdeh — Bushehr Province, Gaobandi region."),
    ("Gaobandi", 28.95, 51.55, "Achomi (general)", "Iran", "Gaobandi — Bushehr Province."),
    ("Milki", 28.72, 51.82, "Achomi (general)", "Iran", "Milki — Bushehr Province, Gaobandi region."),
    ("Fomstan", 28.80, 51.78, "Achomi (general)", "Iran", "Fomstan — Bushehr Province, Gaobandi region."),
    ("Dashti", 28.52, 51.42, "Achomi (general)", "Iran", "Dashti — Bushehr Province, Dashti County."),
    ("Setlu", 28.62, 51.32, "Achomi (general)", "Iran", "Setlu — Bushehr Province, Dashti County."),
    ("Keshkenar", 28.42, 51.52, "Achomi (general)", "Iran", "Keshkenar — Bushehr Province, Dashti County."),
    ("Asir", 27.62, 55.62, "Lari", "Iran", "Asir — Mehr County, Fars."),
    ("Khesht", 27.32, 55.42, "Lari", "Iran", "Khesht — Lamerd County, Fars."),
    ("Kal", 27.22, 55.28, "Lari", "Iran", "Kal — Lamerd County, Fars."),
    ("Deh-tal", 27.55, 54.35, "Lari", "Iran", "Deh-tal — Larestan County (approximate)."),
    ("Lagharan", 27.50, 54.20, "Lari", "Iran", "Lagharan — Larestan County (approximate)."),
    # --- Gulf diaspora (documented Achomi communities abroad) ---
    ("Dubai", 25.20, 55.27, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Abu Dhabi", 24.45, 54.38, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Sharjah", 25.35, 55.42, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Ras Al Khaimah", 25.79, 55.95, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Ajman", 25.40, 55.47, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Fujairah", 25.41, 56.33, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Al Ain", 24.21, 55.74, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Khor Fakkan", 25.34, 56.35, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Al Hamriyah", 25.48, 55.52, "Achomi (general)", "United Arab Emirates", "Achomi diaspora community — UAE."),
    ("Kuwait City", 29.38, 47.98, "Achomi (general)", "Kuwait", "Achomi diaspora community — Kuwait."),
    ("Ahmadi", 29.08, 48.08, "Achomi (general)", "Kuwait", "Achomi diaspora community — Kuwait."),
    ("Manama", 26.23, 50.58, "Achomi (general)", "Bahrain", "Achomi diaspora community — Bahrain."),
    ("Riffa", 26.13, 50.55, "Achomi (general)", "Bahrain", "Achomi diaspora community — Bahrain."),
    ("Muharraq", 26.26, 50.64, "Achomi (general)", "Bahrain", "Achomi diaspora community — Bahrain."),
    ("Doha", 25.29, 51.53, "Achomi (general)", "Qatar", "Achomi diaspora community — Qatar."),
    ("Al Wakrah", 25.17, 51.61, "Achomi (general)", "Qatar", "Achomi diaspora community — Qatar."),
    ("Al Khor", 25.68, 51.50, "Achomi (general)", "Qatar", "Achomi diaspora community — Qatar."),
    ("Dammam", 26.43, 50.10, "Achomi (general)", "Saudi Arabia", "Achomi diaspora community — Eastern Province, Saudi Arabia."),
    ("Khobar", 26.28, 50.20, "Achomi (general)", "Saudi Arabia", "Achomi diaspora community — Eastern Province, Saudi Arabia."),
    ("Hofuf", 25.38, 49.59, "Achomi (general)", "Saudi Arabia", "Achomi diaspora community — Al-Ahsa, Saudi Arabia."),
    ("Riyadh", 24.71, 46.68, "Achomi (general)", "Saudi Arabia", "Achomi diaspora community — Saudi Arabia."),
    ("Jeddah", 21.49, 39.19, "Achomi (general)", "Saudi Arabia", "Achomi diaspora community — Saudi Arabia."),
    ("Muscat", 23.59, 58.41, "Achomi (general)", "Oman", "Achomi diaspora community — Oman."),
    ("Sohar", 24.36, 56.70, "Achomi (general)", "Oman", "Achomi diaspora community — Oman."),
    ("Salalah", 17.02, 54.09, "Achomi (general)", "Oman", "Achomi diaspora community — Oman."),
    ("Duqm", 19.65, 57.70, "Achomi (general)", "Oman", "Achomi diaspora community — Oman."),
]

# Placeholder rows: clearly marked, unverified, to be replaced by real data.
PLACEHOLDER_LEXEMES = [
    # (lemma, transliteration, dialect_name, pos, persian_gloss, english_gloss)
    ("[example]", "[example]", "Evazi", PartOfSpeech.other, "مثال", "example placeholder"),
]


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for d in DIALECTS:
            if not db.query(Dialect).filter(Dialect.name == d["name"]).first():
                db.add(Dialect(**d))
        db.flush()

        by_name = {d.name: d.id for d in db.query(Dialect).all()}
        for name, lat, lon, dialect_name, country, desc in COMMUNITY_SITES:
            if not db.query(CommunitySite).filter(CommunitySite.name == name).first():
                db.add(CommunitySite(
                    name=name, latitude=lat, longitude=lon,
                    dialect_id=by_name.get(dialect_name),
                    country=country,
                    description=desc + " Coordinates are approximate.",
                    verified=False,
                ))
        for lemma, tr, dname, pos, fa, en in PLACEHOLDER_LEXEMES:
            did = by_name.get(dname)
            if did and not db.query(Lexeme).filter(Lexeme.lemma == lemma, Lexeme.dialect_id == did).first():
                db.add(Lexeme(
                    lemma=lemma, transliteration=tr, dialect_id=did, pos=pos,
                    persian_gloss=fa, english_gloss=en,
                    source="placeholder — replace with documented data",
                    verified=False,
                ))
        db.commit()

        # Academy: only publish lessons whose content is genuinely ready.
        # Language-content lessons stay unpublished until native-speaker and
        # linguist review — we never seed fabricated curriculum.
        if not db.query(Lesson).first():
            db.add(Lesson(
                title="Welcome to the Achomi Academy",
                level="beginner",
                order_index=0,
                summary="How this platform works and how to learn Achomi responsibly.",
                body_markdown=(
                    "# Welcome to the Achomi Academy\n\n"
                    "This academy will teach Achomi through documented, "
                    "community-reviewed material. Lessons draw vocabulary "
                    "directly from the linguistic corpus — every word carries "
                    "its dialect, source, and verification status.\n\n"
                    "## How to use it\n"
                    "1. Start with the **Knowledge Vault** dictionary to meet "
                    "words in context.\n"
                    "2. Use the **Voice Archive** to hear real speakers.\n"
                    "3. Check the **Dialects** page — Achomi has several "
                    "varieties (Evazi, Gerashi, Lari, Khonji, Bastaki, Bikha), "
                    "and none is more 'correct' than another.\n\n"
                    "Language lessons are being prepared with native speakers "
                    "and will appear here once reviewed."
                ),
                published=True,
            ))
            db.commit()
        print(f"Seeded {len(DIALECTS)} dialects.")
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
