# Project Reports (`docs/report/`)

Shared modular LaTeX source for both upcoming S4 MCA Main Project submissions:

- **`initial_report.tex`** — **Initial Report** (Submission: **28/12/2026**)
  - Includes: Title Page, Acknowledgement, Abstract, TOC, Chapters 1–3 (`3.1–3.7`), and `11. REFERENCES`.
- **`analysis_design_report.tex`** — **Analysis and Design Report** (Submission: **30/12/2026**)
  - Includes: Title Page, Acknowledgement, Abstract, TOC, List of Tables, List of Figures, Chapters 1–3 (`3.1–3.9` with EDA figures & architecture diagram), Chapter 4 (`4.1–4.7` with Neo4j schema diagram), and `11. REFERENCES`.

## Shared Sections (`sections/`)
- `front_matter.tex` — Acknowledgement & Abstract
- `ch1_introduction.tex` — Chapter 1 (adapts Section 1.5 title automatically)
- `ch2_literature.tex` — Chapter 2 (5 IEEE papers, summary table, findings & gap)
- `ch3_system_analysis.tex` — Chapter 3 (toggled cleanly via `\ifanalysisdesign`)
- `ch4_system_design.tex` — Chapter 4 (`4.1–4.7` only; `4.8–4.10` deferred)
- `references.tex` — `11. REFERENCES` (5 IEEE DOIs + SARIT corpus GitHub reference `[6]`)

## Figures (`figures/`)
All PNGs (300 DPI) are generated from verified repository data (`EXP-001`, `EXP-002`):
- `corpus_comparison.png` — `<lg>` vs. `<p>` across the 3 SARIT TEI-XML corpora
- `siddhayoga_adhikara_dist.png` — Verse groups per adhikara (1–82; #40 and #76 absent)
- `siddhayoga_structure_eda.png` — Lines per verse group & Devanagari character length distribution
- `segmentation_completeness.png` — Preliminary `dharmamitra_sanskrit_grammar` output completeness
- `architecture_diagram.png` — Offline/online system architecture diagram
- `kg_schema_diagram.png` — Conceptual Neo4j schema (6 entity labels)

## Compiling
No local TeX compiler was found in `PATH`. Upload the `docs/report/` folder to **Overleaf** (or compile locally with `pdflatex` / `xelatex` — run twice so TOC/LOT/LOF/refs resolve):
```bash
pdflatex initial_report.tex
pdflatex initial_report.tex

pdflatex analysis_design_report.tex
pdflatex analysis_design_report.tex
```
*(Uses standard `inputenc`/`fontenc`/`lmodern` macros for Sanskrit diacritics so both `pdflatex` and `xelatex` work cleanly.)*
