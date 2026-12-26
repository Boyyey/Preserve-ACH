# Achomi script bank

The script bank builds Persian prompt-sentence banks from openly licensed parallel corpora and writes them in the platform's import format ([schema](schema/import.schema.json)). It uses only the Python standard library; FLORES+ also needs `huggingface_hub`.

```bash
cd scriptbank
python -m achomi_scriptbank build fleurs   --out banks/            # 1,856 sentences, CC BY 4.0
python -m achomi_scriptbank build fleurs   --out banks/ --audio-out ../deploy/source_audio   # + Persian audio
python -m achomi_scriptbank build tatoeba  --out banks/            # 8,205 with English, CC BY 2.0 FR
python -m achomi_scriptbank build tico19   --out banks/            # 3,050, CC0
python -m achomi_scriptbank build covost2  --out banks/ --cv-tsv ~/cv-corpus-fa/validated.tsv
python -m achomi_scriptbank build flores-plus --out banks/         # gated: accept terms on HF first
python -m achomi_scriptbank build village  --out selection/village-v1   # 200 short project-written sentences, CC0
python -m achomi_scriptbank build culture  --out selection/culture-v1   # 150 cultural sentences + target Achomi words, CC0
python -m achomi_scriptbank build talk     --out selection/talk-v1      # 300 everyday-conversation sentences, CC0
python -m achomi_scriptbank report banks/*.json
python -m achomi_scriptbank select banks/tatoeba-pes-eng.json banks/fleurs-fa-en.json banks/tico19-en-fa.json \
    --out selection/pilot-v1 --quota tatoeba-pes-eng=1500 fleurs-fa-en=600 tico19-en-fa=400 \
    --require-english --max-words 20          # tiers A,B by default, seed 13
```

**Each build:**
- Downloads the source into `.cache/`.
- Normalises the Persian text. The original is kept in `extra.persian_text_original`.
- Drops empty, non-Persian and duplicate rows, and reports how many were dropped.
- Adds orality features and a tier (`extra.orality`), and sets a default `priority`.
- Records licence, attribution and provenance in the `dataset` block.

`select` reads the files in the order you give them, and removes a sentence that already appeared in an earlier file. List the sources you want to win duplicates first. To attach topic labels (e.g. SIB-200) to FLEURS, pass `--categories file.csv` (columns `external_id,category`).

**Committed outputs:** `selection/pilot-v1/*.json` and `SELECTION.md`, the pilot set (2,500 prompts). Full banks (`banks/`) are reproducible and git-ignored.

**Adding a source:** write `achomi_scriptbank/sources/<name>.py` with an `INFO = DatasetInfo(...)` and a `build(cache) -> list[Item]`. Then register it in `__main__.py`. Check the licence first; see `../docs/SOURCE_DATASETS.md`.
