## Completion Report — i18n coverage: wrap every displayed text in `__()` and guard against regressions

### What was done
- Verified the i18n catalogs: 1866 source keys, identical key sets across the 6 `langs/*.json` files (0 missing, 0 orphans), all keys from the previous commit translated; then fixed pre-existing displayed literals that bypassed `__()` across all of `src/`.
- Wrapped SCM error messages shown to users: 9 distinct `ScmNotSupportedError` texts in `src/infrastructure/scm/base.py`, `GitHub`/`GitLab`/`Azure DevOps` provider messages, and a shared `"Could not parse {provider} repository from remote URL: {remote_url}"` key for the remote-parse `ValueError`s of all four providers.
- Wrapped TUI/CLI fragments: issue subtitle `"{repo} | Branch: {branch}"`, config `"({count} patterns)"`, and `src/main.py` CSV/JSON path labels, `" · policy {tag}"`, the combined score line `"  |  Score: {score}/100 (v{version})"`, `"{path} ({count} lines)"` and `"Empty diff"`.
- Wrapped linter/CI/MCP strings: Gitleaks confirmation suffix, Bandit confidence suffix, both JUnit incomplete-run messages, and MCP plugin/baseline/tool-args metadata.
- Removed the non-translatable dynamic `__(item["status"])` in `src/blame_engine.py` (`ORIGIN`/`REFACTORING` stay technical English terms).
- Added real translations for the 28 new user-facing keys in `pt_br`, `pt_pt`, `es_es`, `es`, `fr_fr`, `fr` (keeping `es`/`es_es` and `fr`/`fr_fr` identical), allowlisted the 3 technical identity keys (`"  CSV: {path}"`, `"  JSON: {path}"`, `"Plugin: {name}"`), ran `tests/sync_i18n.py` (1896 keys) and bumped `__lang_version__` to `v0.0.47`.
- Added the AST regression guard `TestDisplayedTextUsesI18n` in `tests/test_i18n.py`: every `__()` key must be a string literal; displayed literals in the CLI/TUI/SCM/MCP display sinks must be wrapped in `__()` (formatting-only allowlist of 3 fragments), plus scanner self-tests.
- No `git add`, `git commit` or `git push` was run; all changes remain uncommitted in the working tree.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| src/infrastructure/scm/base.py | fix | Wrapped 9 `ScmNotSupportedError` messages in `__()` |
| src/infrastructure/scm/github_provider.py | fix | Wrapped transfer error and shared remote-parse error message |
| src/infrastructure/scm/gitlab_provider.py | fix | Wrapped move error and shared remote-parse error message |
| src/infrastructure/scm/bitbucket_provider.py | fix | Wrapped shared remote-parse error message |
| src/infrastructure/scm/azure_devops_provider.py | fix | Wrapped 3 `ScmNotSupportedError` messages and shared remote-parse error message |
| src/ui/issue_app.py | fix | Wrapped window subtitle `"{repo} | Branch: {branch}"` in `__()` |
| src/ui/config_app.py | fix | Wrapped `"({count} patterns)"` exclude counter in `__()` |
| src/main.py | fix | Wrapped CSV/JSON path labels, policy tag, score line, file line count and `"Empty diff"` |
| src/domain/linter/sast_finding_mapper.py | fix | Wrapped Gitleaks confirmation suffix in `__()` |
| src/infrastructure/linter/external/bandit_bridge.py | fix | Wrapped Bandit confidence suffix in `__()` |
| src/infrastructure/ci/junit_builder.py | fix | Wrapped the two JUnit incomplete-run messages in `__()` |
| src/mcp_server.py | fix | Wrapped MCP plugin names/descriptions, baseline description and tool-args error |
| src/blame_engine.py | refactor | Removed dynamic `__(item["status"])` key lookup |
| src/updater.py | chore | Bumped `__lang_version__` from `v0.0.46` to `v0.0.47` |
| langs/*.json (6 files) | chore | Added 31 keys, translated 28 per language, removed orphan `"Score:"`, synced sorted (1896 keys) |
| tests/test_i18n.py | test | Added `DISPLAY_SINKS`/`MCP_DECORATORS`/`ALLOWED_DISPLAY_LITERALS`, AST guard helpers, `TestDisplayedTextUsesI18n` (5 tests) and allowlisted 3 technical identity keys |

### Impact
- **Functionality:** no behavior change in English or existing locales; previously untranslated SCM errors, TUI/CLI fragments, linter/CI/MCP messages now follow the active language.
- **Performance:** negligible; one regex/AST guard runs only in tests.
- **Compatibility:** `__lang_version__` bump triggers catalog re-download when the updated `langs/*.json` reach `main`; merge to `main` before publishing a release so OTA does not cache the previous catalogs under the new marker. The removed `"Score:"` key became an orphan and was replaced by the combined score-line key.

### Next steps (if applicable)
- Review the uncommitted changes in the working tree and commit them from the repository root.
- Merge the updated `langs/*.json` and `__lang_version__` bump to `main` together when cutting the next release.
