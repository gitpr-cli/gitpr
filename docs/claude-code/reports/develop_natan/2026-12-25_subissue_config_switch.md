## Completion Report — Opt-in sub-issue question in the issue form + per-field documentation links in `gitpr config`

### What was done
- Mirrored the issue-transfer opt-in pattern for sub-issues:
  - Project key `issue.sub_issue_enabled` in `.gitpr/conf/gitpr.config.yml` (read, written, removed, validated as boolean); global fallback `GITPR_ISSUE_SUBISSUE` in `~/.gitpr/.env`; both disabled by default.
  - New helpers `resolve_issue_subissue_enabled()` (`src/project_config.py`, project value wins over global) and `issue_subissue_enabled()` (`src/config.py`).
  - New schema field `GITPR_ISSUE_SUBISSUE` — label "Ask to Create as Sub-issue", `KIND_BOOL`, default `"false"`, `STORE_PROJECT`, category `issue`, last row of the Issue tab, `doc="sub-issues.md"`.
- Issue form (`IssueApp`): with the config switch on, the form shows a **Create as Sub-issue?** switch (`#create_sub_issue`, off by default) that reveals the **Parent Issue #** field (`#parent_issue`). Switch off shows only Title and Body. `--parent N` turns the switch on and pre-fills the field, even when the config switch is off (the link still happens). Switch on with a missing/invalid parent creates the issue without the link and appends the warning "⚠️ Sub-issue requested, but the parent issue number is missing or invalid; the issue was created without the link." The question is shown on every forge; unsupported forges degrade with the existing "sub-issue linking is not supported" warning.
- Documentation links in `gitpr config`:
  - New `ConfigField.doc` attribute (file name under `docs/`); `FieldRow` renders a compact **📚 Documentation** button (`#docopen_<key>`) + URL (`#docurl_<key>`) row below the description when `doc` is set; the button opens `doc_url(field.doc)` in the browser, so it carries `?lang=` with the user's language like every other docs link.
  - `GITPR_ISSUE_TRANSFER` now uses `doc="issue-transfer.md"` and its description no longer embeds the URL inline; the new `GITPR_ISSUE_SUBISSUE` row uses `doc="sub-issues.md"`. Category-level links already used the same button/URL row — no other inline docs URL existed in the schema.
- i18n: updated all 6 `langs/*.json` (new keys for the sub-issue label/description, form switch label, invalid-parent warning, boolean error; transfer description key rewritten without the inline URL and the old key removed); `tests/sync_i18n.py` reports 1866 active keys and `tests/test_i18n.py` passes.
- Docs (5 languages each): `docs/sub-issues*.md` gained "Configuration (`gitpr config`)" as §3 with the later sections renumbered and the TUI workflow updated for the switch/`--parent`/warning; `docs/issue-tui-help*.md` §4.1 rewritten; `docs/config-tui*.md` Issue row lists `GITPR_ISSUE_TRANSFER`/`GITPR_ISSUE_SUBISSUE` and §1.5 documents the per-field Documentation row; `README*.md` sub-issues bullet mentions the config switch (no `?lang=` link counts changed).
- Tests: new `tests/test_subissue_config.py`; schema tests for field placement, `doc` attributes and absence of inline URLs; config-app tests for per-field docs rows, button URL, `?lang=` language, search visibility (row hidden with its FieldRow) and project-file saving of the switches; IssueApp form tests for every switch/`--parent` combination.
- Verified: `tests/test_config_schema.py tests/test_subissue_config.py tests/scm/test_github_subissues.py` → 86 passed; `tests/test_config_app.py` → 100 passed; `tests/test_project_config.py tests/test_transfer_issue.py tests/test_issue_by_pr.py tests/test_i18n.py tests/test_doc_links.py tests/unit/test_docs_translation_parity.py tests/unit/test_project_config_seed_docs.py` → 114 passed; `tests/test_config_issue_autoclose.py tests/test_issue_engine.py tests/test_tui_issue_token.py tests/issue_autoclose tests/scm` → 542 passed, 2 skipped; `git diff --check` clean.
- No `git add`, `git commit` or `git push` was run (CLAUDE.md rule); all changes remain unstaged in the working tree.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| src/config.py | feat | Added `issue_subissue_enabled()` reading the global `GITPR_ISSUE_SUBISSUE` fallback |
| src/project_config.py | feat | Added `ISSUE_SUBISSUE_FIELD`, `ProjectConfig.issue_subissue`, `issue.sub_issue_enabled` parsing/loading/writing/removal and `resolve_issue_subissue_enabled()` |
| src/config_schema.py | feat | Added `ConfigField.doc`; transfer field description no longer embeds the URL and uses `doc="issue-transfer.md"`; new `GITPR_ISSUE_SUBISSUE` field with `doc="sub-issues.md"` |
| src/ui/config_app.py | feat | Per-field documentation row (button `docopen_<key>` + URL `docurl_<key>`), CSS `.field-doc` and button handler using `doc_url()` |
| src/ui/issue_app.py | feat | Config-gated **Create as Sub-issue?** switch revealing `#parent_issue`, `--parent` prefill, and invalid-parent warning appended to the final message |
| langs/*.json (6 files) | chore | Added translations for the new keys; rewrote the transfer description key without the inline URL |
| docs/sub-issues*.md (5 files) | docs | Added §3 Configuration (`gitpr config`), renumbered sections 4–7, updated the TUI workflow steps |
| docs/issue-tui-help*.md (5 files) | docs | Rewrote §4.1 to describe the switch, reveal behavior and `--parent` prefill |
| docs/config-tui*.md (5 files) | docs | Issue tab key list now includes `GITPR_ISSUE_TRANSFER`/`GITPR_ISSUE_SUBISSUE`; §1.5 documents the per-field Documentation row |
| README*.md (5 files) | docs | Sub-issues bullet mentions enabling the question via `gitpr config` → Issue |
| tests/test_subissue_config.py | test | New tests: schema field, project round-trip/precedence/removal, invalid value, env parsing |
| tests/test_config_schema.py | test | Allowed project-backed issue keys in the env-store test; added doc-attribute and sub-issue placement tests |
| tests/test_config_app.py | test | Added per-field docs link tests (URL, button, language) and project-file save/load tests for the issue switches |
| tests/scm/test_github_subissues.py | test | Added `TestIssueAppSubIssueForm` covering switch visibility, reveal toggle, `--parent` prefill, warnings and linking |

### Impact
- **Functionality:** The issue form only asks about sub-issues when enabled in `gitpr config` → Issue (or `GITPR_ISSUE_SUBISSUE=true`); `--parent` keeps working regardless. `gitpr config` → Issue now shows a dedicated **📚 Documentation** button + language-aware URL under the "Transfer Issue to Another Repository" and "Ask to Create as Sub-issue" rows, replacing the inline URL text in the transfer description.
- **Performance:** No relevant impact; listing docs URLs is built at row composition and the config screen reads the project file once more per `IssueApp` construction.
- **Compatibility:** New optional project key `issue.sub_issue_enabled` and env key `GITPR_ISSUE_SUBISSUE` (both default off). Existing behavior (`--parent` linking, `--remove-from-projects`) unchanged. All new UI strings go through `__()` with translations in the 6 language files.

### Next steps (if applicable)
- Review the unstaged changes in the working tree and commit them from the repository root.
- Optionally publish/verify the docs-site pages for `sub-issues` and `issue-transfer` (already deployed URLs) in the 5 languages.
