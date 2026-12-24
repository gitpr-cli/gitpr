## Completion Report — ARCHITECTURE.md refresh (5 languages) and README recent-features update (5 languages)

### What was done
- Rewrote the canonical English `docs/ARCHITECTURE.md` (486 lines) to reflect the current codebase:
  - Key Features: 37 bullets covering every shipped command (`fix`, `review-pr`, `split`, `release`, `check`, `risk`, `policy`, `baseline`, `mentor`, `explain`, `tests generate`, `demo`, `badge`, editor extension and GitHub Action), Issues with **4 context engines** (`diff`, `-ht`, `-b`, `--pr`), native GitHub sub-issues (`--parent`, `--remove-from-projects`), cross-repository issue transfer, secret scanning, external SAST bridges and the MCP server (**18 tools**, 19 resources, 7 prompts).
  - Sections 1–20 kept with fixes (Skills list, local ledger §11 rewritten for SQLite sync ledger + `gitpr metrics`, MCP §13 with the 18 tool names, multi-forge §19 "in development" note removed, §20 project-local PR target).
  - New sections 21–28: Fix subpackage, Remote PR Review, Atomic Commit Split, Release Engine, Issues Suite, Quality Pipeline & Layered Architecture, Usage Log/Demo/Badge, Editor Extension & GitHub Action.
  - Updated Technology Stack (14 rows, incl. local SQLite ledger and CI artifacts), full Project Structure tree, new **Architecture Decision Records** section linking `docs/adr/` with a 35-row table (`ADR-0001`..`ADR-0035`), and completed the Detailed Documentation index (53 bullets + 4 tutorials).
- Rewrote the four translations `docs/ARCHITECTURE.{pt_br,pt_pt,es_es,fr_fr}.md` from the new EN, with an identical structural signature (36 headings, 53 table rows, 153 bullets, 4 code fences).
- Removed the `"ARCHITECTURE"` entry from `_PARITY_EXCEPTIONS` in `tests/unit/test_docs_translation_parity.py` (the exception is no longer real).
- Updated the five READMEs (`README.md` + 4 translations) for the recent implementations:
  - Added the `gitpr metrics` command bullet (local SQLite ledger; `export`, `bundle`, `merge`, `dashboard`, `migrate`, `prune`, `purge`; cost table env vars) with a docs link in each language.
  - `-is` bullet: **3 → 4 context engines**; added the retroactive PR sub-bullet (`gitpr -is --pr [number]`, link `issue-by-pr`).
  - Added the `-is --parent <N>` / `--remove-from-projects` bullet (link `sub-issues`) and the cross-repository issue transfer bullet (`issue.transfer_enabled` in `.gitpr/conf/gitpr.config.yml`, link `issue-transfer`).
  - MCP: `16 annotated tools` → `18 annotated tools` (EN) and the two missing rows (`get_baseline_status`, `get_usage_metrics`) added in all five READMEs; pt_pt/es_es/fr_fr tables also gained the previously missing `list_fix_candidates` and `review_remote_pr` rows (18 rows in every README).
  - Added the `issue-transfer` row to the documentation index in all five READMEs.
  - Parity fixes: `README.fr_fr.md` `review-pr` bullet now carries `--post-comment` and the `review-pr?lang=fr` link; removed the stray blank line between the `demo` and `badge` index rows in `README.fr_fr.md`; the `code-review-ia` index bullets in pt_pt/es_es/fr_fr now mention remote pull request review (`gitpr review-pr`); fixed the `-is` bullet connecting word in `README.es_es.md` (`ou` → `o`).

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| docs/ARCHITECTURE.md | docs | Full rewrite of the canonical architecture doc (486 lines) |
| docs/ARCHITECTURE.pt_br.md | docs | Full Brazilian Portuguese translation, structure-identical to EN |
| docs/ARCHITECTURE.pt_pt.md | docs | Full European Portuguese translation, structure-identical to EN |
| docs/ARCHITECTURE.es_es.md | docs | Full Spanish translation, structure-identical to EN |
| docs/ARCHITECTURE.fr_fr.md | docs | Full French translation, structure-identical to EN |
| tests/unit/test_docs_translation_parity.py | test | Removed the `"ARCHITECTURE"` entry from `_PARITY_EXCEPTIONS` |
| README.md | docs | `gitpr metrics`, 4 context engines + `--pr`, sub-issues and transfer bullets, `issue-transfer` index row, 18 MCP tools + 2 rows |
| README.pt_br.md | docs | Same updates in Brazilian Portuguese (`?lang=pt_br` links) |
| README.pt_pt.md | docs | Same updates in European Portuguese (`?lang=pt_pt` links); MCP table completed with 4 missing rows |
| README.es_es.md | docs | Same updates in Spanish (`?lang=es` links); MCP table completed with 4 missing rows |
| README.fr_fr.md | docs | Same updates in French (`?lang=fr` links); `review-pr` bullet link/`--post-comment`, stray blank line removed, MCP table completed |

### Impact
- **Functionality:** Documentation only — no runtime code changed. The `gitpr -is`, `gitpr metrics` and MCP documentation now match the shipped behaviour (4 context engines, 18 annotated tools).
- **Performance:** No impact.
- **Compatibility:** `docs/ARCHITECTURE*` structure changed (20 → 28 numbered sections, new ADR table and documentation index); `"ARCHITECTURE"` is no longer a documented parity exception. No API or CLI changes.

### Next steps (if applicable)
- Review and commit the working tree changes (no commit was made, per CLAUDE.md).
- Optional: `docs/gitpr-issue-option.md` (§1 "Triple Context Engine") and `docs/issue-tui-help.md` (§2 "Context Engines (3 Generation Modes)") still describe three engines, while the README and ARCHITECTURE now document four — updating those two docs would remove the last stale count.
