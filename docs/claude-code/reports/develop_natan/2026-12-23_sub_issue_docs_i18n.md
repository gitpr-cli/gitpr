## Completion Report — Sub-issue analysis, 5-language docs and i18n

### What was done
- Fixed i18n gaps in the native GitHub sub-issue feature (`--parent`, `--remove-from-projects`):
  - Wrapped the three new `ScmProvider` base messages in `__()`.
  - Replaced the f-string in `GitHubProvider._resolve_issue_node_id` with a `__()` key.
  - Added `HELP_MAP`/`HELP_PRIORITY` entries for `--parent` and `--remove-from-projects` (contextual `-h` help with docs URL).
  - Added all new keys to the 6 `langs/*.json` files with real pt_br/pt_pt/es/fr translations and bumped `__lang_version__` to `v0.0.46`.
  - Also translated 37 pre-existing missing keys (from the `--pr` PR-picker and issue-transfer features) and removed 1 orphan key in all 6 language files, bringing `tests/test_i18n.py` to green.
- Fixed behavior defects in the sub-issue feature:
  - `--parent` / `--remove-from-projects` now raise `click.UsageError` (exit code 2) when used without `--issue` (`-is`).
  - `remove_issue_from_projects` paginates `projectItems` (`pageInfo { hasNextPage endCursor }`) instead of reading only the first page.
  - Sub-issue linking and Project board cleanup are independent operations: a linking failure no longer skips cleanup, and a cleanup failure reports its own warning.
- Full documentation parity in 5 languages (`en`, `pt_br`, `pt_pt`, `es_es`, `fr_fr`):
  - New `docs/sub-issues.{pt_pt,es_es,fr_fr}.md` and rewritten `docs/sub-issues.{md,pt_br}.md` with CLI options, examples, TUI workflow, failure handling, forge compatibility and related docs.
  - Added the sub-issue section to `docs/gitpr-issue-option.{pt_pt,es_es,fr_fr}.md`.
  - Added the Parent Issue field section to all 5 `docs/issue-tui-help*.md`.
  - Indexed `sub-issues` in all 5 `README` files.
- Extended `tests/scm/test_github_subissues.py` with pagination, decoupled cleanup, cleanup-failure warning, CLI usage-error validation and contextual help tests.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| src/infrastructure/scm/base.py | fix | Wrap 3 new `ScmNotSupportedError` messages in `__()` |
| src/infrastructure/scm/github_provider.py | fix | i18n message in `_resolve_issue_node_id`; paginate `projectItems` in `remove_issue_from_projects` |
| src/ui/issue_app.py | fix | Decouple sub-issue linking from Project board cleanup with separate error handling |
| src/main.py | fix | UsageError for `--parent`/`--remove-from-projects` without `--issue`; `HELP_MAP`/`HELP_PRIORITY` entries |
| src/updater.py | chore | Bump `__lang_version__` to `v0.0.46` |
| langs/pt_br.json, pt_pt.json, es.json, es_es.json, fr.json, fr_fr.json | fix | Add 18 sub-issue keys + 37 pre-existing missing keys; remove 1 orphan key (1861 keys each) |
| docs/sub-issues.md, .pt_br.md | docs | Rewrite with behavior nuances and Completion Report link targets |
| docs/sub-issues.pt_pt.md, .es_es.md, .fr_fr.md | docs | New translations |
| docs/gitpr-issue-option.{pt_pt,es_es,fr_fr}.md | docs | Add sub-issue section |
| docs/issue-tui-help*.md (5 files) | docs | Document Parent Issue field and sub-issue flags |
| README.md, README.{pt_br,pt_pt,es_es,fr_fr}.md | docs | Index the sub-issues doc |
| tests/scm/test_github_subissues.py | test | Add pagination, decoupled cleanup, CLI validation and contextual help tests |

### Impact
- **Functionality:** `--parent`/`--remove-from-projects` without `-is` now fail fast with exit code 2; cleanup runs even when linking fails; all Project board items are removed across pages; all user-facing sub-issue messages are localized in 6 languages; contextual help is available for both flags.
- **Performance:** Project board cleanup makes one extra GraphQL query per 100 items (only when there is more than one page). No impact elsewhere.
- **Compatibility:** No API breaks. `--parent` remains a value-taking integer option (`gitpr -h --parent 123`). Language files require `__lang_version__` bump for OTA refresh (done).

### Next steps (if applicable)
- Review and commit the working tree changes (no commit was made, per CLAUDE.md).
- Optional: add the 37 translated pre-existing keys to any downstream documentation that lists supported UI strings.
