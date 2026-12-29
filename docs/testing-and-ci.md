# 🧪 Testing and CI

GitPR ships with a plain pytest suite under `tests/` and four GitHub Actions workflows under `.github/workflows/`. The suite is meant to be hermetic: `tests/conftest.py` pins the environment before any project module is imported, autouse fixtures protect the developer's real profile, and the network-heavy areas add their own socket guards. This page covers how to run the suite, what the pins and fixtures do, and what each workflow checks.

---

## 1. Running the Suite Locally

- **Command:** `python -m pytest tests/ -q` — the exact command the workflows run; install the package first with `pip install -e . && pip install pytest`. `CLAUDE.md` and `tests/README.md` also list `pipenv run pytest -v` and show how to run a single file, class or test.
- **Fresh profile:** the demo suite (`tests/demo/test_demo_isolation.py`) asserts that `~/.gitpr` exists, so a fresh machine needs `mkdir -p ~/.gitpr && touch ~/.gitpr/.env` — the same step both workflows run before pytest.
- **No setup code:** a normal run needs no changes; the pins below live in `tests/conftest.py` and are applied at import time, before any project module is loaded.

---

## 2. The Environment Pins (`tests/conftest.py`)

The root conftest sets the environment at import time. Every `load_dotenv()` in the codebase runs with `override=False`, so a variable already in the environment is never overwritten by the developer's real profile — which is what makes these pins hold for the whole run.

- `GITPR_SHOW_LOGS=false` — keeps the suite from burying the real `~/.gitpr/logs` usage history under hundreds of test invocations.
- `GITPR_SKIP_UPDATE_CHECK=true` — mutes the mandatory update gate; the CLI suites are `unittest.TestCase` classes that autouse fixtures never reach, so an env switch is the only hook that covers them (`tests/test_updater.py` clears it to exercise the gate itself).
- `GITPR_SKIP_PROJECT_CONFIG_SEED=true` — stops `cli()` from seeding `.gitpr/conf/gitpr.config.yml` into the checkout during the `CliRunner` tests.
- `GITPR_LANG=en_us` — pins the language to English, because English needs no translation file and assertions name the English keys; it also short-circuits `get_translations()` before the OTA download and its `set_key(LANG_VERSION)`.
- `LANG_VERSION=__lang_version__` — set after the `src.i18n` import so the marker is already at the code's version; `get_translations()` then skips the download for every language a test switches to.
- `GITPR_ISSUE_AUTOCLOSE=true` — set after the same import so the configuration screen does not flag it as "set in the shell"; it keeps the PR-flow tests on the autoclose path regardless of the developer's profile.

---

## 3. Autouse Fixtures and Network Guards

- **`english_interface`** (autouse) — resets `GITPR_LANG`, `i18n.CURRENT_LANG` and `i18n.TRANSLATIONS` around every test, because the configuration screen and the MCP tool path re-apply the profile's language mid-run and never put the previous value back.
- **`no_hook_script_sync`** (autouse) — patches `src.main.check_and_update_hooks_scripts` to a no-op when `src.main` is already imported, so a CLI test never downloads hook scripts into `.git/hooks` or re-reads the real profile with `override=True`; importing `src.main` here would pull the AI stack into unrelated runs, so the attribute is patched only if the module is already loaded.
- **Network guards live per area:** `tests/demo/conftest.py`, `tests/integration/conftest.py`, `tests/split/conftest.py` and `tests/badge/conftest.py` each carry an autouse `no_network` fixture that blocks `socket.socket.connect`, `connect_ex`, `socket.create_connection` and the HTTP clients, loopback excepted; `tests/demo/conftest.py` also defines `no_api_keys`, and `tests/badge/conftest.py` a `no_linter_metrics` fixture that keeps the linter's telemetry out of the real profile. The root conftest has no network guard of its own.

---

## 4. The Workflows

| Workflow | File | Trigger | What it does |
| :--- | :--- | :--- | :--- |
| Tests | `tests.yml` | push to `main`/`develop_natan`; PR to `main`/`master` | `ubuntu-latest`, matrix Python 3.10 and 3.13 with `fail-fast: false`: installs the package editable plus pytest, creates `~/.gitpr/.env`, runs `python -m pytest tests/ -q` |
| Release | `release.yml` | tag `v*`, PR changing the workflow, `workflow_dispatch` | jobs `test` → `build` → `publish-pypi` → `github-release` |
| Editor Extension | `extension.yml` | PR changing `extensions/**` or the workflow, tag `ext-v*`, `workflow_dispatch` | Python 3.11 + Node 20: installs the package editable, runs `npm install`, `npm test` and `npm run package`, uploads the VSIX |
| GitPR Review | `pr-review.yml` | PR to `main`/`master` | checks out with `fetch-depth: 0` and runs `natanfiuza/gitpr@main` with the `deepseek` provider |

- **Release gates:** `release.yml` runs the suite on Python 3.11 and has `build` fail when a `v*` tag differs from `v{__version__}`; it then runs `python -m build` and `twine check --strict dist/*`, publishes with `pypa/gh-action-pypi-publish@release/v1` (OIDC `id-token: write`, environment `pypi`) and creates the GitHub release with `softprops/action-gh-release@v2`.
- **Extension gates:** `extension.yml` fails when an `ext-v*` tag differs from `ext-v{package.json version}`; the marketplace step publishes to VS Code and Open VSX independently, skipping whichever of `VSCE_PAT`/`OVSX_PAT` is missing, and the manual `dry_run` input skips publishing.
- **Forge review:** `pr-review.yml` delegates the PR review itself to the published GitPR action, with the key read from the `DEEPSEEK_API_KEY` secret.

---

## 5. The Shape of the Suite

- **Layout:** `tests/` holds the CLI and feature tests (`test_*.py`) and mirrors the source tree in packages — `tests/unit/`, `tests/domain/`, `tests/infrastructure/`, `tests/application/`, `tests/review/`, `tests/scm/`, `tests/fix/`, `tests/split/`, `tests/badge/`, `tests/demo/`, `tests/integration/` and `tests/issue_autoclose/`; `tests/README.md` describes how to run the suite and how to add a test.
- **Structural guards:** `tests/unit/test_docs_translation_parity.py` checks that every top-level doc topic has its four translations with the same structural signature (with an explicit exception list that must keep diverging), `TestDocsRelativeLinks` in `tests/test_doc_links.py` checks that every relative link in `docs/*.md` resolves, `TestDisplayedTextUsesI18n` in `tests/test_i18n.py` checks that displayed text goes through `__()`, and `tests/unit/test_version_consistency.py` checks that the version strings agree.
- **Extension suite:** the VS Code/Cursor extension keeps its own Mocha tests in `extensions/vscode/src/test/mcp_client.test.ts` — compiled by `npm run compile` and run by `npm test` (`tsc && mocha ./out/test/**/*.test.js`); `npm run package` builds the VSIX with `vsce package --no-dependencies`.

---

## 6. Related Documentation

- [check-ci.md](check-ci.md) — the CI kit for running GitPR's linter in your own pipelines.
- [github-ci-linter.md](github-ci-linter.md) — the GitHub Actions linter integration.
- [editor-extension.md](editor-extension.md) — the VS Code/Cursor extension shipped by `extension.yml`.
- [secret-scanning.md](secret-scanning.md) — the ruleset the suite switches off with `GITPR_LINTER_SECURITY=false`.
- [ARCHITECTURE.md](ARCHITECTURE.md) — module map and design overview.
