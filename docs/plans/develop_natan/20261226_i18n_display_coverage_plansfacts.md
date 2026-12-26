# Plan facts — i18n coverage: wrap every displayed text in `__()` and guard against regressions

- Branch: `develop_natan`
- Date: 2026-12-26
- Task: verify that all i18n entries were generated and that `__()` was applied to every displayed text; fix pre-existing unwrapped displayed literals across `src/`, translate them in all 6 catalogs, and add an AST regression guard.

## Audit facts (before changes)

- Source keys via AST (`src/` + `run.py`): 1866 distinct keys; all 6 catalogs (`pt_br`, `pt_pt`, `es_es`, `fr_fr`, `es`, `fr`) had 1866 entries, 0 missing, 0 orphans; `es == es_es`, `fr == fr_fr`.
- All 11 keys added by the previous commit were translated in the 6 languages; every literal added there was wrapped in `__()`.
- Pre-existing unwrapped displayed literals: 21 SCM error messages (`base.py` ×10, `azure_devops_provider.py` ×4, `github_provider.py` ×3, `gitlab_provider.py` ×3, `bitbucket_provider.py` ×1), `issue_app.py:107` `" | Branch: "`, `config_app.py:1471` `"({n} patterns)"`, `main.py` prose fragments (`"  CSV: "`, `"  JSON: "`, `" · policy "`, `"/100 (v…)"`, `" lines)"`, `"Empty diff"`), English suffixes in `sast_finding_mapper.py:70` and `bandit_bridge.py:118`, 2 `junit_builder.py` messages, MCP plugin/baseline/tool-args strings in `mcp_server.py`, and the dynamic `__(item["status"])` in `blame_engine.py:366` (`ORIGIN`/`REFACTORING` not catalog keys).
- `__lang_version__` was `v0.0.46`; OTA catalogs are fetched from `main/langs/*.json` when `LANG_VERSION` differs.

## Confirmed decisions

1. Fix the findings across all of `src/`.
2. Categories treated as displayed text: TUI/CLI + help, SCM errors surfaced to the user, MCP metadata and CI/JUnit output. Excluded: internal `ValueError`s, emoji/punctuation/URL-only fragments, prompt-only AI strings.
3. Real translations in all 6 catalogs (no English fallback), synced with `tests/sync_i18n.py`.
4. New AST guard in `tests/test_i18n.py`: every `__()` key must be a string literal; displayed literals in known display sinks must be wrapped (small allowlist for formatting-only fragments).
5. `blame_engine.py:366`: drop the `__()` around the technical status term.
6. Bump `__lang_version__` to `v0.0.47`.

## Implementation

- SCM errors wrapped in `__()`: `src/infrastructure/scm/base.py` (9 distinct `ScmNotSupportedError` messages, transfer message shared by two methods), `github_provider.py`, `gitlab_provider.py`, `azure_devops_provider.py`; remote-parse `ValueError`s in all four providers share the key `"Could not parse {provider} repository from remote URL: {remote_url}"` with `provider="GitHub"|"GitLab"|"Bitbucket"|"Azure DevOps"`.
- TUI/CLI: `issue_app.py` subtitle `"{repo} | Branch: {branch}"`; `config_app.py` `"({count} patterns)"`; `main.py` `"  CSV: {path}"`, `"  JSON: {path}"`, `" · policy {tag}"`, `"  |  Score: {score}/100 (v{version})"` (replaces separate `"Score:"` fragment), `"{path} ({count} lines)"`, `"Empty diff"`.
- Linter/CI/MCP: `sast_finding_mapper.py` `"{message} (Confirmed by Gitleaks + Static Regex)"`, `bandit_bridge.py` `"{message} (confidence: {confidence})"`, `junit_builder.py` two messages, `mcp_server.py` `"Plugin: {name}"`, `"Custom plugin prompt: {name}"`, `"Custom AI prompt loaded from plugins: {name}"`, baseline resource description, `"Invalid --tool-args JSON: {error}"`.
- `blame_engine.py`: `status=item["status"]`.
- Catalogs: `tests/sync_i18n.py` → 1896 active keys (31 added, `"Score:"` orphan removed); 28 translated keys per language plus 3 technical identity keys (`"  CSV: {path}"`, `"  JSON: {path}"`, `"Plugin: {name}"`) added to `ALLOWED_IDENTITY_TERMS`; `test_identity_keys_with_braces_allowlist` now also honors `ALLOWED_IDENTITY_TERMS`.
- `src/updater.py`: `__lang_version__ = "v0.0.47"`.
- Guard: `DISPLAY_SINKS`, `MCP_DECORATORS`, `ALLOWED_DISPLAY_LITERALS` (only `"gitpr v"`, `" ~/.gitpr/plugins/"`, `". policy.overrides.yml"`), `TestDisplayedTextUsesI18n` (5 tests).

## Verification

- `python tests/sync_i18n.py` → 1896 keys.
- `tests/test_i18n.py` → 27 passed.
- `tests/scm tests/domain/linter tests/test_mcp_server.py tests/test_linter_presets.py` → 574 passed, 2 skipped.
- JUnit, bandit, blame, check, issue, transfer, sub-issue, config schema suites → 138 passed.
- `tests/unit tests/test_doc_links.py tests/test_tui_issue_token.py` → 48 passed.
- `tests/test_config_app.py` → 100 passed (294.37s).
- `python run.py -h` renders the CLI; `git diff --check` clean.
- No `git add`/`commit`/`push` performed.
