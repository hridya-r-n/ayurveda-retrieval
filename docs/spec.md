# System Specification — `ayurveda-retrieval`

> **Status:** Updated baseline derived from `docs/proposal/` and verified against the ingested `sarit-corpus` artifacts (`data/raw/`, `data/processed/`, `src/prototypes/`, `experiments/preliminary/`).
> **Policy:** Unspecified design decisions remain marked `TBD` rather than assumed. Source proposal files are read-only baselines.

---

## 1. Project Overview & Problem Statement

Classical Ayurvedic formulations (*yogas*) are recorded in Sanskrit texts such as the *Caraka Saṃhitā*, *Siddhayoga*, and *Cakradatta*, linking each formulation to diseases, symptoms, ingredients, preparation methods, dosage, and contraindications. Practitioners searching for yogas by disease, symptom, ingredient, regional term, or half-remembered name currently have to search these texts manually because printed indexes require exact terms and general search engines do not handle Sanskrit morphology, *sandhi*, long compounds, non-standard Romanized spellings (e.g., `ashwagandha` vs. `aśvagandhā`), or synonyms including Malayalam terms used in Kerala practice. This project builds a web-based, Sanskrit-aware, knowledge-graph-backed hybrid retrieval system that accepts Roman-script queries and returns ranked matching yogas with full formulation details in both Devanagari and Roman script along with classical source references. The system is strictly a reference tool and does not provide medical advice or prescriptions.

---

## 2. MVP Scope

### In Scope
- **Structured dataset extraction** from open-access TEI-XML classical Sanskrit texts in the SARIT corpus (*Siddhayoga*, *Cakradatta*, *Caraka Saṃhitā*), starting with a parsing check of all three to select the core text.
- **Sanskrit preprocessing & normalization**: transliteration normalization into one internal canonical form, *sandhi* and compound handling (evaluating `ByT5-Sanskrit`), and fuzzy matching for variably spelled Romanized queries.
- **Entity extraction & synonym mapping**: identifying disease, symptom, and ingredient terms, and building a synonym and spelling-variant list (including Malayalam terms) with Ayurvedic practitioner input.
- **Knowledge graph construction (Neo4j)**: modeling yogas and linked entities (`Yoga`, `Disease`, `Symptom`, `Ingredient`, `Dosage`, `Contraindication`), with practitioner validation on a sample of the graph.
- **Hybrid retrieval pipeline**: combining keyword search (BM25 or database full-text — `TBD`), fuzzy string matching, and graph traversal with a weighted ranking step.
- **Web interface (Python / Django)**: English UI accepting Roman-script queries (disease, symptom, ingredient, Malayalam term, English term, or partial yoga name) and displaying ranked results with Devanagari + Roman script text and classical source references.
- **Evaluation & testing**: unit tests, comparison against a plain keyword-search baseline (`Recall@K`, `MRR`, `Hits@K`), component ablation studies (fuzzy matching, compound handling, graph), and usability feedback from an Ayurvedic practitioner.

### Explicitly Out of Scope (for MVP)
- **Medical advice / prescribing / clinical decision automation**: the system is a classical-text reference tool only.
- **Generative / RAG plain-language summaries**: noted in the proposal as an *optional future addition*, to be considered later only if evaluation shows it does not reduce factual accuracy.
- **LLM fine-tuning (SFT/DPO) or heavy GPU GraphRAG pipelines** (discussed in Literature Review only, not part of proposed system).
- **Multi-round conversational QA / complex reasoning / dialogue management** (not proposed).
- **Dense neural embedding retrieval / Sentence Transformers** (e.g., `all-MiniLM-L12-v2` appears only in Literature Review paper #2, not in the proposed architecture; `TBD` if revisited later).
- **UMLS / Western biomedical ontology mapping** (explicitly noted in Literature Review paper #4 as poorly covering non-Western medical concepts).
- **Non-SARIT texts, scanned OCR ingestion, or multi-modal input** (not proposed).

---

## 3. Input & Output Contract

### Inputs (Queries)
The user enters a text query in an English web interface using Roman script:
- **Romanized Sanskrit terms** with variable spelling / diacritics (e.g., `ashwagandha`, `aśvagandhā`).
- **Disease / indication** names or **symptom** keywords.
- **Ingredient** names.
- **Malayalam terms** used in Kerala practice (script format: `TBD` — proposal mentions "Malayalam term in Roman script" and "Malayalam-term queries").
- **English terms** (listed in Expected Outcomes; exact mapping mechanism: `TBD`).
- **Partial yoga names** (half-remembered part of a formulation name).
- **Partial verse queries**: **Not specified in `docs/proposal/`** — marked `TBD` (proposal specifies partial *yoga name*, not partial *verse* text).
- Query constraints (max length, multi-term combinations, boolean/field filters, language detection, diacritic stripping rules): `TBD`.

### Outputs (Ranked Formulation / Yoga Results)
Returns a ranked list of matching *yoga* records, where each result contains:
| Output Field | Script / Format | Status |
|---|---|---|
| Yoga name | Devanagari and Roman script (exact Roman scheme `TBD`) | Specified |
| Indications (disease or condition) | `TBD` (Sanskrit/Devanagari/Roman/English representation unspecified) | Specified |
| Symptoms | `TBD` | Specified |
| Ingredients | `TBD` | Specified |
| Preparation method | `TBD` | Specified |
| Dosage | `TBD` | Specified |
| Contraindications | `TBD` | Specified |
| Classical source reference (source text & verse reference) | `TBD` (exact citation format unspecified) | Specified |
| Sanskrit verse text | Devanagari and Roman script | Specified |
| Ranking score / matched component breakdown | `TBD` | Unspecified |
| Reference-only / no-medical-advice disclaimer | English UI notice (exact wording `TBD`) | Specified |

- API/response serialization format (HTML-only vs. JSON REST endpoint), pagination, default `K`, empty-result behavior, and missing-field display rules: `TBD`.

---

## 4. Data & Schema

### Source Datasets
- **Corpus:** SARIT corpus of open-access, digitized classical Sanskrit texts in **TEI-XML** format, verified in `data/raw/` (gitignored):

| File | Size (bytes) | Title / Author | Script | `div` | `<lg>` | `<l>` | `<p>` | `<note>` | `<pb>` | Notable Parsing Traits |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| `siddhayoga.xml` | 1,118,677 | *Vṛndamādhavāparanāmā Siddhayoga* (Vṛnda) | Devanagari | 81 (80 unique `n`) | 3,743 | 7,697 | 37 | 0 | 665 | Cleanest verse-grouped Devanagari structure; minimal prose |
| `cakradatta.xml` | 1,456,360 | *Cakradatta* (Cakrapāṇidatta) | Devanagari | 78 (`1–78`) | 4,708 | 11,277 | 1 | 0 | 646 | Inline leading Devanagari verse digits (e.g., `१गुणत्रयविभेदेन…`); `<p>` is an editorial note |
| `carakasamhita.xml` | 3,554,317 | *Carakasaṃhitā* (Caraka) | IAST Roman | 136 (`level1`: 8, `level2`: 120, `level3`: 8) | 7,918 | 17,095 | 2,474 | 200 | 0 | Prose-heavy with nested *sthāna*/*adhyāya* hierarchy and inline locus prefixes (`Ca.1.1.3ab …`) |

- **Current parsed progress (`data/processed/siddhayoga_verses.csv`, generated by `src/prototypes/parse_siddhayoga.py`, UTF-8-SIG):**
  - **Columns:** `adhikara`, `verse_no`, `text` (lines within each `<lg>` joined with `" / "`).
  - **Size:** **3,743** verse groups across **80 unique adhikaras** (numeric IDs span `1–82`; numbers `40` and `76` are absent; `0` missing `adhikara`; `0` empty `text`).
  - **Data-quality findings:** `4` rows (`0.11%`) lack a trailing `verse_no` (Adhikāra `61`: 2, `5`: 1, `65`: 1); **`65` duplicate `(adhikara, verse_no)` pairs** (heaviest in Adhikāra `75`: `75.1` ×7, `75.2` ×7, `75.3` ×5) — therefore `(adhikara, verse_no)` alone cannot serve as a primary key without adding a sequential row/sub-index.
  - **Structure:** Lines per verse group: `1` (262), `2` (3,107; 83.0%), `3` (279), `4` (92), `5` (2), `6` (1). Verses per adhikara: min `8` (Adhikaras `13`, `29`), max `274` (Adhikara `1`), mean `46.79`, median `31.0`. Length: `35–301` chars (mean `95.0`, median `91.0`); `4–35` whitespace tokens (mean `12.9`, median `13.0`).
- **Core text selection:** *Siddhayoga* is the cleanest MVP core text based on the structural comparison above (consistent Devanagari verse groups and minimal prose vs. *Carakasaṃhitā*'s 2,474 prose paragraphs / IAST encoding and *Cakradatta*'s inline leading digits). *Cakradatta* and *Caraka Saṃhitā* parsing are planned subsequent extensions.
- **Unspecified corpus metadata:** Final extracted *yoga* record count (grouping verse groups into formulations), combined multi-text dataset size, exact SARIT commit hash, and redistribution license text: `TBD`.

### Repository Layout Under `data/`
Matches `.gitignore` (`data/raw/` and `data/processed/` are gitignored):
- `data/raw/` *(populated locally, gitignored)* — `siddhayoga.xml`, `cakradatta.xml`, `carakasamhita.xml`.
- `data/processed/` *(populated locally, gitignored)* — `siddhayoga_verses.csv`, `sample_deva.txt`, `sample_iast.txt`.
- `data/lexicon/` (`TBD` — not yet created) — synonym and spelling-variant lists (including Malayalam terms) curated with practitioner input.
- `data/eval/` *(exists as directory)* — evaluation queries and ground-truth relevance labels (curated eval sets must not be overwritten without explicit approval).

### Expected Record Fields (Tabular / Structured Yoga Dataset)
From the proposal's Methodology and Data set sections (exact column names, types, primary keys, nullability, and verse-to-yoga grouping rules are `TBD`):
1. `yoga_name` (exact column name `TBD`)
2. `indication` / diseases or conditions (`TBD`)
3. `symptoms` (`TBD`)
4. `ingredients` (`TBD`)
5. `preparation_method` (`TBD`)
6. `dosage` (`TBD`)
7. `contraindications` (`TBD`)
8. `source_text` (`TBD`)
9. `verse_reference` (chapter/*adhikara* and verse reference; exact format `TBD`)
10. Sanskrit text fields (Devanagari and Roman script forms; whether stored or generated on render: `TBD`)

### Knowledge Graph Schema (Neo4j)
- **Entity / Node labels specified in proposal:**
  - `Yoga`
  - `Disease`
  - `Symptom`
  - `Ingredient`
  - `Dosage`
  - `Contraindication`
- **Node properties, uniqueness constraints, and exact relationship types/directions** (e.g., yoga-to-disease, yoga-to-ingredient, synonym representation): `TBD`.
- **Neo4j version, deployment topology (local vs. container vs. cloud), and import scripts:** `TBD`.

---

## 5. Architecture & Pipeline

The proposal defines a five-component system mapped to the repository's `src/` and `tests/` boundaries. Working early prototypes are preserved in `src/prototypes/`; final modular production package layout under `src/` and `tests/` is `TBD`:

1. **Corpus & Data Extraction (`src/prototypes/parse_siddhayoga.py`; modular parser `TBD`)**
   - Parse SARIT TEI-XML files using `lxml`.
   - Extract chapter/*adhikara*, verse groups, and structured yoga records (adding a unique synthetic `record_id` to handle the 65 duplicate `(adhikara, verse_no)` keys and 4 unnumbered rows).
   - Compare structural quality across *Siddhayoga*, *Cakradatta*, and *Caraka Saṃhitā* (*Siddhayoga* selected as cleanest MVP source).

2. **Sanskrit Preprocessing, Normalization & Transliteration (`src/prototypes/prepare_sample.py`, `src/prototypes/make_variants.py`, `src/prototypes/test_dharma.py`; modular pipeline `TBD`)**
   - **Canonical internal script:** Convert Devanagari to **IAST** using `indic_transliteration.sanscript`.
   - **Spelling-insensitive ASCII folding (prototype in `src/prototypes/search_demo.py`):** `fold()` normalizes NFC lowercase text, maps `ṛ/ṝ→ri` and `ḷ→li`, strips `ṃ/ṁ/ḥ`, folds `ṅ/ñ/ṇ→n`, `ṭ→t`, `ḍ→d`, `ś/ṣ→s`, long vowels to short, `w→v`, `sh→s`, de-aspirates `kh/gh/ch/jh/th/dh/ph/bh`, maps `ai→e` and `au→o`, strips non-`[a-z]`, and collapses repeated characters.
   - **Sandhi & compound handling:** Preliminary tests using `dharmamitra_sanskrit_grammar` (`DharmamitraSanskritProcessor`, `mode="unsandhied"`, ByT5-Sanskrit-based analyzer) showed 4/20 blank + 1/20 truncated lines on full verses (`experiments/preliminary/seg_out.txt`), 1/20 empty + 1/20 truncated in `lemma_out.tsv`, and granularity sensitivity (`1/5` non-blank on full danda verses vs. `6/10` on half-verses and `6/10` on single longest words). Final model checkpoint, chunking strategy, compute requirements, and rule-based fallback: `TBD`.
   - Perform entity extraction (disease, symptom, ingredient terms; extraction method: `TBD`).
   - Apply synonym and spelling-variant mapping, including Malayalam terms, curated with an Ayurvedic practitioner (lexicon format and matching logic: `TBD`).

3. **Knowledge Graph Construction (`src/` — module path `TBD`)**
   - Load `Yoga`, `Disease`, `Symptom`, `Ingredient`, `Dosage`, and `Contraindication` nodes and relationships into **Neo4j**.
   - Support practitioner validation of a sample of the graph (sampling strategy and validation checklist: `TBD`).

4. **Hybrid Retrieval & Ranking (`src/prototypes/search_demo.py`; modular retriever `TBD`)**
   - **Keyword search:** Prototype uses exact/substring matching on folded tokens (`120` joined multi-token, `100 + 5 × exact_token_hits` all-token). Production lexical backend — **BM25** or database full-text search: `TBD`.
   - **Fuzzy matching:** Prototype uses `rapidfuzz.fuzz.partial_ratio >= 85` fallback for folded queries of length `>= 5` (tuned final threshold and multi-field matching: `TBD`).
   - **Graph-based search:** Neo4j traversal over yoga-entity relationships (Cypher templates and hop depth: `TBD`).
   - **Score fusion & ranking:** combine component scores with tuned weights (normalization formula, fusion equation, initial weights, and tuning protocol: `TBD`).
   - **Script conversion for display:** render Sanskrit text in both Devanagari and Roman script.

5. **Web Application Layer (Django; path `TBD`)**
   - Python / Django English web interface connecting user queries to the hybrid retrieval pipeline and rendering full yoga cards plus classical source references and reference-only disclaimer.
   - Django version, relational database (if any), frontend styling/JS stack, caching, and deployment target: `TBD`.

6. **Testing & Evaluation Hooks (`tests/` and `src/` — paths `TBD`)**
   - Unit tests for parsing, normalization/transliteration, *sandhi*/compound handling, synonym expansion, fuzzy matching, graph queries, and ranking.
   - Test runner (`pytest` vs. `unittest`) and CI setup: `TBD`.
   - Reproducible evaluation runner reading from `data/eval/` and appending exact metrics/configs to `experiments/log.md` (CLI/interface: `TBD`).

---

## 6. Evaluation Plan

- **Ground-Truth Dataset (`data/eval/`):**
  - Test queries sourced from an Ayurvedic practitioner where possible, ensuring clinical realism.
  - Exact number of queries, query-category breakdown (disease, symptom, ingredient, Malayalam term, English term, partial yoga name), relevance judgment scale (binary vs. graded), and file format: `TBD`.
- **Quantitative IR Metrics:**
  - `Recall@K` — fraction of relevant yogas retrieved in the top `K` results (`K` value(s): `TBD`).
  - `MRR` (Mean Reciprocal Rank) — rank quality of the first relevant result.
  - `Hits@K` — whether at least one relevant result appears in the top `K` (`K` value(s): `TBD`).
  - Target/pass thresholds: `TBD`.
- **Baseline Comparison:**
  - Plain keyword-search baseline over the same dataset without normalization, Sanskrit processing, or graph retrieval (exact baseline implementation — e.g., exact substring vs. raw BM25 vs. DB full-text: `TBD`).
- **Ablation Studies:**
  - Remove **fuzzy matching** to measure its contribution to Romanized query handling.
  - Remove **compound / *sandhi* handling** to measure its impact on recall.
  - Remove **graph-based retrieval** to measure the contribution of Neo4j relationships over text-only search.
  - (Optional additional ablation — synonym/Malayalam mapping: `TBD`.)
- **Qualitative / Domain Validation:**
  - Ayurvedic practitioner validation of a sample of the knowledge graph (sample size & scoring criteria: `TBD`).
  - Usability feedback from an Ayurvedic doctor on the web interface (protocol/instrument: `TBD`).
- **Experiment Tracking:**
  - Append all experiment configurations, dataset versions, baseline scores, ablation scores, and exact metrics to `experiments/log.md`.

---

## 7. Acceptance Criteria (MVP Checklist)

- [ ] **Parsing check completed:** SARIT TEI-XML parsing check executed for *Siddhayoga*, *Cakradatta*, and *Caraka Saṃhitā*; core text selection documented (selection criteria `TBD`).
- [ ] **Structured dataset built:** Machine-readable yoga records extracted containing yoga name, indications, symptoms, ingredients, preparation method, dosage, contraindications, and classical source/verse reference (dataset size target `TBD`).
- [ ] **Romanized normalization & fuzzy matching working:** Variably spelled Romanized Sanskrit inputs (e.g., `ashwagandha` / `aśvagandhā`) resolve to canonical internal representations and match via fuzzy retrieval (threshold `TBD`).
- [ ] **Sanskrit NLP & synonym layer working:** *Sandhi*/compound handling (including evaluation of `ByT5-Sanskrit`) and practitioner-informed synonym/variant mapping (including Malayalam terms) run cleanly in the pipeline.
- [ ] **Knowledge graph populated & sampled-validated:** Neo4j stores `Yoga`, `Disease`, `Symptom`, `Ingredient`, `Dosage`, and `Contraindication` nodes and links, with validation completed on a practitioner-reviewed sample (sample size `TBD`).
- [ ] **Hybrid retrieval implemented:** Pipeline combines keyword search, fuzzy matching, and graph-based retrieval with weighted ranking (weights & `K` `TBD`).
- [ ] **Django web app functional:** English web interface accepts Roman-script queries (disease, symptom, ingredient, Malayalam term, English term, partial yoga name), displays full yoga results in both Devanagari and Roman script with source references, and clearly states it is a reference tool only (no medical advice).
- [ ] **Automated tests passing:** Unit and smoke tests under `tests/` pass for parsing, normalization, retrieval components, and output formatting.
- [ ] **Evaluation & ablations logged:** Baseline comparison (`Recall@K`, `MRR`, `Hits@K`) and ablations (fuzzy matching, compound handling, graph retrieval) run against practitioner-sourced queries in `data/eval/` with exact verified results recorded in `experiments/log.md`.
- [ ] **Usability feedback collected:** Structured usability feedback obtained from an Ayurvedic practitioner.

---

## 8. Open Questions / TBDs

1. **Yoga record segmentation & multi-text scope:** How should the 3,743 *Siddhayoga* verse groups be segmented into discrete *yoga* records (1:1 vs. multi-verse groupings), what synthetic `record_id` scheme handles the 65 duplicate `(adhikara, verse_no)` keys and 4 unnumbered rows, and when are *Cakradatta* and *Caraka Saṃhitā* ingested?
2. **SARIT provenance & license:** Exact SARIT Git commit hash and redistribution license for `data/raw/` (URL noted on slide 13: `https://github.com/sarit/SARIT-corpus`).
3. **Display Romanization & Devanagari/Malayalam handling:** Prototype uses Devanagari → **IAST** (`indic_transliteration.sanscript`) → ASCII `fold()`. Confirm whether UI Roman output displays strict IAST, simplified Roman, or both; confirm Malayalam input script (Roman-only vs. Malayalam script too) and English-to-Sanskrit term mapping.
4. **Partial-verse queries:** Are partial *verse* queries in scope, or only partial *yoga name* queries as stated in the proposal?
5. **`ByT5-Sanskrit` / `dharmamitra_sanskrit_grammar` hardening:** Given 20% blank + 5% truncated outputs on full verses and 60% non-blank on half-verses/single words, what chunking strategy, model checkpoint, hardware target (CPU vs. GPU), and rule-based fallback will be adopted?
6. **Entity extraction & KG schema:** What method extracts diseases, symptoms, ingredients, dosage, and contraindications from verses? What are the exact Neo4j relationship types, directions, node properties, and uniqueness constraints?
7. **Keyword & fuzzy backends:** Will lexical retrieval use **BM25** or database full-text search (and which library/DB)? Should the prototype `rapidfuzz.fuzz.partial_ratio >= 85` threshold (and `fold()` rules) remain or be tuned against `data/eval/`?
8. **Hybrid scoring & ranking:** What score normalization, fusion formula, weights, and tuning procedure combine keyword, fuzzy, and graph scores? What are the default `K` and latency expectations?
9. **Evaluation details:** How many queries are in `data/eval/`, what are the exact `K` values for `Recall@K` and `Hits@K`, how is the "plain keyword-search baseline" strictly defined, and what numeric target thresholds define success?
10. **Optional RAG summary gate:** What exact factual-accuracy criteria determine whether an optional plain-language RAG summary module is ever added post-MVP?
11. **Web stack, versions & tooling:** Confirm Django version, frontend libraries, relational database (if any), Neo4j version & deployment mode (local/Docker/Aura), Python test runner (`pytest` vs. `unittest`), and report LaTeX compiler (local XeLaTeX vs. Overleaf).
12. **Sprint schedule:** Proposal specifies Scrum with two-week sprints and biweekly demos; exact sprint count and dates beyond the **28/12/2026 Initial Report** and **30/12/2026 Analysis & Design Report** are `TBD`.

---

## Alignment Notes (Other Repository Files — Read-Only Check)

- **`docs/proposal/` (PDF vs. DOCX):** Content is consistent except for minor formatting differences: the PDF starts numbering at `2. Introduction` through `9. References` (missing heading `1`) and mentions "the report and presentations are prepared in LaTeX" in Methodology, whereas the DOCX numbers `1. Introduction` through `8. References` and omits the LaTeX clause from Methodology.
- **`docs/plan.md`:** Currently empty — needs to be populated with the two-week Scrum sprint schedule, vertical slices, and milestones aligned to this spec.
- **`docs/ai-use.md`:** Currently empty — ready to log AI-assisted design/spec/code/drafting work when requested.
- **`docs/slides/` (`Ayurvedic-Formulation-Retrieval-Using-Sanskrit-NLP-and-Knowledge-Graphs.pptx`):** Broadly aligned with the proposal, with minor discrepancies to reconcile in a future edit:
  - Slide 8 pipeline diagram explicitly labels `Hybrid Retrieval (BM25 + Graph)` and `Django UI`, whereas the proposal keeps keyword search as `BM25 or database full-text`.
  - Slide 13 adds Reference `[6]` (`SARIT-corpus`, GitHub, Jun. 6, 2025, `https://github.com/sarit/SARIT-corpus`), which is absent from the proposal PDF/DOCX reference lists.
  - Slide 10 omits `LaTeX` under `Tools` (proposal lists `Git, LaTeX, VS Code`).
  - Slide 4 lists `ashwagandha, aśvagandha, ashvagandha` (duplicates `ashwagandha` and omits the final macron `ā` compared to the proposal's `ashwagandha` and `aśvagandhā`).
  - Slide 7 omits "Malayalam term" in step 1 of "How It Works" (though Slides 4 and 12 include Malayalam terms) and omits mention of the optional RAG summary module.
  - Slide 9 states the text with the "highest parsing quality" is chosen as the core dataset source, making explicit a criterion left implicit in the proposal ("chosen after a parsing check of all three").
  - Slide 12 heading states "Five concrete deliverables" while displaying four cards (omitting the proposal's fifth outcome: project report and research papers).
- **`README.md` / `experiments/log.md`:** `README.md` has only a single-line title (`Knowledge Graph` singular vs. proposal `Knowledge Graphs` plural); `experiments/log.md` is currently empty.
