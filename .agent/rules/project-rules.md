---
trigger: always_on
---

# Project Rules — ayurveda-retrieval

## Source of Truth
- Read `docs/spec.md` and `docs/plan.md` before implementing features or writing documentation.
- Treat `docs/proposal/` as the baseline academic proposal; do not modify files inside `docs/proposal/`.
- Keep `docs/report/` and `docs/slides/` strictly aligned with verified code in `src/` and logged results in `experiments/log.md`. Never invent, estimate, or carry over placeholder metrics as final results.

## Folder Boundaries
- `src/`: Core retrieval, preprocessing, normalization, and evaluation code (Python).
- `tests/`: Automated unit and smoke tests for every feature slice.
- `data/eval/`: Evaluation queries and ground-truth labels. Do not overwrite curated eval sets without explicit approval.
- `experiments/log.md`: Append-only log of experiment configs, dataset versions, and exact evaluation metrics.
- `docs/ai-use.md`: Log significant AI-assisted design, code, or drafting changes when requested.

## Coding & Workflow Standards
- Use Python with clean, modular functions, type hints, and clear docstrings.
- Build in small vertical slices: implement one feature, add a test in `tests/`, run it, and log verified outputs in `experiments/log.md`.
- Do not install heavy new dependencies or change the retrieval architecture in `docs/spec.md` without flagging it first.
- Keep diffs minimal and focused on the current task; avoid unrequested refactoring of unrelated files.