# Plan Facts — ARCHITECTURE.md refresh (5 languages) and README recent-features update (5 languages)

- **Date:** 2026-12-24
- **Branch:** develop_natan
- **Task:** architecture_readme_refresh
- **Origin:** `/grill-with-docs` session (2 Q&A rounds, shared understanding confirmed) + approved plan

## Decisions (from the grill rounds)

| # | Question | Decision |
|---|----------|----------|
| 1 | ARCHITECTURE scope | Full refresh: Key Features, tech stack, full project tree, new sections for recent subsystems, fix the "in development" note, complete the docs index and reference all 35 ADRs |
| 2 | Architecture translations | Translate everything in structural parity (pt_br, pt_pt, es_es, fr_fr) and remove `"ARCHITECTURE"` from `_PARITY_EXCEPTIONS` |
| 3 | README recent implementations | Include all four: sub-issues (`--parent`/`--remove-from-projects`), `--pr` + fix 3 → 4 context engines, issue transfer (`issue-transfer` index row + `-is` mention), `gitpr metrics` command |
| 4 | README parity fixes | Fix all: fr_fr `review-pr` link/`--post-comment`; `code-review-ia` bullets in pt_pt/es_es/fr_fr; fr_fr stray blank line between demo and badge; `16` → `18` annotated tools + the two missing MCP rows |
| 5 | ARCHITECTURE section structure | Keep existing numbered sections 1–20 with fixes, append new sections 21–28, then Tech Stack, Project Structure, ADRs and Detailed Documentation |
| 6 | ADRs section | Link to `docs/adr/` + compact table `| ADR | Title |` with all 35 ADRs (same row count in every language) |

## Execution outline

1. **EN `docs/ARCHITECTURE.md`** — rewrite: Key Features (37 bullets), sections 1–20 fixed, new §21–28 (Fix subpackage, Remote PR Review, Atomic Commit Split, Release Engine, Issues Suite, Quality Pipeline & Layered Architecture, Usage Log/Demo/Badge, Editor Extension & GitHub Action), Tech Stack (14 rows), full Project Structure tree, ADR table (35 rows), Detailed Documentation (53 bullets + 4 tutorials).
2. **Translations** — `docs/ARCHITECTURE.{pt_br,pt_pt,es_es,fr_fr}.md` rewritten from EN with identical structure (English filenames kept in relative links; `langs` tree comments translated; §20 YAML block keeps the English comments).
3. **Parity test** — remove the `"ARCHITECTURE"` entry from `_PARITY_EXCEPTIONS` in `tests/unit/test_docs_translation_parity.py`.
4. **READMEs (5 files)** — `gitpr metrics` bullet; `-is` 4 context engines + `--pr` sub-bullet; `--parent`/`--remove-from-projects` bullet; cross-repository transfer bullet; `issue-transfer` index row; MCP `18 annotated tools` (EN) + missing rows in all tables; fr_fr `review-pr` link/`--post-comment`; fr_fr stray blank line; `code-review-ia` remote review mention in pt_pt/es_es/fr_fr.
5. **Verification** — structural signature, relative links and ADR row count of the 5 ARCHITECTURE files; docs parity / doc links / i18n test suites; README parity counts.
6. **Artifacts** — Completion Report, plan facts (this file), survey facts.

## Verification

- Structural signature of all 5 `docs/ARCHITECTURE*.md`: 36 headings, 53 table rows, 153 bullets, 4 fences — equal across EN/pt_br/pt_pt/es_es/fr_fr (486 lines each).
- Relative links in each ARCHITECTURE: 99 matches, all resolve (2 are `url` placeholders inside the backticked changelog format); 35 ADR rows per file; no stale markers (`12 tools`, `in development`, `v0.0.37`, `3 context engines`).
- `python -m pytest tests/unit/test_docs_translation_parity.py tests/test_doc_links.py tests/unit/test_auto_update_docs_parity.py tests/unit/test_check_ci_docs_parity.py tests/unit/test_marketplace_publishing_guide_docs_parity.py tests/unit/test_scm_multiforge_docs_parity.py tests/unit/test_project_config_seed_docs.py tests/test_i18n.py -q` → 54 passed.
- `python -m pytest tests/unit -q` → 29 passed.
- READMEs: 18 MCP tool rows in all 5; `issue-transfer` linked in all 5; `18 annotated tools` in EN, no `16 annotated tools`; `?lang=` link counts equal across translations (92 each: pt_br/pt_pt/es_es 87 → 92, fr_fr 86 → 92).
- No git commit/push/add performed (CLAUDE.md rule); changes left in the working tree (prior-task working tree changes preserved untouched).
