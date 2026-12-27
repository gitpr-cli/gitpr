## Completion Report — Status Report v0.0.28

### What was done
- Created `docs/reports/relatorio_estado_v0.0.28.md` (new file, PT-BR, evolved from `relatorio_estado_v0.0.27.md`; older reports untouched) covering the window **2026-12-20 → 2026-12-26**.
- Updated title to `v0.0.28 (2026-12-26)` and replaced the "Novidades desta versão" bullets with the window's items:
  - native GitHub sub-issue linking and paginated/decoupled Project board cleanup (`07e67fb`, `e765050`, `bb7c35b`, `db0b1c3`; `--parent N|#N|URL`, `--remove-from-projects`, opt-in `GITPR_ISSUE_SUBISSUE` / `issue.sub_issue_enabled`, cross-repo parent, `add_sub_issue(parent_repo=...)`, `remove_issue_from_projects()` with `project_cleanup_delay` 2.5 s / 2 passes);
  - display i18n coverage (1866 → **1896 keys**, `__lang_version__` **v0.0.47**, AST guard `TestDisplayedTextUsesI18n`, dynamic `__(status)` removed from `blame_engine`);
  - previous i18n debt zeroed (37 missing + 1 orphan) and `TestDocsRelativeLinks`;
  - 35 ADRs consolidated into the single series `docs/adr/0001`–`0035` (`81a015c`);
  - release state: 1.10.0 published on PyPI with tag `v1.10.0` aligned at `81a015c`; 1.10.1 prepared locally (changelog `## [1.10.1] - 2026-12-26`, release artifact, bump staged, no tag);
  - docs: new topic `docs/sub-issues.*` (5 files) → 54 canonical topics (270 files); `ARCHITECTURE.*` rewritten/refreshed; `mcp-integration`/`skill-template`/`gitpr-issue-option` aligned; YAML fences closed in `linter-regras-customizadas.*`.
- Added the new module section **§48 — Sub-issues Nativas do GitHub e Limpeza de Project Boards** and updated §8, §10, §14, §21, §22, §23, §32, §41, §44, §35 (new modules/scenarios, 5 `_PARITY_EXCEPTIONS`, i18n/version failures zeroed).
- Updated the test table (6 changed rows: `test_config_app.py` 100, `test_config_schema.py` 59, `test_doc_links.py` 14, `test_i18n.py` 27, `test_issue_by_pr.py` 7, `test_transfer_issue.py` 18; 2 new rows: `tests/scm/test_github_subissues.py` 34, `tests/test_subissue_config.py` 4) and the total line: **3554 scenarios in 171 modules (+56 scenarios, +2 files)**, plus rewritten quality notes.
- Updated the i18n/documentation section (1896 × 6, 0 missing, 0 orphan; 54 topics / 270 files; `CONTEXT.md` 56 terms unchanged; reports 133/13/1/76/47; plans 190/51/78; 28th status report).
- Updated pipeline items 7, 10, 11 and 12 (asset version, release state, local branches: `develop_natan` = `c0cce58` = origin, `origin/main` = `8b03bc3`).
- Rewrote the evolution table for `v0.0.27` → `v0.0.28`, the Próximos Passos list (new publish 1.10.1 item, changelog summary prompt fix, AST guard maintenance, 5 parity debts, etc.) and `✅ Concluídos nesta janela (2026-12-26)`.
- Remapped every ADR reference in the report to the consolidated series (`docs/adr/0001`–`0035`) and fixed the footer (`2026-12-26`, branch `develop_natan`).
- Validation: `python -m pytest -q` → **3551 passed, 3 skipped, 252 subtests passed in 810.03s (0:13:30)**, exit 0; `pytest --collect-only -q` → 3554 collected in 171 test modules; report section headings match v0.0.27 plus the new §48; versions match `src/updater.py` (1.10.1) and PyPI (1.10.0); `relatorio_estado_v0.0.27.md` untouched (`git status` shows only the new v0.0.28 file as untracked).

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| docs/reports/relatorio_estado_v0.0.28.md | docs (new) | Status report v0.0.28 (PT-BR), same structure as v0.0.27 plus module §48 |
| docs/claude-code/reports/develop_natan/2026-12-26_status_report_v0_0_28.md | docs (new) | This completion report |

### Impact
- **Functionality:** none — documentation only; no source, tests, langs or configuration were touched.
- **Performance:** none.
- **Compatibility:** none; `relatorio_estado_v0.0.27.md` and all older reports remain untouched. Files already staged for the 1.10.1 release remain staged; nothing was added, committed, tagged or pushed.

### Next steps (if applicable)
- Review and commit `docs/reports/relatorio_estado_v0.0.28.md` together with the staged 1.10.1 release files.
- Create tag `v1.10.1` on the bump commit and push it to trigger `.github/workflows/release.yml` (PyPI + GitHub Release).
- The report's Próximos Passos lists the remaining follow-ups (changelog summary prompt fix, Etapa 8 mark, extension bundle parity test, 5 `_PARITY_EXCEPTIONS`, `v1.7.0` tag, marketplace publishing, release operation docs).
