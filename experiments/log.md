# Experiment Log — `ayurveda-retrieval`

Append-only log of verified dataset versions, parsing checks, preprocessing trials, and retrieval evaluation metrics. Never record placeholder or estimated metrics.

---

## EXP-001 — SARIT TEI-XML Corpus Audit & `siddhayoga_verses.csv` Verification
- **Date logged:** 2026-12-25 (artifacts ingested from `sarit-corpus.zip`)
- **Dataset paths:** `data/raw/{siddhayoga,cakradatta,carakasamhita}.xml`, `data/processed/siddhayoga_verses.csv`
- **Parser script:** `src/prototypes/parse_siddhayoga.py` (`lxml.etree`, UTF-8-SIG output)

### XML Corpus Comparison
| File | Size (bytes) | Title | Script | `div` | `<lg>` | `<l>` | `<p>` | `<note>` | `<pb>` |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| `siddhayoga.xml` | 1,118,677 | *Vṛndamādhavāparanāmā Siddhayoga* | Devanagari | 81 (80 unique `n`) | 3,743 | 7,697 | 37 | 0 | 665 |
| `cakradatta.xml` | 1,456,360 | *Cakradatta* | Devanagari | 78 | 4,708 | 11,277 | 1 | 0 | 646 |
| `carakasamhita.xml` | 3,554,317 | *Carakasaṃhitā* | IAST Roman | 136 (`8`/`120`/`8`) | 7,918 | 17,095 | 2,474 | 200 | 0 |

### `siddhayoga_verses.csv` Summary
- **Rows:** `3,743` | **Columns:** `adhikara`, `verse_no`, `text`
- **Unique adhikaras:** `80` (numeric IDs `1–82`; `40` and `76` absent)
- **Missing `adhikara`:** `0` | **Empty `text`:** `0` | **Missing `verse_no`:** `4` (`0.11%`: adhikaras `61` ×2, `5` ×1, `65` ×1)
- **Duplicate `(adhikara, verse_no)` keys:** `65` (max multiplicity: `75.1` ×7, `75.2` ×7, `75.3` ×5)
- **Lines per verse group (`/`-delimited):** 1: `262`, 2: `3,107` (`83.0%`), 3: `279`, 4: `92`, 5: `2`, 6: `1`
- **Verses per adhikara:** min `8` (Adhikaras `13`, `29`), max `274` (Adhikara `1`), mean `46.79`, median `31.0`
- **Character length:** min `35`, max `301`, mean `95.0`, median `91.0`
- **Whitespace tokens/row:** min `4`, max `35`, mean `12.9`, median `13.0`
- **Decision note:** *Siddhayoga* selected as cleanest MVP core text; synthetic `record_id` required to avoid colliding on the 65 duplicate `(adhikara, verse_no)` pairs.

---

## EXP-002 — Preliminary Sanskrit Segmentation & Lemmatization Audit
- **Date logged:** 2026-12-25 (existing outputs ingested from `sarit-corpus.zip`)
- **Dataset / Sample:** `data/processed/sample_iast.txt` (20 random *Siddhayoga* verse groups, `random.seed(7)` via `src/prototypes/prepare_sample.py`) and 5-verse subset (`58.78`, `2.23`, `27.12`, `53.6`, `34.4` via `src/prototypes/make_variants.py`)
- **Tool / Script:** `dharmamitra_sanskrit_grammar` (`DharmamitraSanskritProcessor`, `mode="unsandhied"` in `src/prototypes/test_dharma.py`)
- **Artifact files:** `experiments/preliminary/{seg_out.txt,seg_out_b1.txt,lemma_out.tsv,v_danda.txt,v_halves.txt,v_words.txt,o_danda.txt,o_halves.txt,o_words.txt}`

### Exact Observed Output Completeness
| Run / File | Input Count | Blank | Truncated | Usable / Non-Blank | Notes |
|---|---:|---:|---:|---:|---|
| `seg_out.txt` (`== seg_out_b1.txt`) | 20 full verses (IAST, dandas stripped) | 4 (`20.0%`) | 1 (`5.0%`, line 19: `kuryāt` only) | 15 (`75.0%`) | Blank indices: 3, 5, 9, 10 (0-based) |
| `lemma_out.tsv` | 20 full verses (IAST) | 1 (`5.0%`, row 5) | 1 (`5.0%`, row 9: 1 token `hanti_han_...`) | 18 (`90.0%`) | Row 5 analyzed column empty |
| `o_danda.txt` (`test_dharma.py`) | 5 full verses (with dandas) | 4 (`80.0%`) | 0 | 1 (`20.0%`) | Only verse 5 (`34.4`) returned output |
| `o_halves.txt` (`test_dharma.py`) | 10 half-verses | 4 (`40.0%`) | 0 | 6 (`60.0%`) | Improved completeness over full verses |
| `o_words.txt` (`test_dharma.py`) | 10 single longest words | 4 (`40.0%`) | 0 | 6 (`60.0%`) | Same completeness as half-verses |

- **Takeaway:** Raw full-verse segmentation exhibits substantial blank/truncated output failure rates; chunking (half-verse/clause level) and a fallback path are required before relying on neural sandhi splitting in retrieval. Formal linguistic accuracy (precision/recall vs. gold-standard sandhi splits) is **not yet measured (`TBD`)**.

---

## EXP-003 — Preliminary Spelling-Insensitive Search Smoke Demo
- **Date logged:** 2026-12-25 (existing output ingested from `sarit-corpus.zip`)
- **Dataset:** `data/processed/siddhayoga_verses.csv` (3,743 verse groups)
- **Script:** `src/prototypes/search_demo.py` (`indic_transliteration.sanscript` Devanagari → IAST + ASCII `fold()` + `rapidfuzz.fuzz.partial_ratio >= 85` fallback for `len(joined) >= 5`; exact match scores `120` joined / `100 + 5 × token_hits`)
- **Output artifact:** `experiments/preliminary/op.txt`

| Query | Folded Form | Hits Shown (`top=8`) | Match Type & Top Score |
|---|---|---:|---|
| `ashwagandha` | `asvaganda` | 8 | `exact` (`105`, `[70.24]`) |
| `vatha vyadhi` | `vatavyadi` | 5 | `exact` (`120`, `[22.90]`, `[46.14]`) |
| `kasa` | `kasa` | 8 | `exact` (`105`, `[1.36]`, etc.) |
| `mukhapaka` | `mukapaka` | 3 | `exact` (`100`, `[58.78]`, `[58.84]`, `[59.20]`) |

- **Note:** Qualitative smoke test only; **Recall@K, MRR, and Hits@K are not yet evaluated** (awaiting practitioner-curated ground-truth query set in `data/eval/`).
