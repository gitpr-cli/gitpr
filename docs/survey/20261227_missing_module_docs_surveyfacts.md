# Survey facts — Missing module docs: 5 topics × 5 languages, indices and cross-links

- Branch: `develop_natan`
- Date: 2026-12-27
- Request: "Execute o plano docs\plans\develop_natan\20261227_missing_module_docs_plansfacts.md" (then "Reinicie o plano" via `/grill-with-docs`)
- Plan file rewritten: `docs/plans/develop_natan/20261227_missing_module_docs_plansfacts.md`

## Context

The status report `docs/reports/relatorio_estado_v0.0.28.md` describes 48 module sections; the original untracked plan listed 5 topics with no technical documentation in `docs/`:

1. §11 Animated Spinner (`src/spinner.py`)
2. §13 Smart Cache (`src/cache.py`)
3. §31 Embedded Secrets Scan (`src/security_ruleset.py`)
4. §32 SAST Bridges (`src/infrastructure/linter/external/`)
5. §35 Deterministic Suite and CI (`.github/workflows/tests.yml`, `release.yml`)

Verification against code, tests and real file suffixes showed several factual errors in the original plan. The user chose, in the grill round:

- **Plano existente:** rewrite `20261227_missing_module_docs_plansfacts.md` with the corrected plan.
- **Escopo:** 5 topics × 5 languages = 25 files, with the real suffixes `.pt_br`, `.pt_pt`, `.es_es`, `.fr_fr`.
- **Verdade:** code/tests win — docs describe verified behaviour; corrections recorded here; **no code/template changes**.
- **Índices:** README (5 languages), ARCHITECTURE (5 languages), report v0.0.28, and cross-links in existing docs (`version-markers.*`, `check-ci.*`, `linter-regras-customizadas.*`, 5 languages each).

Plan approved via ExitPlanMode.

## Discrepancies: original plan × code/tests

| # | Original plan claimed | Verified fact (source) |
|---|---|---|
| 1 | Language suffixes `.es.md` and `.fr.md` | Real suffixes are `.es_es.md` and `.fr_fr.md` (`docs/*.md` listing; `tests/unit/test_docs_translation_parity.py`) |
| 2 | Link guard at `tests/unit/test_docs_relative_links.py` | Does not exist; `TestDocsRelativeLinks` lives in `tests/test_doc_links.py` (14 tests, 3 in the class) |
| 3 | ADR `docs/adr/0007-*` for secret scanning | `docs/adr/0008-secret-ruleset-location-and-severity.md` and `docs/adr/0017-secret-ruleset-coverage-extension.md`; ADR-0007 is split-apply-safety |
| 4 | `glossary-gitpr-secret-scanning.md` | Real path `docs/plans/glossary-gitpr-secret-scanning.md` |
| 5 | `src/policy/` for policy packs | No such directory; `EffectivePolicy.cache_scope()` is in `src/domain/policy/policy_types.py:186-196` |
| 6 | "263 entradas por idioma" for thinking words | EN `templates/gitpr.thinking-words.md` has 264 words; the 4 translations have 263 each (EN has the extra `Wibbling`); suffix is `""` when `lang.startswith("en")`, else `f".{lang}"` |
| 7 | `reload_thinking_words(force=True)` | Real signatures: `_load_thinking_words(force=False)` and `reload_thinking_words(lang: str, force: bool = False) -> list` |
| 8 | Cache key `diff + instruções + idioma corrente + cache_scope` | Key = `prompt + cache_scope + policy_scope` (`src/core.py:1313`, `1438`, `1704-1711`); `prompt` is the localized instruction from `__()` plus the diff; system instruction `instrucao_sistema` is outside the MD5 |
| 9 | Dedup marker `[Gitleaks + Regex]` | Source `"gitleaks+regex"` rendered as `[Gitleaks+regex:<rule_id>]` plus suffix `(Confirmed by Gitleaks + Static Regex)` (`src/domain/linter/sast_finding_mapper.py`) |
| 10 | `mask_secret_value()` in mapper scope | Defined in `src/infrastructure/linter/external/gitleaks_bridge.py:13-20` |
| 11 | Test `tests/test_displayed_text_uses_i18n.py` | Does not exist; `TestDisplayedTextUsesI18n` is in `tests/test_i18n.py:495` |
| 12 | `tests/test_thinking_words.py` | Referenced in the original plan; the spinner facts were verified against `src/spinner.py` and the templates |
| 13 | `linter-regras-customizadas` "Known gaps in this version" (unquoted assignments not caught, missing `ASIA`/`github_pat_`/`xoxc-`/`xoxd-`, no left boundary) | Contradicts `src/security_ruleset.py`: unquoted assignments **are** caught, extended prefixes covered, left boundary `(?<![a-zA-Z0-9])` exists, placeholder/runtime filters exist. Fixed in EN and pt_br; documented |
| 14 | "network guards in `tests/conftest.py`" | Root conftest has **no** network guard; guards live in `tests/demo/conftest.py` (also `no_api_keys`), `tests/integration/conftest.py`, `tests/split/conftest.py`, `tests/badge/conftest.py` (also `no_linter_metrics`) |
| 15 | `~/.gitpr/.env` created by test isolation | Created by the workflow steps (`tests.yml`, `release.yml`), not by the conftest |
| 16 | Report §31 artefact "ADR-007" | Corrected to `ADR-0008` + `ADR-0017` links |
| 17 | Translated doc links target `outro.<suffix>.md` | `TestDocsRelativeLinks` only checks existence; existing `ARCHITECTURE.*` translations use untranslated targets like `skill-template.md` — matched that convention in ARCHITECTURE; new docs use translated targets elsewhere |

## Facts gathered before the change

- Docs contract: 5 languages (`.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`); 54 base topics / 270 files before, 59 base topics / 295 files after.
- `tests/unit/test_docs_translation_parity.py`: structural signature (heading tuple, `|` lines, bullets `^\s*[-*]\s`, lines starting with ```` ``` ````) identical across 5; content inside fences ignored. `_PARITY_EXCEPTIONS` (5 entries): `check-ci` ("fences 12 vs 10"), `git-hooks-locais`, `git-status`, `linter-regras-customizadas` ("headings 16 vs 14 (pt_br) / 10, table rows 9 vs 0 in three languages"), `mentor-mode`. `_EN_ONLY = {}`. `test_parity_exceptions_are_still_real` asserts `any(translated signature != english)` — the reason strings are descriptive only.
- `tests/test_doc_links.py` → `TestDocsRelativeLinks` scans top-level `docs/*.md`, ignoring external URLs, anchors, inline code and fences; every relative link must resolve on disk.
- Existing docs use H1 with emoji, intro, `---`, numbered `## N.` sections, tables, fences, final `## N. Related Documentation`.
- Many repo docs/READMEs/ARCHITECTURE/report files use CRLF; new docs are LF. Edits preserved per-file newline (`open(..., newline='')`, detect `b'\r\n' in raw`).

### §11 Animated Spinner
- `Spinner(quiet=False)`: braille `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` in a background thread; `_load_thinking_words(force=False)` order: valid `.env` → HTTP download (`urlopen(..., timeout=10)` from `raw.githubusercontent.com/natanfiuza/gitpr/refs/heads/main/templates/gitpr.thinking-words{_LANG_SUFFIX}.md`, writes `SPINNER_THINKING_WORDS` pipe-joined and `THINKING_WORDS_VERSION`) → stale `.env` → `_FALLBACK_WORDS` (10 words).
- OTA gate: `needs_update = force or os.getenv("THINKING_WORDS_VERSION") != __lang_version__`; after download `set_key(env_file, "THINKING_WORDS_VERSION", __lang_version__)`.
- Parser ignores `#` lines, splits on `;`; `load_dotenv` wrapped in try/except.
- Not used in the commit TUI: `CommitApp` (`src/ui/commit_app.py`) shows `CommitProgressScreen` (`src/ui/pr_publish_app.py:364`) and redirects `sys.stdout` to `os.devnull`; `--hook` uses `Spinner(quiet=False)` (`src/main.py:3445-3471`).

### §13 Smart Cache
- Base `get_cache_base_dir()` = `~/.gitpr/cache/prompts`; key `generate_md5(text)`; file `<action_folder>/<md5>.json` with `md5`, `repo`, `branch`, `author`, `datetime`, `action_type`, `prompt`, `response`, optional `diff`.
- `action_folder_map` (`src/core.py:1291-1298`): `pr→pr_desc`, `commit→commit`, `review|fullreview|filereview→review`, default `misc`.
- Key MD5 = `prompt + cache_scope + policy_scope` (`core.py:1313`, `1438`, `1704-1711`); `cache_scope` from `DiffSource.cache_scope` (`src/review/diff_source.py:64`: `""` local, `::diff-source::pr-N` remote; `remote_pr.py:269-280` uses `identifier=f"pr-{pr_number}"`); `policy_scope` = `EffectivePolicy.cache_scope()` (`src/domain/policy/policy_types.py:186-196`: `""` or `::policy::<name>@<version>::<checksum>`).
- Cache hit returns immediately at `core.py:1438-1454` (log `cache_hit=True`) before `call_ai_model`; `--pre-save` dump lives in `src/ai_providers.py:120-121, 328-329` under `PRE_SAVE_ENABLED`.
- `save_cached_response(..., meta_raw=None, reviewed_diff=None)`, `resolve_last_review`, `get_cached_pr_descriptions` (filters by `repo` + `branch`).

### §31 Secret scanning
- `src/security_ruleset.py` `SECURITY_RULES`: 7 rules, all `extensions: ["*"]`, merged at the end of `load_linter_rules()` after project rules and plugins. Regexes: AWS `(?<![A-Z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}`; GitHub `(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{82,})`; Slack `xox[baprscd]-[A-Za-z0-9-]{10,}`; Google `AIza[0-9A-Za-z\-_]{35}`; private key `-----BEGIN [A-Z ]*PRIVATE KEY-----`; DB `(mysql|postgres|postgresql|mongodb(\+srv)?)://[^:\s]+:[^@\s]+@`; generic with left boundary, quoted/unquoted ≥6 chars, placeholder and runtime filters (`true/false/null/none`, `$`, `process.`, `os.`, `env(`).
- Messages via `__()` with only `{file_name}`/`{line_number}` — never echo the value.
- Config `src/config.py:832-842`; opt-out `GITPR_LINTER_SECURITY` (fail-open, only `false/0/no/off/n` disables) and `GITPR_LINTER_SECURITY_DISABLED_RULES` (`;`-separated); schema `src/config_schema.py:988-1007`; `tests/conftest.py` pins `GITPR_LINTER_SECURITY=false`; tests `tests/test_security_ruleset.py` (77 scenarios).

### §32 SAST bridges
- `src/infrastructure/linter/external/`: `base_bridge.py` (`is_available()`, `resolve_binary_path()`, `_execute_subprocess(argv, cwd=None, timeout=60)` with `capture_output=True, stdin=DEVNULL, text=True, encoding="utf-8", errors="replace", shell=False`), `semgrep_bridge.py` (`--config auto --json --timeout <t> <files>`, subprocess timeout = timeout+15, source `semgrep`, category `security/sast`), `gitleaks_bridge.py` (per file `detect --source <file> --no-git --report-format json --report-path <tmp> --exit-code 0` in `TemporaryDirectory`, severity error, source `gitleaks`, category `security/secret`, message `f"{desc} [{masked_val}]"`, `mask_secret_value()` at lines 13-20), `bandit_bridge.py` (`-f json <py_files>`, only `.py`, HIGH+HIGH error / HIGH or MEDIUM warning / rest info, source `bandit`).
- `src/domain/linter/sast_finding_mapper.py`: `format_finding_message` → `🚨 [{source.capitalize()}{':' + rule_id if rule_id}] {message} ({file_path}, Line {line_start})`; `deduplicate_secret_findings(regex_alerts, sast_findings)` merges only `source == "gitleaks"` with a regex alert on the same `(file_path lower/forward-slash, line_start)` → source `"gitleaks+regex"`, suffix `(Confirmed by Gitleaks + Static Regex)`.
- `src/linter_engine.py`: `_run_sast_bridges` (:343) warns `"⚠️ SAST tool '{tool}' is enabled in config but was not found in PATH."`; `parse_diff_and_lint` (:396) `sast_config = {} if skip_external else load_sast_config()`; whole-file mode (:475-504), diff mode (:578-611, `target_files=list(modified_files.keys())`, `diff_only=True`, only `+` lines). `skip_external=True` in `src/main.py:11253` and `src/review/remote_pr.py:292`; `gitpr check` runs bridges (`src/application/use_cases/run_check.py:118` → `collect_linter_findings` in `create_baseline.py:143`).
- `load_sast_config` (`src/config.py:909-964`): defaults `semgrep {enabled:False, timeout_seconds:60}`, `gitleaks {enabled:False, timeout_seconds:30}`, `bandit {enabled:False, timeout_seconds:45, only_if_python_detected:True}` → `.gitpr.linter.yml` `sast` with fallback `linter.external` → `GITPR_SAST_{SEMGREP,GITLEAKS,BANDIT}_ENABLED` (true only `true/1/yes/y`) and `_TIMEOUT` (positive int). Schema registers only `_ENABLED` (default `"false"`, not seeded, `src/config_schema.py:1010-1038`).
- Tests: `tests/infrastructure/linter/external/` (14 scenarios) and `tests/domain/linter/test_sast_finding_mapper.py` (2 scenarios).

### §35 Testing and CI
- Run: `python -m pytest tests/ -q`; `pip install -e . && pip install pytest`; CLAUDE.md/`tests/README.md` mention `pipenv run pytest -v`; fresh profile `mkdir -p ~/.gitpr && touch ~/.gitpr/.env` asserted by `tests/demo/test_demo_isolation.py`.
- `tests/conftest.py` pins: `GITPR_SHOW_LOGS=false`, `GITPR_SKIP_UPDATE_CHECK=true` (CLI `unittest.TestCase` suites don't receive autouse fixtures; `tests/test_updater.py` clears it), `GITPR_SKIP_PROJECT_CONFIG_SEED=true`, `GITPR_LANG=en_us`, `LANG_VERSION=__lang_version__`, `GITPR_ISSUE_AUTOCLOSE=true`, `GITPR_LINTER_SECURITY=false`. Autouse fixtures `english_interface`, `no_hook_script_sync` (patches `src.main.check_and_update_hooks_scripts` to no-op only if `src.main` already imported). No network guard in root conftest.
- Sub-conftest network guards (`no_network` blocking `socket.socket.connect`, `connect_ex`, `socket.create_connection` and HTTP clients, loopback excepted): `tests/demo/conftest.py` (plus `no_api_keys`), `tests/integration/conftest.py`, `tests/split/conftest.py`, `tests/badge/conftest.py` (plus `no_linter_metrics`).
- Workflows: `tests.yml` (push `main`/`develop_natan`, PR `main`/`master`; ubuntu-latest; matrix 3.10/3.13 `fail-fast: false`; `pip install -e . && pip install pytest`; `mkdir -p ~/.gitpr && touch ~/.gitpr/.env`; `python -m pytest tests/ -q`); `release.yml` (push tags `v*`, PR changing workflow, `workflow_dispatch`; jobs `test`→`build`→`publish-pypi`→`github-release`; Py 3.11; tag `v*` == `v{__version__}`; `python -m build`; `twine check --strict dist/*`; `pypa/gh-action-pypi-publish@release/v1` with OIDC `id-token: write`, environment `pypi`; `softprops/action-gh-release@v2`, `contents: write`); `extension.yml` (PR `extensions/**` + workflow, tags `ext-v*`, `workflow_dispatch`; Py 3.11 + Node 20; `npm install`/`npm test`/`npm run package`; VSIX upload; `publish-marketplaces` with independent `VSCE_PAT`/`OVSX_PAT`; `dry_run` input); `pr-review.yml` (PR `main`/`master`, `fetch-depth: 0`, `natanfiuza/gitpr@main`, provider `gemini`, `GEMINI_API_KEY`).
- Structural guards: `test_docs_translation_parity.py`, `TestDocsRelativeLinks` (`tests/test_doc_links.py`), `TestDisplayedTextUsesI18n` (`tests/test_i18n.py:495`), `tests/unit/test_version_consistency.py` (5 tests); extension Mocha suite `extensions/vscode/src/test/mcp_client.test.ts` (`npm test` = `tsc && mocha ./out/test/**/*.test.js`, `npm run package` = `vsce package --no-dependencies`).

## Facts reported after implementation

- Created 25 docs: `docs/{animated-spinner,smart-cache,secret-scanning,sast-bridges,testing-and-ci}{,.pt_br,.pt_pt,.es_es,.fr_fr}.md` — structural signature identical across the 5 languages per topic; new docs LF.
- README ×5: 5 new bullets (3 in DevOps & CI/CD: `secret-scanning`, `sast-bridges`, `testing-and-ci`; 2 in Core Features: `animated-spinner`, `smart-cache`); translated README URLs carry `?lang=pt_br|pt_pt|es|fr`.
- ARCHITECTURE ×5: +5 bullets in `Detailed Documentation` (`animated-spinner.md`, `smart-cache.md`, `secret-scanning.md`, `sast-bridges.md`, `testing-and-ci.md`), untranslated targets matching the existing translated-entry convention, translated descriptions.
- `docs/reports/relatorio_estado_v0.0.28.md` (PT-BR/CRLF preserved; 1044 → 1049 lines): §11 thinking words 264/263 + doc line; §13 doc line; §31 artefacts corrected to ADR-0008 + ADR-0017 + doc line; §32 dedup bullet corrected to source `gitleaks+regex` / `[Gitleaks+regex:<rule_id>]` / suffix `(Confirmed by Gitleaks + Static Regex)` + doc line; §35 doc line.
- `docs/version-markers.*` ×5: +1 bullet linking `animated-spinner.<suf>.md` (CRLF preserved).
- `docs/check-ci.*` ×5: new final `## 8. Related Documentation` section (translated title) with 2 bullets (`secret-scanning.<suf>`, `sast-bridges.<suf>`), identical structure in all 5; exception "fences 12 vs 10" still diverging.
- `docs/linter-regras-customizadas.*` ×5: EN + pt_br tables and placeholder paragraph updated (extended prefixes, placeholder variants, runtime filter); "Known gaps in this version" / "Lacunas conhecidas nesta versão" replaced by "Coverage notes for the generic rule" / "Notas de cobertura da regra genérica" matching `src/security_ruleset.py`; all 5 get `---` + 2 bullets linking `secret-scanning.<suf>` and `sast-bridges.<suf>` (pt_pt/es_es/fr_fr get no new heading, preserving the parity exception).
- Plans file rewritten with the corrected plan and grill decisions; this survey created.
- Results: `PYTHONIOENCODING=utf-8 python -m pytest tests/unit/test_docs_translation_parity.py tests/test_doc_links.py -q` → 17 passed. Counts: 59 base topics `docs/*.md` (un-suffixed), 295 top-level `docs/*.md`; each of the 5 slugs has all 5 suffixes.
- No `git add`/`commit`/`push` performed; `.gitpr/reports/pr_desc/develop_natan_20261226211036_PR_DESC.md` untouched; no code/template changes.
- Temp helper script `fix_linter_docs.py` lived outside the repo (Windows temp dir).
