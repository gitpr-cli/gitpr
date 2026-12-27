# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
feat: localize displayed strings and enforce display coverage
```

---

## 🎯 Summary

User-facing text in several paths bypassed the translation layer, so non-English locales received hard-coded English in CLI output, SCM error messages, reports (JUnit XML), linter findings, MCP metadata and TUI widgets. At the same time, dynamic `__()` keys were invisible to the i18n sync tooling and silently never translated. This change routes all displayed literals through `__()`, adds the missing dictionary entries (with the language-pack version bump), and introduces AST-based tests that make future regressions fail the build.

## 🛠️ Technical Changes

- Wrap displayed literals in `__()` across `src/main.py` (`metrics_export`, `baseline_show`, `risk`), `src/mcp_server.py` (plugin prompts, tools catalog, tool-arg errors), `src/ui/config_app.py`, `src/ui/issue_app.py`, `src/blame_engine.py`, `src/domain/linter/sast_finding_mapper.py`, `src/infrastructure/ci/junit_builder.py`, `src/infrastructure/linter/external/bandit_bridge.py`, and SCM providers (`base`, `github`, `gitlab`, `bitbucket`, `azure_devops`).
- Consolidate provider-specific remote URL parsing errors into a parameterized key `Could not parse {provider} repository from remote URL: {remote_url}`.
- Add new message keys to `langs/{es,es_es,fr,fr_fr,pt_br,pt_pt}.json` and bump `__lang_version__` from `v0.0.46` to `v0.0.47`.
- Remove the now-unused `Score:` key and replace it with `  |  Score: {score}/100 (v{version})`.
- Extend `tests/test_i18n.py` with display-sink scanning (`DISPLAY_SINKS`, `MCP_DECORATORS`), a literal-key check for `__()`, and `ALLOWED_IDENTITY_TERMS`/`ALLOWED_DISPLAY_LITERALS` allowlists.
- Add `TestDocsRelativeLinks` in `tests/test_doc_links.py` to verify every relative Markdown link in `docs/*.md` resolves, skipping code spans, fenced blocks, anchors and external URLs.
- Drop the obsolete `skill-template` exception from the docs translation parity test.

## ⚠️ Impact/Warnings

- No database or environment variable changes; no new dependencies.
- Translation asset version bumped (`__lang_version__` `v0.0.46` → `v0.0.47`): existing installs must refresh the language pack to pick up the new keys.
- New i18n keys must remain strict string literals — dynamic keys now fail `test_every_i18n_key_is_a_string_literal`.
- Adding new user-visible text requires wrapping it in `__()`; intentional exceptions must be registered in `ALLOWED_DISPLAY_LITERALS` or the identity-term allowlist, and docs with localization variants must stay in structural parity.

close #354

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/no_issues.svg?color=brightgreen&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)