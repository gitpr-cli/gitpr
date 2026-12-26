# Survey facts — i18n coverage: wrap every displayed text in `__()` and guard against regressions

- Branch: `develop_natan`
- Date: 2026-12-26
- Request: verify whether all i18n entries were generated and whether `__()` was applied to every displayed text.

## Facts gathered before the change

- `__()` (`src/i18n.py`) falls back to the English key when a key is missing; `tests/conftest.py` pins `GITPR_LANG=en_us` so tests see English.
- `tests/sync_i18n.py` AST-scans `src/` + `run.py` for literal `__("...")` keys and rebuilds the 6 catalogs sorted; current source had 1866 keys, every catalog had 1866 entries (0 missing, 0 orphans). `es == es_es`, `fr == fr_fr`.
- All 11 keys introduced by the sub-issue/cross-repo commit were translated in the 6 languages and all literals added there were wrapped in `__()`.
- Pre-existing unwrapped displayed literals found across `src/`:
  - SCM errors surfaced via `exc.message`/`str(exc)`: `base.py` 10 `ScmNotSupportedError`, `azure_devops_provider.py` 4, `github_provider.py` 3, `gitlab_provider.py` 3, `bitbucket_provider.py` 1.
  - TUI/CLI: `issue_app.py:107` `" | Branch: "`; `config_app.py:1471` `"({n} patterns)"`; `main.py` `"  CSV: "`, `"  JSON: "`, `" · policy "`, `"/100 (v…)"`, `" lines)"`, `"Empty diff"`.
  - Linter/CI/MCP: `sast_finding_mapper.py:70`, `bandit_bridge.py:118`, `junit_builder.py:89,92`, `mcp_server.py` plugin names/descriptions, baseline resource description, `"Invalid --tool-args JSON: {error}"`.
  - Dynamic `__(item["status"])` at `blame_engine.py:366` with `ORIGIN`/`REFACTORING` absent from catalogs.
- `ALLOWED_IDENTITY_TERMS` in `tests/test_i18n.py` allowed identity terms, but `test_identity_keys_with_braces_allowlist` only honored status markers and AI prompt prefixes.
- `__lang_version__` was `v0.0.46` in `src/updater.py`; OTA fetches `main/langs/*.json` when `LANG_VERSION` differs.

## Decisions (grill rounds)

- Fix the findings across all of `src/` (recent commits were already covered).
- Categories: TUI/CLI + help, SCM errors surfaced to the user, MCP metadata and CI/JUnit output. Excluded: internal `ValueError`s, emoji/punctuation/URL-only fragments, prompt-only AI strings.
- Real translations in all 6 catalogs + `tests/sync_i18n.py`.
- New AST guard in `tests/test_i18n.py` with allowlist for formatting-only fragments.
- `blame_engine.py:366`: remove `__()` (technical status stays English).
- Bump `__lang_version__` to `v0.0.47`.

## Facts reported after implementation

- All listed literals wrapped in `__()`; `main.py` score line merged into `"  |  Score: {score}/100 (v{version})"` (English output unchanged).
- Catalogs rebuilt: 1896 active keys in each of the 6 files; 28 translated keys per file plus identity terms `"  CSV: {path}"`, `"  JSON: {path}"`, `"Plugin: {name}"` allowlisted; `"Score:"` removed as orphan.
- `src/updater.py`: `__lang_version__ = "v0.0.47"`.
- New tests in `tests/test_i18n.py`: `test_every_i18n_key_is_a_string_literal`, `test_displayed_literals_are_wrapped`, and 3 scanner self-tests.
- Results: `tests/test_i18n.py` 27 passed; `tests/scm tests/domain/linter tests/test_mcp_server.py tests/test_linter_presets.py` 574 passed / 2 skipped; JUnit/bandit/blame/check/issue/transfer/sub-issue/config schema 138 passed; `tests/unit tests/test_doc_links.py tests/test_tui_issue_token.py` 48 passed; `tests/test_config_app.py` 100 passed (294.37s); `python run.py -h` OK; `git diff --check` clean.
- No `git add`/`commit`/`push` performed.
