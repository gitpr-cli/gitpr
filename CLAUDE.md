# CLAUDE.md - GitPR CLI

## About the project

**GitPR** is a Python CLI for automating Pull Requests, commits, code review, and issue creation using AI (Google Gemini and DeepSeek). Distributed exclusively via PyPI (`pip install gitpr-cli`) — there is no standalone binary.

- **Author:** Natan Fiuza (contato@natanfiuza.dev.br)
- **Current version:** 1.10.1 (Canonical SSOT in `src/updater.py`)
- **Python:** >= 3.10
- **Main branch:** `main`
- **Development branch:** `develop_natan`
- **License:** LGPL-2.1

## Architecture

```
src/
├── main.py           # CLI (Click) — command and flag routing
├── core.py           # Orchestration — git ops, AI prompts, cache, skills
├── config.py         # Configuration, .env, API keys, models
├── security.py       # Fernet encryption (API keys at rest)
├── cache.py          # Local AI response cache (MD5)
├── ai_providers.py   # Unified AI call layer (Gemini + DeepSeek)
├── spinner.py        # Animated braille spinner with thinking words
├── i18n.py           # Internationalization engine (Laravel-inspired __() function)
├── linter_engine.py  # Static analysis with regex (YAML rules)
├── blame_engine.py   # Code archaeology with git blame + AI
├── issue_engine.py   # AI-powered issue draft creation
├── fix/              # Sub-package: review findings as reviewable patches (ADR-0005)
│   ├── __init__.py       # Package marker (required for setuptools discovery)
│   ├── patch_provenance.py       # Data contract (safety classes, candidates, results)
│   ├── patch_extractor.py        # Fenced code blocks → validated unified diffs
│   ├── patch_safety_classifier.py # SAFE / REVIEW_REQUIRED / EXPERIMENTAL (pure, no I/O)
│   ├── patch_applier.py          # DEPRECATED shim → delegates to infrastructure/git/patch_applier.py
│   ├── fix_history.py            # .gitpr/fix_history.json (what --rollback reads)
│   ├── apply_fix.py              # review → AI findings → classify → dry-run/apply
│   └── rollback_fix.py           # history → git apply --reverse
├── review/           # Sub-package: remote PR review (gitpr review-pr)
│   ├── __init__.py       # Package marker (required for setuptools discovery)
│   ├── diff_source.py            # DiffOrigin + DiffSource (provenance + cache scope, pure data)
│   ├── diff_normalizer.py        # newline normalization, diff validation, Python-side smart excludes
│   ├── render.py                 # compose/write the review artefact — shared with the local flows
│   └── remote_pr.py              # forge → diff → engine → linter → optional comment
├── split/            # Sub-package: atomic commits by hunk (gitpr split, ADR-0007)
│   ├── __init__.py       # Package marker (required for setuptools discovery)
│   ├── split_plan.py             # Data contract: SplitError, Hunk, OpaqueSection, ChangeUnit, HunkGroup, SplitPlan
│   ├── hunk_parser.py            # parse_units() / build_patch() — pure text↔model, never runs git
│   ├── hunk_grouper.py           # Prompt rendering, budget/trimming, the AI grouping call, response validation
│   ├── generate_split_plan.py    # diff → units → groups → conflict pre-validation → messages. Read-only
│   └── apply_split_plan.py       # The only split module that mutates: selective staging + one commit per group
├── infrastructure/   # Boundary code shared by features
│   ├── scm/              # Multi-forge SCM abstraction (ScmProvider)
│   │   ├── __init__.py       # Public re-exports (contract, providers, factory)
│   │   ├── base.py           # ScmProvider ABC, dataclasses, ScmProviderError
│   │   ├── github_provider.py / gitlab_provider.py / bitbucket_provider.py / azure_devops_provider.py
│   │   └── factory.py        # resolve_scm_provider() + detect_provider_from_remote()
│   └── git/
│       ├── patch_applier.py      # git apply --check/apply/--reverse + --cached wrappers, branch, status
│       └── selective_stager.py   # stage_hunks / check_units_at_head / unstage_all / index_is_clean
├── github_api.py     # DEPRECATED shim → delegates to github_provider.py
├── tui_issue.py      # SCM token validation (validate_or_request_scm_token) + TUI entry point
├── ui/               # Sub-package: TUI components (Textual)
│   ├── __init__.py       # Package marker (required for setuptools discovery)
│   ├── help_screen.py    # Help modal (F1) — shortcuts and instructions
│   └── issue_app.py      # Main TUI app — issue editing and submission
└── updater.py        # Version check (PyPI), mandatory update block, version markers

scripts/
├── pre-commit-template.sh          # Pre-commit hook for local linting
└── prepare-commit-msg-template.sh  # Prepare-commit-msg hook for AI message generation

templates/            # Remote templates served from GitHub (--skill)
├── gitpr.blame.md              # EN: blame analysis rules
├── gitpr.blame.pt_br.md        # PT-BR: blame analysis rules
├── gitpr.commit.md             # EN: commit message rules
├── gitpr.commit.pt_br.md       # PT-BR: commit message rules
├── gitpr.filereview.md         # EN: full file review rules
├── gitpr.filereview.pt_br.md   # PT-BR: full file review rules
├── gitpr.fix.md                # EN: review findings → patch persona
├── gitpr.fix.pt_br.md          # PT-BR: review findings → patch persona
├── gitpr.issue.md              # EN: issue generation rules
├── gitpr.issue.pt_br.md        # PT-BR: issue generation rules
├── gitpr.linter.yml            # EN: linter rules
├── gitpr.linter.pt_br.yml      # PT-BR: linter rules
├── gitpr.pr.md                 # EN: PR description rules
├── gitpr.pr.pt_br.md           # PT-BR: PR description rules
├── gitpr.review.md             # EN: code review rules
├── gitpr.review.pt_br.md       # PT-BR: code review rules
├── gitpr.release.md            # EN: release notes rules
├── gitpr.release.pt_br.md      # PT-BR: release notes rules
├── gitpr.release.pt_pt.md      # PT-PT: release notes rules
├── gitpr.release.es_es.md      # ES-ES: release notes rules
├── gitpr.release.fr_fr.md      # FR-FR: release notes rules
├── gitpr.smart-excludes.json   # Smart diff pathspec exclusions (language-independent)
└── gitpr.thinking-words.md     # Spinner thinking words list

langs/                # Language translation files
└── pt_br.json        # Portuguese (Brazil) translations

tests/
├── test_core.py      # Unit tests (unittest + mock)
├── fix/              # gitpr fix tests (real git repos via fix/git_fixture.py)
└── scm/              # Multi-forge SCM tests (contract, providers, factory, wizard)

docs/
├── ARCHITECTURE.md
├── auto-update.md              # Auto-Updater documentation
├── blame-arqueologo.md         # Code Archaeologist documentation
├── code-review-ia.md           # AI Code Review documentation
├── commit-message-ia.md        # AI Commit Message documentation
├── fix-command.md              # gitpr fix (review findings as patches) documentation
├── review-pr.md                # gitpr review-pr (remote pull request review) documentation
├── git-hooks-locais.md         # Local Git Hooks documentation
├── github-pat-integration.md   # GitHub Token (PAT + Fernet) security
├── issue-tui-help.md           # TUI Issue interface guide
├── linter-regras-customizadas.md  # Custom Linter rules documentation
├── map-reduce-diff.md          # Map-Reduce chunking for huge diffs
├── pr-descricao-padrao.md      # Default PR description mode
├── providers-ia.md             # AI Providers documentation
├── skill-template.md           # Skills and Templates system
├── untracked-files.md          # Untracked files explanation
├── claude-code/reports/        # Claude Code task reports
├── plans/                      # Development plans
└── assets/                     # logo.png, logo.psd, progit.pdf
```

**Design patterns:** Facade/Mediator (`core.py`), Strategy (`ai_providers.py`), modular separation by responsibility. The `src/ui/` sub-package isolates visual components (Textual) from business logic.

### Main command flow

| Flag                     | Action                  | Pipeline                                                                 |
|--------------------------|------------------------|---------------------------------------------------------------------------|
| *(default)*              | PR publisher (TUI)     | `git fetch` → diff against `origin/main` → AI → `.md` → Textual TUI → POST to GitHub |
| `--no-publish`           | PR description only    | Same as default, but saves the `.md` locally without opening the TUI       |
| `--no-edit`              | Direct PR publish      | Same as default, but auto-commits and POSTs directly (skips the TUI)      |
| `--base <branch>`        | PR base override       | Target base branch for the PR (overrides the project file and `PR_DEFAULT_BASE`) |
| `-c` / `--commit`        | Commit message         | `git diff HEAD` → AI → console (Conventional Commits)                     |
| `-r` / `--review`        | Local code review      | `git diff HEAD` → AI + Linter → `.txt`                                    |
| `-f` / `--fullreview`    | Full code review       | `git fetch` → diff against remote base → AI + Linter → `.txt`             |
| `fix` (subcommand)       | Apply review findings   | last cached review → AI findings → `git apply --check` → classify → dry run (or `--apply`) |
| `review-pr` (subcommand) | Remote PR review        | forge API → PR diff (no checkout) → smart excludes in Python → AI + Linter (YAML only) → `.txt` (+ comment with `--post-comment`) |
| `release` (subcommand)   | Release notes           | previous version section of the changelog → `git log` range → classify → drop already-released → AI summary → `CHANGELOG.md` + `.gitpr/reports/release/` artifact (+ forge release with `--publish`) |
| `split` (subcommand)     | Atomic commits by hunk  | `git diff HEAD` (own flags) → hunks/units → one AI grouping call → `git apply --cached --check` pre-validation → one commit per group, message per group (dry run by default; writes only with `--apply`) |
| `-i` / `--input`         | File audit             | Entire file → AI (uses `.gitpr.filereview.md`)                            |
| `-l` / `--linter`        | Static linter          | `git diff` → YAML regex + external linters → console/TUI (no AI)          |
| `--linter-setup`         | Linter wizard          | Interactive setup of external linters (Checkstyle bridge presets)         |
| `-is` / `--issue`        | Issue via TUI          | `git diff` → AI (draft) → Textual TUI → save .md or POST to the forge     |
| `-is -ht` / `--history`  | Epic/Release issue     | `git log` + PR cache → AI → TUI                                           |
| `-is -b <file:lines>`    | Technical debt issue   | `git blame` timeline → AI → TUI                                           |
| `-b` / `--blame`         | Code archaeology       | `git blame` → AI classifies commits → timeline + summary                  |
| `-ch` / `--chat`         | Interactive chat       | `git diff` → Textual TUI (`ChatApp`) → pair programming with auto-patch   |
| `--init`                 | SCM forge wizard       | Detects the repository's forge, validates the token, configures SCM       |
| `--install`              | Setup wizard           | Interactive wizard for templates, hooks, MCP, and API keys                |
| `-s` / `--skill`         | Download templates      | Download `.gitpr.*.md` into `.gitpr/skill/` (never overwrites)            |
| `-ih` / `--installhooks` | Install hooks           | Download + install hooks in `.git/hooks/`                                  |
| `metrics` (subcommand)   | Telemetry & metrics    | Summary, `export` CSV/JSON, `dashboard` TUI, `migrate`, `prune`, `purge`  |
| `--status`               | Environment status      | Report provider, keys, versions, and local configuration state            |
| `--plugins`              | Plugin management       | List and manage global plugins (linter rules + MCP prompts)              |
| `--mcp` / `gitpr-mcp`    | MCP server              | Starts the stdio Model Context Protocol server for IDE/agent integration  |
| `-u` / `--update`        | Update                  | Check PyPI → print the `pip install --upgrade gitpr-cli` command          |
| `-h` / `--help`          | Contextual help         | Alone: all options. With flag: feature-specific help + docs link          |
| `--provider`             | Force AI provider       | `gemini`, `deepseek`, or `ollama` (overrides default config)              |
| `--lang <lang>`          | Override language       | Forces interface language (`en_us`, `pt_br`, `pt_pt`, `es_es`, `fr_fr`)   |

## Stack

| Component        | Technology                             |
|------------------|----------------------------------------|
| CLI framework    | Click >= 8.0.0                         |
| TUI (issues, PRs)| Textual (ModalScreen, App, bindings)   |
| AI (Gemini)      | `google-genai` SDK                     |
| AI (DeepSeek)    | `openai` SDK (API compatible)          |
| GitHub API       | `requests` (REST, PAT via header)      |
| i18n             | Custom `__()` engine (Laravel-inspired) |
| Config/Build     | `pyproject.toml` + setuptools >= 61    |
| Encryption       | `cryptography.fernet` (symmetric)      |
| Linter           | `pyyaml` (rules) + regex               |
| Testing          | `pytest` + `unittest.mock`             |
| Packaging        | PyPI package (wheel + sdist)           |
| Virtual env      | Pipenv (Pipfile)                       |

## Commands

```bash
# Install dependencies (pipenv)
pipenv install --dev

# Install dependencies (pip)
pip install -e .

# Run (dev mode)
pipenv run python run.py

# Run tests
pipenv run pytest -v
# or
python -m pytest tests/ -v
python -m unittest discover tests -v

# Publish to PyPI
pipenv run python -m build
pipenv run twine upload dist/*
```

## Code preferences

### Python style
- **Language:** All variable names, function names, comments, and docstrings MUST be written in **English**
- **Encoding:** UTF-8 with `errors='replace'` for all file reads — NEVER use `errors='strict'` or bare `errors='ignore'`
- **Docstrings:** Free format (not strict Google/NumPy), in English
- **Typing:** Type hints are welcome but not mandatory — use where it improves clarity
- **Organization:** Each module has a single, clear responsibility. TUI components isolated in `src/ui/`
- **Naming:** snake_case for functions/variables, UPPER_CASE for constants, PascalCase for Textual classes
- **CLI:** Use Click with decorators; short flags (`-c`, `-r`, `-f`, `-is`) with long equivalents
- **Imports:** stdlib first, then external dependencies, then internal modules (`from src.*`)
- **Sub-packages:** Create `__init__.py` only when needed for setuptools discovery

### AI responses
- All AI calls must return structured JSON
- Temperature 0.0 for deterministic output
- Automatic retry (3 attempts, 2s interval)
- Mandatory MD5 cache to avoid redundant calls

### Messages and UI
- All user-facing text uses the `__()` i18n function (English keys, translations in `langs/`)
- ASCII banner at startup (suppressed in `--quiet` or `--hook` mode)
- Use `click.style()` or `click.secho()` for terminal colors
- Standard colors: green/cyan = success/info, yellow = warning, red = error
- TUI (Textual): use `$surface`, `$accent`, `$background` from theme; footer with visible bindings
- Animated braille spinner (`src/spinner.py`) during AI calls with thinking words and random colors

## Commits

### Message style
- **Language:** English
- **Format:** Conventional Commits — `type: short description`
- **Types used:** `feat`, `fix`, `refactor`, `test`, `chore`, `docs`
- **Descriptions:** short, imperative, no period at the end
- **Examples:**
  - `feat: add code archaeology module with git blame`
  - `refactor: extract TUI components to src/ui/ sub-package`
  - `fix: handle encoding in non-UTF8 environments`

### Commit rules
- NEVER commit or push to git (no `git commit`, no `git push`, no `git add`) — leave all changes in the working tree for the user to review and commit
- NEVER amend already-pushed commits
- NEVER skip hooks (`--no-verify`, `--no-gpg-sign`)
- Commits must be atomic — one logical change per commit
- Messages in English
- Not show Co-authorship in commit messages

## Task rules (Task Workflow)

### When starting a task
1. **Read the context:** Check `CLAUDE.md`, relevant files, current diff
2. **Plan before coding:** For non-trivial features, use plan mode or present approach before implementing
3. **Check git state:** Correct branch, nothing accidentally staged
4. **Check dependencies:** `pipenv install --dev` if new packages are added to Pipfile

### During the task
5. **Follow existing style:** New code should look like it was always there
6. **Don't break the CLI:** Test main flows after changes (`gitpr`, `gitpr -c`, `gitpr -r`)
7. **Keep cache in mind:** Prompt changes must consider MD5 cache impact
8. **Encoding always with `errors='replace'`:** Absolute rule for any `open()` or `subprocess`
9. **New dependencies:** Add to `pyproject.toml` (dependencies) and `Pipfile`

### When finishing a task — MANDATORY REPORT
10. **Generate completion report** with the following format:

```markdown
## Completion Report — [Task Title]

### What was done
- [Objective list of changes made]
- [Modified files with relative paths]

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| src/... | feat/fix/refactor | What changed |

### Impact
- **Functionality:** [What changed in behavior]
- **Performance:** [Relevant impact]
- **Compatibility:** [API breaks, necessary migrations]

### Next steps (if applicable)
- [Pending tasks or improvement suggestions]
```

This report is **mandatory** at the end of every implementation task — not just for the user, but as historical development documentation.
It must be placed in `docs/claude-code/reports/{branch}/{current_date}_{taskname}.md`, where `{current_date}` is today's date (`YYYY-MM-DD` format), `{branch}` is the current branch, and `{taskname}` is a short task description (only lowercase letters, numbers, and underscores, no spaces or special characters). Create the `docs/claude-code/reports/` folder if it doesn't exist.
- Whenever an implementation plan is generated, it must be saved to `docs/claude-code/plans/{branch}/{current_date}_{branch}_{planname}.md`, where `{current_date}` must be replaced with the current date (`YYYY-MM-DD` format), `{branch}` must be replaced with the current branch, and `{planname}` must be a short description of the plan, with no spaces or special characters, using only lowercase letters separated by underscores.

## Project-specific notes

### Encoding
- All `subprocess.run()` capturing git output must use `encoding='utf-8'` with `errors='replace'`
- Output files (PR, review, blame, issue) must be written with `encoding='utf-8'`
- The project handles repositories that may contain non-UTF8 characters (legacy)

### Internationalization (i18n)
- `src/i18n.py` provides a `__()` function inspired by Laravel's translation engine
- `CURRENT_LANG` is auto-detected from the OS locale or forced via `GITPR_LANG` in `.env`
- English is the default/fallback language (no translation file needed)
- Other languages load JSON from `~/.gitpr/langs/{lang_code}.json` or download from GitHub
- Translation files are version-controlled via `__lang_version__` in `updater.py`
- The `get_doc_url()` function in `core.py` builds language-aware documentation URLs

### Skills System (Prompt Engineering)
- Local `.gitpr.<type>.md` files inside `.gitpr/skill/` act as AI *System Instructions*
- Types: `commit`, `pr`, `review`, `filereview`, `blame`, `issue`, `release`, `fix`, `linter.yml`
- Remote templates at `https://raw.githubusercontent.com/natanfiuza/gitpr/main/templates/`
- `--skill` downloads templates, but **never overwrites** existing local files
- Language-aware: EN downloads `gitpr.issue.md`, PT-BR downloads `gitpr.issue.pt_br.md`
- `release` is auto-downloaded on the **first** `gitpr release` run (CLI layer, skipped on `--format json`; language variants limited to EN/pt_br/pt_pt/es_es/fr_fr) — via `ensure_release_skill_template()` in `core.py`, never overwriting
- `get_skill_context(action_type, quiet=False)` in `core.py` manages fallbacks (tries `.gitpr.<type>.md`, then legacy `.gitpr.md`); `quiet=True` suppresses the "found and loaded" terminal message (mandatory for stdout-only modes)
- The `release` skill alone reads a YAML front matter block (`src/skill_frontmatter.py`): `language: <code>` (one of `en_us`, `pt_br`, `pt_pt`, `es_es`, `fr_fr`) overrides the interface language for that run — the AI summary prompt **and** the changelog section headings — without `GITPR_LANG`; the block is stripped before the body becomes the system instruction, an unsupported value is ignored, and no front matter keeps the previous behavior

### User configuration
- Global directory: `~/.gitpr/`
- Config file: `~/.gitpr/.env` (dotenv format)
- Project configuration file: `.gitpr/conf/gitpr.config.yml` at the repository root — versioned, seeded on the first invocation and by `--install` (never overwritten), holds the PR target base branch. Resolved by `src/project_config.py`: `--base` → project file → `PR_DEFAULT_BASE` → `origin/HEAD` → `main`, and the target must exist on `origin` and differ from the branch checked out before publishing — an interactive publish with no `--base` offers the replacement in `src/ui/pr_base_app.py`, which writes the project file ([ADR-0016](docs/adr/0016-project-local-pr-base.md)). It controls the PR target only — the AI diff base is still `origin/HEAD`
- Fernet key: `~/.gitpr/secret.key` (auto-generated on first run)
- Response cache: `~/.gitpr/cache/prompts/<action_folder>/<md5>.json`
- Update cache: `~/.gitpr/update_cache.json` (daily)
- Language files: `~/.gitpr/langs/{lang_code}.json`
- Smart excludes config: `~/.gitpr/conf/gitpr.smart-excludes.json` (auto-downloaded, re-fetched when `__lang_version__` changes)
- Environment variables: `DEFAULT_AI_PROVIDER`, `GEMINI_API_KEY_ENCRYPTED`, `DEEPSEEK_API_KEY_ENCRYPTED`, `GEMINI_API_MODEL_PRIMARY`, `DEEPSEEK_API_MODEL_PRIMARY`, `GEMINI_API_MODEL_SECONDARY`, `DEEPSEEK_API_MODEL_SECONDARY`, `OUTPUT_FILE_NAME`, `OUTPUT_FILE_NAME_REVIEW`, `OUTPUT_FILE_NAME_FULLREVIEW`, `OUTPUT_FILE_NAME_FILEREVIEW`, `OUTPUT_FILE_NAME_BLAME`, `OUTPUT_FILE_NAME_ISSUE`, `OUTPUT_FILE_NAME_RELEASE`, `GITHUB_TOKEN_ENCRYPTED`, `GITLAB_TOKEN_ENCRYPTED`, `BITBUCKET_TOKEN_ENCRYPTED`, `AZURE_DEVOPS_TOKEN_ENCRYPTED`, `GITHUB_BASE_URL`, `GITLAB_BASE_URL`, `BITBUCKET_BASE_URL`, `AZURE_DEVOPS_BASE_URL`, `PR_DEFAULT_BASE`, `GITPR_SCM_TOKEN`, `GITPR_SCM_ORGANIZATION`, `GITPR_SCM_PROJECT`, `GITPR_SCM_USERNAME` (the retired `GITPR_SCM_PROVIDER`/`GITPR_SCM_TOKEN_ENCRYPTED`/`GITPR_SCM_BASE_URL` are migrated on first use), `GITPR_AI_TIMEOUT`, `GITPR_LINTER_TIMEOUT`, `GITPR_LINTER_SECURITY`, `GITPR_LINTER_SECURITY_DISABLED_RULES`, `GITPR_FIX_SAFE_MAX_LINES_CHANGED`, `GITPR_FIX_SAFE_EXCLUDED_PATHS`, `GITPR_FIX_REQUIRE_CONFIRMATION`, `GITPR_FIX_CREATE_BRANCH_ON_ALL_SAFE`, `GITPR_FIX_BRANCH_NAME_TEMPLATE`, `GITPR_METRICS_CURRENCY`, `GITPR_METRICS_PRICE_<MODEL>_INPUT`, `GITPR_METRICS_PRICE_<MODEL>_OUTPUT`, `SPINNER_THINKING_WORDS`, `GITPR_LANG`, `LANG_VERSION`, `SMART_EXCLUDES_VERSION`, `THINKING_WORDS_VERSION`, `GITPR_SKIP_PROJECT_CONFIG_SEED` (test-suite escape hatch, not advertised)

### AI Providers (Multi-Model Architecture)
- **Gemini:** `gemini-pro-latest` (primary/advanced) / `gemini-flash-lite-latest` (secondary/simple)
- **DeepSeek:** `deepseek-v4-pro` (primary/advanced) / `deepseek-v4-flash` (secondary/simple)
- Both configured for JSON output (`response_mime_type` in Gemini, `response_format` in DeepSeek)
- Temperature 0.0 and top_p 0.1 for deterministic output
- Fallback: if configured provider fails, automatically try the other one
- `--provider` flag forces a specific engine for the execution

### Spinner (Animated loading indicator)
- `src/spinner.py` — runs in a background thread during AI calls
- Braille characters (`⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏`) in magenta
- Thinking words loaded from `.env` (`SPINNER_THINKING_WORDS`) or downloaded from GitHub template — re-downloaded when `__lang_version__` changes (`THINKING_WORDS_VERSION` marker)
- Words "discovered" letter by letter with random characters, then dot cycle (`. .. ...`)
- Random word colors from a 10-color palette
- Retrocompatible cache: commit data JSON now includes `repo` field for multi-project filtering

### Static local linter
- Rules defined in `.gitpr.linter.yml` (YAML)
- Supports `error` (blocking) and `warning` (informational)
- Filters: file extension (`extensions`), `require_paths`, `ignore_paths`
- `extensions: ["*"]` means every file, including the ones with no suffix at all (`id_rsa`, `Dockerfile`, `Makefile`); a rule with no `extensions` key never applies
- `ignore_comments: true` ignores comment lines (language-specific comment regex)
- In diff mode, only checks added lines (`+`) — focused and fast
- `parse_diff_and_lint(diff, skip_external=False)` — the remote PR review passes `skip_external=True`: the bridge runs binaries against files on disk (the local tree), which would lint the wrong revision and publish it as a comment
- **Secret scanning** (`src/security_ruleset.py`) runs with every invocation, merged at the end of `load_linter_rules()` after the project rules and the plugins, which stay untouched. Seven rules, all `extensions: ["*"]`: five `error` (AWS key ID, GitHub/Slack token, Google API key, private key block) and two `warning` (DB URL with credentials, generic credential assignment behind a placeholder filter). Rules live in the package, not in a downloaded template, so they are identical on every machine and cannot be replaced by `--skill` or rewritten by the wizard. An alert never echoes the matched value — it travels to the console, the report and the PR body. Opt-out: `GITPR_LINTER_SECURITY` (fail-open — only `false`/`0`/`no`/`off`/`n` disables it) and `GITPR_LINTER_SECURITY_DISABLED_RULES` (`;`-separated names). Both are seeded into `~/.gitpr/.env` by `setup_environment()`, and `tests/conftest.py` pins the first to `false` so three suites keep seeing an empty rule list

### Release engine (changelog, delta and links)
- The commit range is anchored on **the previous version section of the changelog**, not on `git describe`: the newest commit hash of that section is the origin (falling back to that version as a tag, then to `git describe` with a visible warning). Tags live only on the branch that cut the release, so a `git describe` anchor would list every commit of every previous version again
- `_drop_released()` is the second line of defence: any commit whose short hash appears in *another* version section is dropped, with a count. When nothing survives, the run aborts instead of writing an empty section
- Every bullet is `- {subject} ([{short_hash}]({commit_url})) — {scope} · [#{n}]({pr_url}) · {YYYY-MM-DD}`; PRs come from the squash-merge `(#123)` tail, which stays in the subject
- `git log --no-merges` means merge commits never reach the classifier, so a repository that merges with merge commits had `pr_number = None` **by construction** and no `[#n]` segment ever appeared in a changelog. A **second pass over the same range** (`git log --merges`) builds `hash → PR number` from the ancestry (`rev-list <merge>^1..<merge>^2`); the bullets stay one per commit, now with the link. A merge that is not a pull request (`Merge branch 'main' into …`) lends no number, a commit reachable from two merges takes the closest one, and the fix is **not retroactive** — only a newly cut section gets links
- Contributor e-mails resolve to logins through the same ladder as the reviewer resolution (`get_commit_author_login` first — it sees private addresses the user search cannot — then `email_to_handle`), cached in `~/.gitpr/cache/contributors.json`; only successes are cached, so a rate-limited run retries later. Everything degrades to plain text without a forge or a token
- Web URLs live in `src/infrastructure/scm/web_links.py` (`repo_web_base`, `commit_url`, `pull_request_url`, `user_url`) — pure functions, no provider was changed; Azure DevOps has no simple profile URL, so its contributors keep the display name
- `upsert_changelog(force=True)` replaces the section from its `## [x.y.z]` header to the next level-2 header. The boundary must never be a `###` subsection, or the old body survives above the new one

### Blame engine (Code Archaeology)
- Maximum tracing depth: 4 parent commits
- Cheap model (secondary) for commit classification (`ORIGIN` vs `REFACTORING`)
- Advanced model (primary) for final executive summary
- Output: color-coded terminal (green=origin, yellow=refactoring) + Markdown report
- Can feed issue context via `--issue -b file:lines`

### Multi-Forge SCM (ScmProvider)
- `src/infrastructure/scm/` — single abstraction over Git hosting forges: `base.py` (ABC `ScmProvider`, dataclasses, `ScmProviderError`), one concrete provider per forge, `factory.py`
- Registry: `github`, `gitlab`, `bitbucket`, `azure_devops`; `resolve_scm_provider(config)` selects by the `provider` key — it reads no environment at all. The config dict per repository comes from `src/scm_settings.py` (ADR-0028)
- **The forge belongs to the repository** (`src/scm_settings.py`): `scm.provider` in `.gitpr/conf/gitpr.config.yml` → `detect_provider_from_remote(remote, default=None)` → `github`. An explicit override always wins; a value that is not a forge key is ignored with a warning, never fatal. `origin_remote_url()` runs its own `git remote get-url origin` (never imports `core`, which would pull the AI stack)
- **Detection is a name heuristic over the whole URL**: `gitlab`, `bitbucket`, `dev.azure.com`/`visualstudio.com` or `github` (case-insensitive, anywhere — a path naming another forge wins). The GitHub check runs **before** the `default=None` return, so `github.com` is recognised: the wizard shows "Detected forge: GitHub" and writes no spurious `scm.provider`. A host that names no forge (`git.acme.com`) falls back to `github` and `resolve_scm_settings` appends a yellow warning on **every run** until `gitpr --init` records the override; the absent-remote case stays silent (it has its own error). GitHub Enterprise hosts are still unsupported — `GITHUB_BASE_URL` retargets API calls, but `parse_repo_ref` requires the literal `github.com` (documented in `docs/scm-multiforge.md` §1.2)
- **One credential slot per forge** in `~/.gitpr/.env`: `GITHUB_TOKEN_ENCRYPTED`, `GITLAB_TOKEN_ENCRYPTED`, `BITBUCKET_TOKEN_ENCRYPTED`, `AZURE_DEVOPS_TOKEN_ENCRYPTED`, plus `*_BASE_URL` each; a GitLab token never answers for a GitHub repository. The raw `GITPR_SCM_TOKEN` stays single and global and is tried first for every forge (CI/CD override). `GITPR_SCM_ORGANIZATION`/`PROJECT`/`USERNAME` stay global — each is read by exactly one provider
- **One-shot migration** (`migrate_legacy_scm_config`, idempotent, runs on the resolver's first call): moves the retired `GITPR_SCM_PROVIDER` + `GITPR_SCM_TOKEN_ENCRYPTED` + `GITPR_SCM_BASE_URL` into the slot of the forge they name, never overwrites a slot already set, removes the legacy lines, and degrades to the process environment when the `.env` cannot be written. No reader has a legacy branch
- **Every SCM surface** goes through `get_scm_settings()`: PR/issues publication, `release --publish`, the `metrics` cycle section and the MCP server. A missing token is requested (and saved) in an interactive run and reported as "run `gitpr --init`" in hooks, MCP and CI (`validate_or_request_scm_token(..., allow_prompt=False)` — no prompt, no deletion)
- Providers RAISE `ScmProviderError(provider, http_status, message)` — `http_status` 0 = network failure; Azure `create_issue` raises `ScmNotSupportedError` (Work Items depend on the process template)
- Repo addressed via `parse_repo_ref(remote_url) -> RepoRef(raw, workspace, name, provider)`; workspace = GitHub owner / GitLab namespace (subgroups) / Bitbucket workspace / Azure display-only `"{org}/{project}"`
- `gitpr --init` → `core.run_scm_init_wizard()`: migrates first, detects the forge from the origin remote (an unrecognised host is asked, not assumed) → prompts extras (Azure org/project, Bitbucket username) and the base URL (pre-filled with the stored one, non-GitHub only) → validates token (`test_connection`, 3 attempts, 401 re-prompt) → **persists only on success**: the token in `<PROVIDER>_TOKEN_ENCRYPTED` (Fernet), the base URL/extras when present, and `scm.provider` in the project file **only when the chosen forge differs from the detected one** (that file is committed and shared with the team)
- Fail-fast providers: Azure DevOps requires `GITPR_SCM_ORGANIZATION`/`GITPR_SCM_PROJECT`; Bitbucket requires `GITPR_SCM_USERNAME` (App Password = HTTP Basic username+token)
- `get_pull_request(repo, pr_id)` is a **concrete** ABC method (default raises `ScmNotSupportedError`) implemented by all four providers — `list_open_pull_requests` cannot tell "merged or closed" from "never existed", so the remote-PR review resolves metadata through it
- `list_pull_requests(repo, state, since, until)` is the paginated listing the four providers implement; `list_open_pull_requests(repo)` is now a **thin wrapper on the base class** (`state="open"`), so every call site and test is unchanged but the one-page limit is gone for real. `state` is the canonical vocabulary (`open`/`closed`/`merged`/`all`): each provider translates it to its own and then filters the answer, because three of the four return something wider for a merged request (GitHub has no merged state at all, Azure calls a merge `completed`, Bitbucket says `DECLINED`). `since`/`until` are inclusive `YYYY-MM-DD` bounds on the date the state implies — `merged_at` for merged, `closed_at` for closed, `created_at` otherwise
- `supports_merged_dates` (class attribute, `False` on Bitbucket Cloud — its PR object publishes no `merged_on`) is declared before the call, like `supports_reviewable_diff`: a Bitbucket row carries an empty `merged_at` rather than a neighbouring date
- `supports_reviewable_diff` (class attribute, `False` on Azure DevOps) gates the remote PR review before any network call: Azure's API returns a file list, not a unified diff
- GitLab's `get_pull_request_diff` synthesizes the `diff --git a/… / --- / +++` headers (`changes[].diff` is a bare hunk) and raises on `overflow: true` (truncated diff)
- `src/github_api.py` is a **DEPRECATED shim** — legacy `(ok, data, status)` tuples + `DeprecationWarning`, delegating to `github_provider.py`; no new code may import it
- Glossário + desvios aprovados: `docs/plans/glossary-scm-multiforge.md` e `docs/adr/0001-scm-abstraction.md`

### Metrics & Telemetry (local ledger)
- `src/ledger.py` is the ledger: SQLite at `~/.gitpr/metrics/telemetry.db` (WAL, UUID primary key, `PRAGMA user_version`), one row per executed command. Rows are written **synchronously** — `log_command_metric()` resolves the git context once per process instead of handing the row to a daemon thread that a hook process may outlive
- `src/metrics.py` holds the read surfaces; `gitpr metrics` is a group with its own `-h` and doc epilog exposing `export`, `bundle`, `merge`, `migrate`, `prune`, `purge`, `dashboard` and the hidden `hook-event` the git hooks call. The root `--metrics`/`--dashboard` flags are gone (R10.3), so contextual help for the group comes from Click rather than from `HELP_MAP`
- One window, one meaning: `--since`/`--until`/`--days` (inclusive on both ends) narrow every read surface. The cycle section is the exception — it asks the network, so it defaults to the last 30 days and names the window in its own header instead of narrowing in silence
- Each metric is computed once and rendered once into `(style, text)` pairs (`TITLE`/`PLAIN`/`WARN`), so the CLI (click colours) and the Textual dashboard (`_markup`) cannot tell two stories about one ledger. A section with nothing to say is left out, never printed empty
- Cost: a built-in USD table for the four model IDs GitPR ships with, overridden per model by `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT` (model name uppercased, every run of non-alphanumerics collapsed into one `_`). **Both rates are required** or the model is reported in tokens alone, because pricing half a model at an unconfigured zero understates the bill. `ollama`/`local` cost zero; `GITPR_METRICS_CURRENCY` labels the total and, when it is not USD, drops the built-in table instead of mislabelling a dollar rate. A total that leaves models out reads `Total (partial)`
- `modules` carries the diff's paths normalized to two segments (`src/fix`), `(root)` for a file at the repository root, and `(no module)` for the commands that never had a diff (linter, blame, hooks)
- `bundle` writes the window as a standalone `.db` (schema and `user_version` travel with it); `merge` attaches it and inserts by UUID, migrating an older bundle up and **refusing a newer one before the `ATTACH`** (`LedgerVersionError`), so the local ledger is never left half-imported
- `cache_backfill` rows are reconstructed from the AI cache and stay out of the execution aggregates: the cache keys an answer by its prompt, so it counts distinct prompts, not runs
- The cycle section is the one metric the ledger cannot answer: it lists merged pull requests through `ScmProvider.list_pull_requests` and measures `created_at → merged_at`. Every failure degrades to one line — `Not read: <reason>`, no merge date on Bitbucket, nothing merged in the window — never a stack trace and never a guessed number
- The four surfaces are named in `docs/plans/glossary-metrics-telemetry.md`, the ledger decision is `docs/adr/0009-metrics-ledger.md`, and the user-facing doc is `docs/metricas-telemetria.md` (+4 translations)

### Issues TUI (Textual)
- Main app: `src/ui/issue_app.py` → class `IssueApp(App)`
- Help modal: `src/ui/help_screen.py` → class `HelpScreen(ModalScreen)`
- Bindings: F1 (Help), F2 (Save local .md), F3 (Create issue — `provider.create_issue` on the configured forge), Esc (Exit)
- SCM token validated in `src/tui_issue.py` → `validate_or_request_scm_token(provider, repo_display, allow_prompt=True)` — saved in the slot of the provider's own forge (`_token_env_var`, ADR-0028), 401 → reauth loop. `allow_prompt=False` (hooks, MCP, CI) never asks and never deletes the stored token; it points at `gitpr --init`
- Issue draft follows the pattern: What / Why / Where / How
- 3 context engines: diff (default), history (`-ht`), blame (`-b`)

### Auto-Updater (Mandatory Update Block)
- PyPI (`pypi.org/pypi/gitpr-cli/json`) is the single source of truth; daily cached check in `~/.gitpr/update_cache.json`
- `enforce_update_required()` in `updater.py` — when a newer version is published, the startup gate in `cli()` prints the upgrade command and exits non-zero. No fallback keeps an old version running
- `--update` forces an immediate check: it prints the `pip install --upgrade gitpr-cli` command and never installs anything
- Never blocks `--quiet`, `--hook`, `--mcp`, `-u`/`--update` or contextual help; an unknown remote version (offline) also lets the run proceed
- `GITPR_SKIP_UPDATE_CHECK` mutes the check (used by the test suite — not an advertised escape hatch)
- Connection verified via socket `8.8.8.8:53` before any network operation
- The block only fires when a release newer than `__version__` is on PyPI, so it must be re-validated after every release cut

### Contextual help (`-h --flag`)
- `gitpr -h` alone: standard Click help with all options
- `gitpr -h --issue`: feature-specific help + link to GitHub documentation
- `get_doc_url()` builds language-aware URLs: `.../docs/file.md` (EN) or `.../docs/file.pt_br.md` (PT-BR)
- All documentation files have EN originals and `.pt_br.md` copies

### Cache with repository name
- All cache JSON files include `"repo": "owner/repo"` field
- `get_cached_pr_descriptions()` filters by both `repo_name` AND `branch_name`
- Prevents mixing caches from different projects with same branch names

### MCP Server (IDE/agent integration)
- `gitpr-mcp` (or `--mcp`) starts the stdio MCP server for IDE/agent integration
- `gitpr-mcp --list` prints the full registry (tools, resources, prompts) as JSON without starting the server
- `gitpr-mcp --describe <name>` prints one tool's arguments as JSON (`name`, `description`, `parameters`, `annotations`, `example`); `type`/`required`/`default` come from the handler signature, `description`/`enum` from the catalog — the same enriched `parameters` that `--list` and `--tool` validation use (signature is the truth; catalog-only params are dropped)
- `gitpr-mcp --tool <name>` invokes a single MCP tool directly, without the stdio server (CLI mode)
- Server stdout is monkey-patched to isolate the JSON-RPC stream from prints
- Tools run on an `anyio` offload thread (`_offload`) to avoid blocking the event loop; if a tool hangs in the IDE, kill `gitpr-mcp.exe` and restart the editor

**Tools (18):**

| Tool | Action | Parameters |
|------|--------|------------|
| `get_git_context` | Current branch, repo name, remote origin URL | — |
| `analyze_diff` | `git diff HEAD` — staged + unstaged, line-level | — |
| `list_unstaged_files` | Uncommitted files as new/modified/deleted JSON | — |
| `analyze_unstaged_diff` | `git diff` (index vs working tree), excludes staged | — |
| `get_full_diff` | Full diff of branch vs `origin/main` (runs `git fetch`) | — |
| `generate_commit_message` | Conventional Commits message from current diff | `provider`, `diff_text` |
| `review_code` | AI review of uncommitted changes (`git diff HEAD`) | `provider`, `diff_text` |
| `full_review` | AI review of entire branch vs `origin/main` | `provider` |
| `generate_pr_description` | PR title + body from full diff vs `origin/main` | `provider` |
| `run_linter` | Static linter (`.gitpr.linter.yml` rules) on current diff | — |
| `analyze_blame` | AI blame archaeology on a file region | `file_path`, `start_line`, `end_line` |
| `generate_issue` | Structured issue (What/Why/Where/How) | `context_type`: `diff`/`history`/`blame` |
| `list_fix_candidates` | Fix candidates of the last review: patch, classification, id (read-only) | `finding_id` |
| `review_remote_pr` | AI review of a PR already open on the forge, fetched by number (read-only, never comments) | `pr_number`, `provider` |
| `get_baseline_status` | The technical baseline as a digest: counts per status, top rules, suppressed and accepted debt with owners and due dates, late debt, checksum state (read-only — never runs the linter, never calls the AI, never writes) | — |
| `get_usage_metrics` | The local usage ledger over a window: runs, cost per model, modules touched, providers, quality rates (read-only, no day shortcut — the caller names its own dates) | `repo`, `since`, `until` |
| `run_check` | Unified `gitpr check` pipeline (linter, external bridges, secret scanning, risk, baseline, optional AI review) as structured JSON | `fail_on`, `base`, `no_ia` |
| `publish_pull_request` | Publish a Pull Request to the configured SCM forge with explicit title and body (never commits or pushes automatically) | `title`, `body`, `base`, `draft` |

**Resources (19):** `skill://list` + `skill://{pr,commit,review,filereview,issue,blame,release,fix}` (skill templates as Markdown), `linter://config` (YAML linter rules), `baseline://summary` (the same digest the `get_baseline_status` tool returns, as JSON), `prompt://list` + `prompt://{review,commit,pr,linter,issue,blame,explore}` (MCP prompt templates)

**Prompts (7):** Review PR, Generate Commit Message, Create PR Description, Run Code Linter, Create Issue from Diff, Trace Code Origin, Explore Project Context

## Behavior Guidelines

**Tradeoff:** These guidelines favor caution over speed. Use judgment for trivial tasks.

### 1. Think Before Coding
- State your assumptions explicitly. If uncertain, ask.
- If there are multiple interpretations, present them — don't silently pick one.
- If something is unclear, stop. Name what is confusing. Ask.

### 2. Simplicity First
- Minimum code that solves the problem. Nothing speculative.
- No features beyond what was requested.
- No abstractions for single-use code.
- No unsolicited "flexibility" or "configurability".
- If you write 200 lines and it can be 50, rewrite.

### 3. Surgical Changes
- Touch only what is needed. Clean up only your own mess.
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match the existing style, even if you would do it differently.
- Remove imports/variables/functions that YOUR changes made unused.

### 4. Goal-Oriented Execution
- Define success criteria. Execute in a loop until verified.
- Turn tasks into verifiable goals:
  - "Add validation" → "Write tests for invalid inputs, then make them pass"
  - "Fix the bug" → "Write a test that reproduces it, then fix"
- For multi-step tasks, state a brief plan with per-step verifications.

---
**These guidelines are working if:** there are fewer unnecessary changes in diffs, fewer rewrites due to overcomplexity, and clarifying questions come before implementation, not after errors.
