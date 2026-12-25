# Plan Facts — Sub-issue config switch and per-field documentation links

- **Date:** 2026-12-25
- **Branch:** develop_natan
- **Task:** subissue_config_switch
- **Origin:** `/grill-with-docs` session (2 Q&A rounds, shared understanding confirmed)

## Context

- The user asked to mirror the issue-transfer opt-in flow for sub-issues: a per-repository switch at the end of `gitpr config` → **Issue** that enables a question in the `gitpr -is` form asking whether to create the issue as a sub-issue, plus the docs-site reference for the new feature.
- The same request also asks to fix the documentation link embedded in the "Transfer Issue to Another Repository" option: in `gitpr config` → **Issue** the URL currently sits inline in the description text (`Docs: https://gitpr.natanfiuza.dev.br/docs/issue-transfer`) without a `lang=` parameter; it must stand out as a `📚 Documentation` link with the user's language, and the new sub-issue option must get the same treatment. Other documentation links were verified: category-level links already use `doc_url()` with `?lang=` + the "📚 Documentation" button, so only the field-level link needs the new renderer.
- Existing issue-transfer infrastructure: project file `.gitpr/conf/gitpr.config.yml` key `issue.transfer_enabled` takes precedence over the global `~/.gitpr/.env` fallback `GITPR_ISSUE_TRANSFER`, default false. Helpers `resolve_issue_transfer_enabled()` (`src/project_config.py`) and `issue_transfer_enabled()` (`src/config.py`). Schema field `GITPR_ISSUE_TRANSFER` (`store=STORE_PROJECT`, `kind=KIND_BOOL`, `default="false"`, category `"issue"`, last field of the tab). `IssueApp` consults it after creating the issue to open `TransferIssueScreen`.
- Pre-existing failure found on the clean tree: `tests/test_config_schema.py::TestProjectSection::test_every_other_field_stays_in_the_env_store` asserts every key not prefixed `PROJECT_` uses `STORE_ENV`, which the transfer field already violates (`store=STORE_PROJECT`). The new sub-issue field makes it a second exception; the test will be corrected as part of this task.
- `src/doc_links.py` exposes `doc_url(filename)` which strips `.md`/locale suffix and appends `?lang=<param>` for non-English `i18n.CURRENT_LANG` (English has no query).

## Decisions (from the grill rounds)

| # | Question | Decision |
|---|----------|----------|
| Q1 | Form UX | Switch + reveal input: with the config switch on, `IssueApp` shows a `Switch` **"Create as Sub-issue?"** (off by default; on when `--parent` was passed) above the existing `#parent_issue` Input, which is only visible while the switch is on. Config off → only Title + Body, except when `--parent N` was passed on the CLI (input stays visible/prefilled and linking still happens). |
| Q2 | Config keys | Mirror transfer: project key `issue.sub_issue_enabled`; config field key / global `.env` fallback `GITPR_ISSUE_SUBISSUE`; helpers `resolve_issue_subissue_enabled()` in `src/project_config.py` and `issue_subissue_enabled()` in `src/config.py`; `STORE_PROJECT`, default `false`, last field of the Issue tab after "Transfer Issue to Another Repository"; label **"Ask to Create as Sub-issue"**. |
| Q3 | Docs link UI | Button + URL row: new `doc: str = ""` attribute on `ConfigField`; `FieldRow` renders a `Horizontal` with a compact `Button(__("📚 Documentation"))` + `Static(doc_url(field.doc))`, click opens the browser — same pattern as the category-level row. Remove the inline `Docs: https://...` from the transfer description and all 6 `langs/*.json`; set `doc="issue-transfer.md"` on the transfer field and `doc="sub-issues.md"` on the new field. |
| Q4 | Docs scope | Docs pages + README: `docs/sub-issues*.md` (5 languages; new Configuration section with switch, `issue.sub_issue_enabled`, `GITPR_ISSUE_SUBISSUE`, form flow), `docs/issue-tui-help*.md` §4.1 (5 languages) for the form question/switch, and the sub-issues bullet in the five `README*.md`. |
| Q5 | Switch on, parent empty/invalid | Create + warning: the issue is created normally without the link and a warning line is appended to the final message ("⚠️ Sub-issue requested, but the parent issue number is missing or invalid; the issue was created without the link."). Silent-disable behavior stays when the switch is off/absent. |
| Q6 | Forge gating | Always when enabled: show the form question whenever the config switch is on (and a provider exists), on any forge; on GitLab/Bitbucket/Azure answering yes fails linking with the existing "sub-issue linking is not supported" warning — same as explicit `--parent` on the CLI today. |

## Execution outline

1. **`src/config.py`** — add `issue_subissue_enabled()` reading `GITPR_ISSUE_SUBISSUE`, mirroring `issue_transfer_enabled()`.
2. **`src/project_config.py`** — add `ISSUE_SUBISSUE_FIELD = "GITPR_ISSUE_SUBISSUE"`, `ProjectConfig.issue_subissue: bool | None`, parse `issue.sub_issue_enabled` in `read_project_config` (same boolean/string rules, error `"'issue.sub_issue_enabled' must be a boolean."`), expose in `load_project_field_values`, write/remove in `write_project_field_values`, add `resolve_issue_subissue_enabled()` with project → global fallback.
3. **`src/config_schema.py`** — add `doc: str = ""` to `ConfigField`; set `doc="issue-transfer.md"` on `GITPR_ISSUE_TRANSFER` and drop the inline URL from its description; add `GITPR_ISSUE_SUBISSUE` (`label=__("Ask to Create as Sub-issue")`, description without inline URL, `category="issue"`, `kind=KIND_BOOL`, `default="false"`, `store=STORE_PROJECT`, `doc="sub-issues.md"`) right after it.
4. **`src/ui/config_app.py`** — `FieldRow.compose` renders the per-field docs row (`Horizontal` with compact `Button(__("📚 Documentation"))` + `Static(doc_url(field.doc))`, unique ids per field key); `on_button_pressed` opens the field's `doc_url` in the browser; CSS for the field doc row.
5. **`src/ui/issue_app.py`** — compose a `Switch` (`#create_sub_issue`) labelled `__("🔗 Create as Sub-issue?")` when the config switch is on; parent label+input wrapped in `#parent_issue_box` revealed only when the switch is on (or when `--parent` was passed with the config off); `on_switch_changed` toggles visibility; `action_create_issue` only requests linking when the switch is on (or config off and input filled); switch on with missing/invalid parent sets a flag that `_link_sub_issue_if_requested` reports as the new warning line.
6. **`langs/*.json`** (6 files) — remove the old transfer description key containing the URL; add the new transfer description key, sub-issue field label/description, `"🔗 Create as Sub-issue?"`, and the invalid-parent warning, with real translations in pt_br/pt_pt/es_es/fr_fr (and es/fr mirrors). Sync with `tests/sync_i18n.py`.
7. **Docs** — `docs/sub-issues*.md` (5 languages): Configuration section + form flow updates; `docs/issue-tui-help*.md` (5 languages) §4.1; `docs/config-tui*.md` (5 languages) Issue category listing; `README*.md` (5 files) sub-issues bullet mention of the switch, keeping `?lang=` counts equal across translations.
8. **Tests** — project config round-trip/precedence/env parsing for sub-issue; schema field attributes and doc attrs; config app per-field docs button + URL (`?lang=` per language, no inline URL in transfer help) and project-store saving for `GITPR_ISSUE_SUBISSUE`; `IssueApp` form behavior (switch hidden/visible, `--parent` prefill, reveal input on toggle, switch off = no link, switch on + valid parent links, switch on + empty/invalid parent creates with warning); fix the pre-existing `test_every_other_field_stays_in_the_env_store`; verify i18n + docs parity suites.
9. **Artifacts** — Completion Report at `docs/claude-code/reports/develop_natan/2026-12-25_subissue_config_switch.md`; plan facts and survey facts as above. No `git add`/`commit`/`push` (CLAUDE.md rule).

## Verification

- `python -m pytest` on `tests/test_config_schema.py`, `tests/test_config_app.py`, `tests/test_project_config.py`, `tests/test_transfer_issue.py`, `tests/test_issue_by_pr.py`, `tests/scm/test_github_subissues.py`, `tests/test_i18n.py`, `tests/test_doc_links.py`, `tests/unit/test_docs_translation_parity.py`, `tests/test_project_config_seed_docs.py`.
- New tests covering the sub-issue config resolution and the IssueApp switch/form flow.
