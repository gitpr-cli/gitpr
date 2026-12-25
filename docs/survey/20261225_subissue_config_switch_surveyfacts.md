# Survey Facts — Sub-issue config switch and per-field documentation links

- **Date:** 2026-12-25
- **Branch:** develop_natan
- **Trigger:** `/grill-with-docs` — "Adicione a mesma funcionalidade da transferencia de issue. O usuario deve executar gitpr config ir na aba issue e no final deve ter o switch para habilitar a pergunta de criar como sub issue no formulario de criar issue / Adicione a referencia da documentação no site do gitpr / Altere em config -> Issue, o link ... ele deve ficar em destaque com '📚 Documentação' antes e com a opção 'lang=' e o idioma do usuario ... faça isso tambem com o link da nova funcionalidade sub issue, verifique se em outros links para a documentação esta formatado como deve ser."

## Task context

- GitPR CLI (Python >= 3.10, Click, Textual TUI); branch `develop_natan`; clean working tree at task start (`git status` clean; recent commit `a66deb5` merge PR #350 feat/sub-issues-support).
- **Issue transfer opt-in (the pattern to mirror):**
  - `src/config.py`: `issue_transfer_enabled()` reads `GITPR_ISSUE_TRANSFER` from the environment / `~/.gitpr/.env` (truthy in `true/1/yes/on/y`).
  - `src/project_config.py`: `ISSUE_TRANSFER_FIELD = "GITPR_ISSUE_TRANSFER"`; `ProjectConfig.issue_transfer: bool | None`; `read_project_config()` parses `issue.transfer_enabled` (bool or boolean-like string; otherwise error `"'issue.transfer_enabled' must be a boolean."`; non-mapping `issue` → `"'issue' must be a mapping."`); `load_project_field_values()` maps to `"true"/"false"`; `write_project_field_values()` writes/removes `issue.transfer_enabled`, dropping an empty `issue` section; `resolve_issue_transfer_enabled()` uses the project value when present and falls back to `issue_transfer_enabled()`.
  - `src/config_schema.py`: `ConfigField(key="GITPR_ISSUE_TRANSFER", label=__("Transfer Issue to Another Repository"), ...)` with `category="issue"`, `kind=KIND_BOOL`, `default="false"`, `store=STORE_PROJECT`, last field of the Issue category. Its description currently embeds `"Docs: https://gitpr.natanfiuza.dev.br/docs/issue-transfer"` inline (only occurrence of a docs URL inside a field description). `Category` has a `doc` attribute (issue category → `doc="gitpr-issue-option.md"`).
  - `src/doc_links.py`: `DOCS_BASE_URL = "https://gitpr.natanfiuza.dev.br/docs/"`; `doc_url(filename)` strips `.md` and locale suffix and appends `?lang=<param>` for non-English `i18n.CURRENT_LANG` (`pt_br`, `pt_pt`, `es`, `fr`; English has no query).
  - `src/ui/config_app.py`: `FieldRow` (label + annotation, control, optional action button, description Static `.field-help`, error Static). Id prefixes: `value_`, `mark_`, `error_`, `words_`, `row_`, `act_`, `status_`. Category-level docs row `#category_doc` (Horizontal) with `Button(__("📚 Documentation"), compact=True, id="doc_open")` + `Static("", id="doc_url", classes="doc-url")`; CSS `#category_doc { height: auto; margin-bottom: 1; }`, `.doc-url { margin-left: 2; color: $text-muted; }`; `action_open_doc()` opens `doc_url(category_doc)` in `webbrowser.open`; `on_button_pressed` dispatches `doc_open`. Search hides the category doc row via `_render_view`.
  - `src/ui/issue_app.py`: `IssueApp` composes Title Input (`#issue_title`), `Label(__("🔗 Parent Issue # (optional Sub-issue)"))` + Input `#parent_issue` (placeholder `__("Optional: parent issue number (e.g. 123)")`, value prefilled with `self.parent_issue`), Body TextArea (`#issue_body`). `__init__` accepts `parent_issue`, `remove_from_projects`, `project_cleanup_delay`, etc.; sets `self._pending_parent_issue = self.parent_issue`. `action_create_issue` (F3) starts with `self._pending_parent_issue = self._parse_parent_input()`; after success optionally opens `TransferIssueScreen` when `resolve_issue_transfer_enabled()`; `_finalize_created_issue` → `_link_sub_issue_if_requested` → `register_created_issue`. `_parse_parent_input()` returns positive int or None (silently).
- **i18n:** all user-facing text via `__()`; 6 files `langs/{pt_br,pt_pt,es_es,fr_fr,es,fr}.json` (each 1861 keys); `tests/sync_i18n.py` scans AST `__()` literals and rebuilds files; `tests/test_i18n.py` enforces parity, no missing/orphan keys, translated values, identity-allowlist. Existing keys include `"📚 Documentation"`, `"🔗 Parent Issue # (optional Sub-issue)"`, `"Optional: parent issue number (e.g. 123)"`, and the transfer description that contains the URL (present in all 6 files).
- **Docs:** `docs/sub-issues*.md` in 5 languages (sections 1 CLI Options, 2 Usage Examples, 3 TUI Workflow, 4 Behavior and Failure Handling, 5 Forge Compatibility, 6 Related Documentation); `docs/issue-tui-help*.md` 5 languages (§4.1 Parent Issue Field (Sub-issue Linking)); `docs/config-tui*.md` 5 languages (category table listing Issue fields); `docs/issue-transfer*.md` 5 languages. `tests/unit/test_docs_translation_parity.py` requires identical structural signature across the 5 translations of each top-level doc (headings, table rows, bullets, fences). READMEs (5 files) have the sub-issues bullet at ~line 179/178 with `?lang=` links on translations (EN none).
- **Pre-existing failing test:** `tests/test_config_schema.py::TestProjectSection::test_every_other_field_stays_in_the_env_store` fails on the clean tree (`GITPR_ISSUE_TRANSFER` has `store=STORE_PROJECT` but no `PROJECT_` prefix). Confirmed by running `python -m pytest tests/test_config_schema.py -q` → 1 failed, 54 passed.

## Round 1 — decisions

| Question | Answer |
|----------|--------|
| Q1 Form UX | Switch + reveal input (Recommended) |
| Q2 Config keys | Mirror transfer (Recommended) |
| Q3 Docs link UI | Button + URL row (Recommended) |
| Q4 Docs scope | Docs pages + README (Recommended) |

## Round 2 — decisions

| Question | Answer |
|----------|--------|
| Q5 Invalid/empty parent with form switch ON | Create + warning (Recommended) |
| Q6 Forge gating | Always when enabled (Recommended) |

## Facts report

- Verified that no other config field description embeds a docs URL: `grep` on `src/config_schema.py` finds only the transfer description with `Docs: https://...`. Category-level doc links are already rendered by `doc_url()` with `?lang=` and the `📚 Documentation` button.
- `tests/test_transfer_issue.py::TestConfigAndOptions` is the model for config-resolution tests (field registered with false default + `STORE_PROJECT`; project round-trip and precedence over env; removal falls back to env; env parsing).
- `tests/test_config_app.py` has `SectionedAppTestCase` with `make_app()`, `goto(app, category_id)`, `seed(text)`, `run(coro)`, and `TestDocumentationLink` patching `webbrowser.open` and reading `#doc_url`. Project-file screens patch `src.ui.config_app.project_config_path`, `ensure_project_config`, `current_branch`, `verify_remote_base`, `list_branches`.
- `tests/scm/test_github_subissues.py::TestIssueAppSubIssues` calls `_finalize_created_issue` directly with `provider` mocks and `parent_issue` set — these must keep working with `self._pending_parent_issue` initialized from `parent_issue` and the new switch flag defaulting off.
- `tests/test_issue_by_pr.py` builds `IssueApp` and runs it under `app.run_test()` with `resolve_issue_transfer_enabled` patched; the new form switch defaults to hidden because the config resolution returns false unless enabled.
- Docs parity signature constraints: same count of headings/table rows/bullets/fences across the 5 language files of `sub-issues`, `issue-tui-help`, and `config-tui`; README `?lang=` counts must stay balanced across the four translations.

## Shared understanding

Frontier exhausted after two rounds; every decision settled with the recommended option. Implementation follows the plan saved at `docs/plans/develop_natan/20261225_subissue_config_switch_plansfacts.md`.
