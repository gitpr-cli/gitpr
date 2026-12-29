## Completion Report — Rewrite the `gitpr review-pr` documentation in five languages and fix neighbor docs

### What was done
- Rewrote `docs/review-pr.{md,pt_br,pt_pt,es_es,fr_fr}.md` in place (372 lines each, CRLF) against the verified code/tests behavior: API-sourced diff, diff normalization (newline unification, reviewable-diff check, `collapse_binary_hunks`, Python-side smart excludes), `::diff-source::pr-<n>` + policy cache scope, recorded diff for `gitpr fix`, per-forge support (Azure DevOps refused), active policy resolution, baseline gate before the network with `[status]` alert annotations and the `🧾 Baseline:` line, risk assessment section in the `.txt` and risk context in the AI prompt (`include_history=False`), full report/warning/rejection tables, `--post-comment` publishing with the report-only gap note, shared `.gitpr.review.md` skill fallbacks, read-only MCP tool `review_remote_pr`, environment variables, and a final Related Documentation section with 9 relative links to the translated docs.
- Kept structural parity across the five languages (identical heading-level sequence of 29 headings, 106 table lines, 11 bullets, 9 code blocks per file; verified by `tests/unit/test_docs_translation_parity.py` and the scanner directly).
- Fixed stale statements in neighbor docs (all 5 languages where applicable): `risk-scoring.*` (`--review-pr` → `review-pr`), `ARCHITECTURE.*` (removed Azure DevOps from the review-pr forge list), `baseline-suppressions.*` (`gitpr review-pr` row rewritten to describe policy/baseline resolution, annotated alerts in report and comment, new-only risk scoring, zero-weight informational evidence, exit 1 on unusable baseline), `README.{md,pt_br,pt_pt,es_es}.md` (removed `, Azure DevOps` from the review-pr bullet), and `docs/testing-and-ci.*` ×5 (`gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY`).
- Included the pre-existing working-tree change in `.github/workflows/pr-review.yml` (`provider: 'deepseek'`, `api-key: ${{ secrets.DEEPSEEK_API_KEY }}`), validated against `action.yml:69-70` which already maps both provider env vars.
- Recorded the resumed-task decisions (workflow inclusion, `testing-and-ci` update, CRLF restoration) in the plan and survey facts files.
- No changes to `src/`, `templates/`, `langs/`, or tests. No `git add`, `git commit`, or `git push`.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| docs/review-pr.md | docs | Full rewrite of the English remote review documentation (372 lines, CRLF) |
| docs/review-pr.pt_br.md | docs | Rebuilt Portuguese (Brazil) translation with matching structure (CRLF) |
| docs/review-pr.pt_pt.md | docs | Rebuilt Portuguese (Portugal) translation with matching structure (CRLF) |
| docs/review-pr.es_es.md | docs | Rebuilt Spanish translation with matching structure (CRLF) |
| docs/review-pr.fr_fr.md | docs | Rebuilt French translation with matching structure (CRLF) |
| docs/risk-scoring.md | docs | Lines 13 and 87: `--review-pr` → `review-pr` |
| docs/risk-scoring.pt_br.md | docs | Lines 13 and 87: `--review-pr` → `review-pr` |
| docs/risk-scoring.pt_pt.md | docs | Lines 13 and 87: `--review-pr` → `review-pr` |
| docs/risk-scoring.es_es.md | docs | Lines 13 and 87: `--review-pr` → `review-pr` |
| docs/risk-scoring.fr_fr.md | docs | Lines 13 and 87: `--review-pr` → `review-pr` |
| docs/ARCHITECTURE.md | docs | Line 32: removed `, Azure DevOps` from the review-pr forge list |
| docs/ARCHITECTURE.pt_br.md | docs | Line 32: removed `, Azure DevOps` from the review-pr forge list |
| docs/ARCHITECTURE.pt_pt.md | docs | Line 32: removed `, Azure DevOps` from the review-pr forge list |
| docs/ARCHITECTURE.es_es.md | docs | Line 32: removed `, Azure DevOps` from the review-pr forge list |
| docs/ARCHITECTURE.fr_fr.md | docs | Line 32: removed `, Azure DevOps` from the review-pr forge list |
| docs/baseline-suppressions.md | docs | Line 70: corrected the `gitpr review-pr` row |
| docs/baseline-suppressions.pt_br.md | docs | Line 70: corrected the `gitpr review-pr` row |
| docs/baseline-suppressions.pt_pt.md | docs | Line 70: corrected the `gitpr review-pr` row |
| docs/baseline-suppressions.es_es.md | docs | Line 70: corrected the `gitpr review-pr` row |
| docs/baseline-suppressions.fr_fr.md | docs | Line 70: corrected the `gitpr review-pr` row |
| README.md | docs | Line 149: removed `, Azure DevOps` from the review-pr bullet |
| README.pt_br.md | docs | Line 148: removed `, Azure DevOps` from the review-pr bullet |
| README.pt_pt.md | docs | Line 148: removed `, Azure DevOps` from the review-pr bullet |
| README.es_es.md | docs | Line 148: removed `, Azure DevOps` from the review-pr bullet |
| docs/testing-and-ci.md | docs | Lines 43 and 47: `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY` |
| docs/testing-and-ci.pt_br.md | docs | Lines 43 and 47: `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY` |
| docs/testing-and-ci.pt_pt.md | docs | Lines 43 and 47: `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY` |
| docs/testing-and-ci.es_es.md | docs | Lines 43 and 47: `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY` |
| docs/testing-and-ci.fr_fr.md | docs | Lines 43 and 47: `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY` |
| .github/workflows/pr-review.yml | chore | Pre-existing working-tree change kept and validated: `provider: 'deepseek'`, `api-key` from `DEEPSEEK_API_KEY` |
| docs/plans/develop_natan/20261228_review_pr_docs_plansfacts.md | docs | Created/updated plan with verified facts, decisions and resume notes |
| docs/survey/20261228_review_pr_docs_surveyfacts.md | docs | Created/updated survey with discrepancy table and session decisions |
| docs/claude-code/reports/develop_natan/2026-12-28_review_pr_docs.md | docs | This completion report |

### Impact
- **Functionality:** None — documentation, workflow configuration and task records only; no runtime code changes.
- **Performance:** None.
- **Compatibility:** Documentation now matches the current CLI behavior (policy, baseline, risk, per-forge credentials, MCP tool); no API or migration changes. The workflow switch to DeepSeek requires the repository to have the `DEEPSEEK_API_KEY` secret configured.

### Next steps (if applicable)
- Update `src/config_schema.py:881`, whose help text still mentions `--review-pr` (out of scope for this docs-only task).
- Ensure `DEEPSEEK_API_KEY` is configured as a repository secret for `.github/workflows/pr-review.yml`.
- Historical ADRs (`docs/adr/0006-review-pr-subcommand.md`, `docs/adr/0011-risk-scoring-domain-structure.md`) were left untouched intentionally.
