## Completion Report — Status Report v0.0.27

### What was done
- Created `docs/reports/relatorio_estado_v0.0.27.md` (new file, PT-BR, never overwriting older reports) from the structure of `relatorio_estado_v0.0.26.md`.
- Updated title/header to `v0.0.27 (2026-12-20)` and the cutoff-based "Novidades desta versão" bullets with the six items since 2026-11-15:
  - issue transfer between repositories (`GITPR_ISSUE_TRANSFER` / `issue.transfer_enabled`, `TransferIssueScreen`, GitHub GraphQL, GitLab REST, `origin_repo`);
  - retroactive issues from existing PRs (`gitpr -is --pr [N]`, 4th context engine, `PrPickerApp`, `record_in_registry=False`, `learn_more_doc`);
  - badge migration from shields.io to BadgeForge (`?logo=gitpr`, `plastic` style, new `_escape`, legacy marker);
  - release 1.10.0 prepared but not published (changelog `## [1.10.0] - 2026-12-20` in `7e6697e`, tag `v1.10.0` at `f6708cc` before the changelog, `__version__` and PyPI still 1.9.0, bump pending);
  - new i18n debt (37 missing keys + 1 orphan, 2 failing scenarios);
  - metadata block updated (versions, planned `__lang_version__` v0.0.45).
- Updated architecture line items: 35 root Click options (`--pr`), new TUI widgets (`PrPickerApp`, `TransferIssueScreen`), forge APIs (transfer), config schema (116 `ConfigField`), test suite (169 modules, 3498 scenarios).
- Updated module sections §3, §8, §10, §14, §21, §22, §23, §29, §35 and §44; kept the other sections unchanged (47 numbered sections preserved).
- Updated the test table with `tests/test_issue_by_pr.py` (8) and `tests/test_transfer_issue.py` (17), badge rows (append 10, builder 19, cli 16), `test_i18n.py` marked ⚠️ (2 failures), total line (3498 scenarios / 169 modules; +27 scenarios, +2 files) and quality notes (4 known failures: 2 version consistency + 2 i18n).
- Updated the i18n/documentation section: 1807 keys × 6 with 37+1 pending, 53 canonical topics × 5 = 265 files, `CONTEXT.md` 56 terms, task report and plan counts (124/75/47, 198/51/68).
- Rewrote pipeline items 7, 10, 11 and 12 (release state, tag misalignment, local branches), the evolution table (header `v0.0.26` → `v0.0.27`, new rows for context engines and badges), and Próximos Passos (1.10.0 bump, tag alignment, i18n debt, updated carried-over items) plus the `✅ Concluídos nesta janela (2026-12-20)` subsection.
- Footer updated: `2026-12-20`, branch `feat/issue-by-pr`, author unchanged.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| docs/reports/relatorio_estado_v0.0.27.md | docs (new) | Status report v0.0.27 (PT-BR), structure copied from v0.0.26 with updated content for the 2026-11-15 → 2026-12-20 window |
| docs/claude-code/reports/feat/issue-by-pr/2026-12-20_status_report_v0_0_27.md | docs (new) | This completion report |

### Impact
- **Functionality:** none — documentation only; no source, tests, langs or config were touched.
- **Performance:** none.
- **Compatibility:** none; older reports (`v0.0.26.md` and before) are untouched.

### Next steps (if applicable)
- Execute the 1.10.0 bump per `docs/plans/feat/issue-by-pr/20261220_bump_version_release_plansfacts.md` and resolve the `v1.10.0` tag misalignment (`f6708cc` predates the changelog commit) before publishing to PyPI.
- Close the i18n debt (37 missing keys + 1 orphan) and fix the changelog summaries for `[1.9.0]` and `[1.10.0]`.
- None of the new files were added, committed or pushed — changes left in the working tree for review.
