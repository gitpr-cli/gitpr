# **🚀 GitPR - Intelligent Code Review and Pull Request Automation**

The **GitPR** is a Command Line Interface (CLI) tool developed in Python that acts as a software engineering assistant directly in the terminal. It combines the speed of local static validations with the analytical power of Artificial Intelligences (**Google Gemini**, **DeepSeek** and **Ollama** — local) to automate and raise the quality of Commits, Code Reviews, Issues and Pull Requests.

Beyond the CLI, GitPR also operates as an **MCP (Model Context Protocol) server** — exposing all of its AI capabilities to editors such as VS Code, Cursor, Claude Desktop, Zed and Claude Code — and offers TUI (Textual) interfaces for PR publishing, Issue creation, pair-programming chat, guided demo and a metrics dashboard.

## **🎯 What is it for?**

The main goal of GitPR is to eliminate repetitive work and guarantee a high quality standard (*Quality Gate*) in the software development lifecycle. It solves three main problems:

1. **Polluted Git History:** Enforces *Conventional Commits* and generates semantic messages automatically — including via git hooks installed in the repository.  
2. **Empty or Poor Pull Requests:** Writes detailed descriptions based on the diff, separating technical changes from business impact, and publishes the PR directly on GitHub via TUI.  
3. **Technical Debt and Bugs:** Performs semantic Code Reviews and rule validations (Regex) before the code even leaves the developer's machine (*Shift-Left* approach), plus code archaeology with `git blame` to trace the origin of business rules.

---

## **✨ Key Features**

* **📝 Auto-Commit (`-c` / `--commit`):** Reads the staged changes (git diff) and generates a concise commit message in imperative format (Conventional Commits). In hook mode (`--hook`), injects the message directly into Git's temporary file; ignores merges, squashes and amends. Commits carry a `Co-Authored-By` trailer, appended only at execution time — the TUI edit screens never display it.
* **📖 Pull Request Generation → PR Publisher (Default):** Analyzes the diff between the current branch and the main one, generating a .md with summary, impact and technical details. Then opens a TUI (Textual) to review, edit and publish the PR directly on the configured forge — GitHub by default, with GitLab, Bitbucket Cloud and Azure DevOps supported through the `ScmProvider` abstraction. Comes with linter-validated auto-commit, automatic push, existing PR update and optional merge. Modifiers: `--no-publish` (saves locally only), `--no-edit` (publishes directly, no TUI) and `--base <branch>` (target branch).
* **🕵️ Intelligent Code Review (`-r` / `--review`):** Inspects the changed code looking for bad architecture practices, SOLID violations and security vulnerabilities.
* **🔬 Full File Audit (`-i` / `--input`):** Points GitPR at a specific file (e.g. legacy code) so the AI performs a top-to-bottom architectural analysis, suggesting refactorings for the entire file.
* **⚡ Local Static Linter (`-l` / `--linter`):** An ultra-fast Regular Expression (Regex) engine that runs locally to detect obvious errors (e.g. console.log, hardcoded keys) without spending AI tokens. Ships with the embedded secret scanning ruleset (`security_ruleset.py`) and supports **external linters** (ESLint, PHPCS, Stylelint as Checkstyle bridges, plus Semgrep, Gitleaks and Bandit bridges) — configured via an interactive wizard (`--linter-setup`).
* **🪝 Git Hooks Integration (`-ih` / `--installhooks`):** Injects GitPR into Git's natural cycle, running the Linter on pre-commit or suggesting messages on prepare-commit-msg. Installs **5 hooks** (pre-commit, prepare-commit-msg, pre-push, post-checkout, post-merge) with **versioned and localized auto-sync** (EN, PT-BR, PT-PT, ES, FR).
* **🗿 Code Archaeology (`-b` / `--blame`):** Traces the origin of a business rule with `git blame` + AI (maximum depth of 4 parent commits), classifying each commit as **ORIGIN** or **REFACTORING** and generating a timeline with an executive summary.
* **📋 Standardized Issues (`-is` / `--issue`):** Generates an Issue draft in the **What / Why / Where / How** format and opens a TUI for editing or publishing via the configured forge's API (GitHub, GitLab, Bitbucket; Azure DevOps offers no universal issue endpoint — save locally). Has **4 context engines**: diff (default), branch history (`-ht`), blame (`-b file:lines`) and existing Pull Requests (`--pr`).
* **🔗 Native GitHub Sub-issues & Project Cleanup (`-is --parent N|#N|URL --remove-from-projects`):** Links the created issue as a native GitHub sub-issue (`addSubIssue` GraphQL mutation) of a parent given as a number, `#number` or GitHub issue URL (including an issue in another repository), and optionally removes it from every GitHub Projects v2 board it was automatically added to (after waiting for GitHub Projects automation). The sub-issue question in the form is opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`; `--parent` forces it on); both steps are independent operations with graceful degradation on unsupported forges.
* **🔁 Retroactive Issue from a Pull Request (`-is --pr [number]`):** Documents an existing Pull Request as a standardized retroactive Issue (metadata, description and diff), with an interactive PR picker when the number is omitted.
* **📦 Cross-Repository Issue Transfer:** After creating an issue with `gitpr -is`, optionally opens a selector to transfer it to another repository on the same provider (GitHub and GitLab), enabled through `.gitpr/conf/gitpr.config.yml`.
* **📌 Automatic Issue Closure (`--close-issue` / `--no-close-issue`):** Remembers the issue created by `gitpr -is` and offers to add `close #N` to the next Pull Request description, multi-forge, with an auditable registry per repository.
* **🔧 Review Findings as Patches (`gitpr fix`):** Turns findings from the last code review into reviewable unified diffs, with safety classification (`safe`, `review_required`, `experimental`), dry run by default, `--all-safe` batching, `--force` validation and `--rollback <patch-id>`.
* **🛰️ Remote Pull Request Review (`gitpr review-pr`):** Fetches and reviews an open pull request directly from the forge (GitHub, GitLab, Bitbucket, Azure DevOps) without checking out the branch locally, with optional `--post-comment`.
* **🧩 Atomic Commit Split (`gitpr split`):** Reads uncommitted changes, groups hunks by intent using AI and proposes ordered atomic commits without touching working tree files; writes only with `--apply`.
* **🚀 Release & Changelog (`gitpr release`):** Scans commits since the previous changelog section, classifies them by Conventional Commits, suggests a semantic version bump, writes the `CHANGELOG.md` section with AI summary, PR/commit links and contributors, and optionally publishes the release to the forge (`--publish`).
* **🚦 Unified CI Check (`gitpr check`):** Consolidates linter, secret scanning, external bridges (Semgrep, Gitleaks, Bandit), optional AI review, risk scoring and baseline into one CI pipeline command, emitting **SARIF 2.1.0**, JSON or **JUnit XML** artifacts with deterministic exit codes.
* **🎯 Local Risk Scoring (`gitpr risk`):** Computes a deterministic, explainable risk score (0.0 to 100.0) and badge (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) from local repository signals — critical paths, missing tests, migrations, bug history and static findings.
* **📜 Policy Packs (`gitpr policy`):** Adopts a versioned YAML **Policy Pack** (review skills, linter rules, severity overrides, critical paths, risk weights, PR/commit conventions) recorded in `.gitpr/policy.lock.yml`, with built-in packs (`laravel-quality`, `node-quality`, `php-security`, `vue-quality`).
* **📊 Baseline & Auditable Suppressions (`gitpr baseline`):** Records existing findings in `.gitpr/baseline.json` so each run classifies them as `new`, `existing`, `resolved`, `ignored` or `accepted_debt` — only `new` blocks; every suppression carries a reason and accepted debt carries an owner and optional deadline.
* **🎓 Pedagogical Mentor (`gitpr mentor`):** Breaks down review findings with educational context — why this matters, real-world analogy, guided questions and key takeaway. Also available inside reviews through `--mentor`.
* **🧭 Reviewer Guide (`gitpr explain`):** Generates a concise summary of what changed, why, where reviewers should focus and potential regression risks; also available in PR descriptions through `--explain`.
* **🧪 AI Test Generation (`gitpr tests generate`):** Analyzes the diff, a target file (`--file`) or a review finding (`--finding`) and generates executable test suites (pytest, jest, vitest, phpunit, pest); `--apply` writes them to disk.
* **🎬 Guided Demo (`gitpr demo`):** Runs the real pipeline on a bundled recorded example (commit message, code review, PR description) with a fake AI provider — no API key, no Git repository and no network needed.
* **🏅 Adoption Badge (`gitpr badge`):** Prints a BadgeForge Markdown badge for the project README; published Pull Requests carry a badge with the linter counts of the diff (`GITPR_BADGE=false` turns it off).
* **🧩 Editor Extension & GitHub Action:** Ships a thin VS Code extension (`extensions/vscode/`) that talks to the `gitpr-mcp` server, and a composite GitHub Action (`action.yml`) wrapping `gitpr check` with SARIF/JSON/JUnit upload.
* **💬 Pair-Programming Chat (`-ch` / `--chat`):** Interactive TUI where the AI sees the current diff and keeps a contextual conversation, with memory per branch, slash commands (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patch and session export.
* **🔌 MCP Server (`--mcp` / `gitpr-mcp`):** Exposes all AI capabilities as **18 tools**, **19 resources** and **7 prompts** for MCP-compatible editors (VS Code, Cursor, Claude Desktop, Zed, Claude Code). Automatic installation via `gitpr-mcp --install <editor|auto>`. Direct invocation without a persistent server: `gitpr-mcp --tool <name> --tool-args '{...}'` — JSON on stdout, diagnostics on stderr (safe for pipes, scripts and CI).
* **📊 Metrics and Local Telemetry (`gitpr metrics`):** Offline usage ledger — one SQLite row per executed command (command, status, provider, model, tokens, duration, author, modules) — with CSV/JSON export, bundle merge, a TUI dashboard with ASCII charts and configurable time windows, all scoped by repository.
* **🧙 Setup Wizard (`--install`):** Guided setup in 5 steps — project local configuration, skill templates and linter, git hooks, MCP configuration in detected editors and AI provider API key verification.
* **🌱 Project Configuration Seed (`gitpr seed` / `--seed`):** Seeds `.gitpr/conf/gitpr.config.yml` and `.gitpr/conf/gitpr.smart-excludes.json` without walking through the interactive setup wizard.
* **🪄 SCM Forge Wizard (`--init`):** Detects the repository's forge from the origin remote (GitHub, GitLab, Bitbucket Cloud, Azure DevOps), collects provider extras and the access token, validates it against the forge API and persists the configuration — only on success: the token encrypted into that forge's own slot (`GITLAB_TOKEN_ENCRYPTED`, …), plus a `scm.provider` override in the project file only when the chosen forge is not the detected one.
* **🔎 File Status (`--status`):** Lists uncommitted files categorized (new / modified / deleted) — fast, no AI and no network.
* **🧩 Plugin System (`--plugins`):** Global packs of linter rules (`~/.gitpr/plugins/linter/*.yml`) and MCP prompts (`~/.gitpr/plugins/prompts/*.md`) applied additively across all projects.
* **🔄 Multi-Model (AI-Agnostic):** Choose between **Google Gemini**, **DeepSeek** or **Ollama** (local, no network) as the reasoning engine, switching dynamically via .env or the `--provider` flag, with automatic fallback between providers.
* **🌐 Internationalization (`--lang`):** Interface in 5 languages with automatic OS detection, English fallback and temporary per-flag override.
* **🗜️ Token Optimization (Map-Reduce + Smart Excludes):** Diffs above ~90k tokens are split into per-file chunks (with per-provider token partitioning) and summarized (Map) before the final consolidation (Reduce). Lockfiles, minified files and documentation are excluded from the diff automatically (remote lists + per-project local configuration).
* **🔄 Auto-Update (`-u` / `--update`):** Checks PyPI for a newer version and blocks the execution until the tool is updated with `pip install --upgrade gitpr-cli`.

---

## **🛠️ Development and Architecture Details**

GitPR was architected focusing on **Performance**, **Security** and **Extensibility**.

### **1. Facade/Mediator (core.py)**

The `core.py` module orchestrates everything: git operations, prompt assembly, cache, skills, hooks, smart excludes and file output. The CLI (`main.py`) only routes flags; the specialized modules (AI, linter, blame, issues, MCP, metrics, TUI) are coordinated by the core. The visual components stay isolated in the `src/ui/` sub-package.

### **2. Skills System (Decoupled Prompt Engineering)**

Instead of hardcoding the AI *prompts* in the Python code, GitPR uses a system of local .md files (Skills) that act as *System Instructions*.

* `.gitpr.commit.md`
* `.gitpr.pr.md`
* `.gitpr.review.md`
* `.gitpr.filereview.md`
* `.gitpr.issue.md`
* `.gitpr.blame.md`
* `.gitpr.release.md` (with YAML front matter `language:` parsed by `skill_frontmatter.py`)
* `.gitpr.fix.md`
* `.gitpr.tests.md`
* `.gitpr.explain.md`
* `.gitpr.mentor.md`
* `gitpr.linter.yml` — not a skill: the linter rule catalogue
* `.gitpr.risk.yml` — not a skill: the risk scoring rules configuration

This allows each team to adapt the "personality" and business rules of the AI without changing a single line of the tool's source code. The files live in `.gitpr/skill/` (with automatic migration of legacy paths from the project root).

### **3. Strategy Pattern for AI Providers**

The `ai_providers.py` module isolates communication with the external APIs. The engine (Core) only asks for JSON, and this module decides how to format the request using Google's SDK (Gemini) or OpenAI's SDK (DeepSeek and Ollama — 100% OpenAI API compatible). Characteristics:

* **Automatic Retry** (3 attempts, 2s interval) for network instability.
* **Automatic fallback** to the other provider when the configured one fails.
* **Mandatory structured JSON** and temperature 0.0 for deterministic output.
* **Model tiering by complexity:** simple tasks (commit) use the secondary/cheap model; advanced tasks (review, PR, issue) use the primary model.

### **4. Key Security (Cryptography)**

API keys (API_KEYS) are never saved in plain text. The `security.py` module uses the cryptography library (Fernet) to generate a local master key and store the credentials encrypted in the `~/.gitpr/.env` file. Each forge has its own encrypted token slot (`GITHUB_TOKEN_ENCRYPTED`, `GITLAB_TOKEN_ENCRYPTED`, `BITBUCKET_TOKEN_ENCRYPTED`, `AZURE_DEVOPS_TOKEN_ENCRYPTED`), validated against the forge API before use, with a re-authentication loop (max 3 attempts) when it expires.

### **5. MD5 Cache System**

To save AI token consumption (money) and time (latency), GitPR creates an MD5 hash of the *prompt* generated from the *diff*. If the developer asks for a Code Review of the same code twice, the system recovers the response from the `~/.gitpr/cache/prompts/` directory instantly. Each entry stores **repo + branch** — the double filter avoids collisions between projects with the same branch name, and the cached PR history feeds the history-issue context (`-ht`) and the metrics backfill.

### **6. Triple "Quality Gate" (Performance)**

The tool was designed to balance resource consumption:

* **Layer 1 (Local Linter):** Fast (<100ms), offline, syntax-focused (via `linter_engine.py`, `.gitpr.linter.yml`, the embedded `security_ruleset.py` secret scanning ruleset and global linter plugins).
* **Layer 2 (External Bridges):** Checkstyle bridge for ESLint/PHPCS/Stylelint plus SAST bridges for Semgrep, Gitleaks and Bandit (`src/infrastructure/linter/external/`) — findings are filtered for the lines changed in the diff.
* **Layer 3 (Cloud AI):** Deep (2s-8s), online, focused on semantics and intent.

### **7. Map-Reduce for Giant Diffs**

When the diff exceeds ~90k estimated tokens, GitPR splits it into per-file chunks (preserving the `diff --git` headers), asks the AI for a technical summary of each part (Map) and unifies everything into the final commit, review, PR or issue message (Reduce). Large single files are further sliced according to per-provider token limits (ADR-0035). Automatic activation, no flags — with console progress and its own metric.

### **8. Smart Excludes (Token Optimization)**

Non-code files are removed from the diff before it goes to the AI, with two remotely controlled layers: lockfiles/generated (`.lock`, `*.min.js`, `*.map`, `*.svg`…) and documentation prose (`*.md`, `*.txt`, `*.rst`…). Changed documentation is still communicated to the AI as **metadata** (paths only, no content). Each project can add local exclusions in `.gitpr/conf/gitpr.smart-excludes.json`, merged with the global list at runtime. Overrides via env: `GITPR_SKIP_SMART_EXCLUDES`.

### **9. Unstaged Files Check**

Before any AI command, GitPR lists the uncommitted files (new/modified/deleted) and offers a staging selection TUI — or auto-stages when `GITPR_AUTO_STAGE=true`. The behavior is adapted per command (PR/issue require staging, review only informs) and can be disabled with `--no-unstaged-check`.

### **10. Centralized Output (.gitpr/reports/)**

All generated artifacts (PR, review, full review, file review, blame, issue, linter, release, generator, fix and tests) are saved to `.gitpr/reports/<type>/` via `resolve_output_path()`. Custom paths in `.env` (with directory separator) are respected — only "bare" filenames are redirected (backward compatible). The linter report is only generated when violations are found.

### **11. Local Usage Ledger (ledger.py + metrics.py)**

Usage telemetry is a local **SQLite** ledger at `~/.gitpr/metrics/telemetry.db` (WAL, UUID primary key, `PRAGMA user_version`), written **synchronously** — one row per executed command — so a hook process can never outlive its own telemetry write.

* `src/ledger.py` is the only writer; `log_command_metric()` resolves the git context once per process and records command, status, provider, model, tokens, duration, author, modules and cost.
* `src/metrics.py` holds the read surfaces; `gitpr metrics` is a group exposing `export`, `bundle`, `merge`, `migrate`, `prune`, `purge`, `dashboard` and the hidden `hook-event`; each metric is computed once and rendered once for both CLI and TUI.
* Cost uses a built-in USD table for the shipped models overridden per model by `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`; both rates are required, and `GITPR_METRICS_CURRENCY` other than USD drops the table.
* `bundle` exports the window as a standalone `.db` that `merge` imports by UUID, refusing newer schemas before `ATTACH`; `cache_backfill` rows reconstructed from the AI cache stay out of execution aggregates, and the dashboard draws ASCII charts (`ascii_chart.py`).

### **12. Global Plugin System**

`~/.gitpr/plugins/` holds packs of linter rules (`linter/*.yml`) and MCP prompt templates (`prompts/*.md`). The rules are merged **additively** with the project's `.gitpr.linter.yml`; the prompts become dynamic MCP resources and prompts via factory closures (avoiding late-binding in loops). Malformed plugins raise a warning, never break execution.

### **13. MCP Server (stdout Isolation)**

The `mcp_server.py` runs over stdio and exposes **18 annotated tools** (`get_git_context`, `analyze_diff`, `list_unstaged_files`, `analyze_unstaged_diff`, `get_full_diff`, `generate_commit_message`, `review_code`, `full_review`, `generate_pr_description`, `run_linter`, `analyze_blame`, `generate_issue`, `list_fix_candidates`, `review_remote_pr`, `get_baseline_status`, `get_usage_metrics`, `run_check`, `publish_pull_request`), **19 resources** (skills, linter, baseline summary and prompts) and **7 pre-built prompts**. The architecture isolates JSON-RPC via **stdout monkey-patching** (every print is redirected to stderr, exposing only the real buffer to the MCP transport) — applied before any internal import. The `--tool` mode invokes any tool directly from the command line without a persistent server. Since the MCP SDK runs sync handlers inline on the event loop, all handlers are wrapped in an `_offload` decorator (anyio worker threads) so blocking work (git subprocess, downloads, AI calls) never freezes the stdio server.

### **14. TUI Ecosystem (Textual)**

The visual interfaces live in `src/ui/` and follow common patterns: state returned via `final_action`/`final_message` (allowing re-authentication loops in main), AI calls on background threads, help modals (F1) with localized URLs, and the `_with_real_stdout()` wrapper that works around the Textual×click conflict on Windows. Applications: `PrPublishApp` (PR publishing with staging, commit, linter and error screens), `IssueApp`, `PrPickerApp`, `TransferIssueScreen`, `CommitApp`, `ChatApp`, `ConfigApp`, `MetricsApp`, `MetricsMigrationApp`, `LinterApp` and the `src/ui/demo/` apps.

### **15. Internationalization Engine (__())**

`src/i18n.py` implements an engine inspired by Laravel's `__()` helper: English keys in the code, translations in JSON (`~/.gitpr/langs/{lang}.json`) downloaded OTA when the language changes, fallback to the English text itself and named-placeholder support. Languages: EN, PT-BR, PT-PT, ES, FR. All user-facing strings — CLI, TUI, provider errors and contextual help — go through `__()`. The invariant is enforced by the AST guard `TestDisplayedTextUsesI18n` in `tests/test_i18n.py`: every `__()` key must be a string literal and literals in CLI/TUI/SCM/MCP display sinks must be wrapped in `__()` (only a small allowlist of formatting-only fragments is exempt). The six catalogs in `langs/` (`pt_br`, `pt_pt`, `es_es`, `es`, `fr_fr`, `fr`) are kept with identical key sets by `tests/sync_i18n.py` (`es` mirrors `es_es`, `fr` mirrors `fr_fr`). The technical `ORIGIN`/`REFACTORING` status terms in `blame_engine.py` stay untranslated on purpose.

### **16. Version Markers (OTA Resources)**

Remote resources (translations, thinking words, smart excludes, linter presets, hook scripts) are re-downloaded in bulk when the version markers (`__lang_version__`, `__scripts_version__` in `updater.py`) change. The installed hooks are compared against `SCRIPTS_VERSION` + `SCRIPTS_INSTALLED_LANG` in `.env` and **silently auto-synced** on every run (respecting `SCRIPTS_LANG`, the language the user chose, or the interface language when it is empty).

The five markers (`LANG_VERSION`, `SMART_EXCLUDES_VERSION`, `THINKING_WORDS_VERSION`, `LINTER_PRESETS_VERSION`, `SCRIPTS_VERSION`), what each one caches and the correct order for publishing a change are documented in **[version-markers.md](version-markers.md)**.

### **17. Auto-Update System**

GitPR is distributed exclusively through PyPI, and the `updater.py` module queries the PyPI JSON API (`pypi.org/pypi/gitpr-cli/json`) as the single source of truth for the published version. The check is cached daily (`~/.gitpr/update_cache.json`) and guarded by a connection check (socket `8.8.8.8:53`) before any network operation.

When the published version is newer than `__version__`, the startup gate **blocks the execution**, prints the upgrade command and exits non-zero — there is no fallback that keeps an outdated version running. The gate is skipped in `--quiet`, `--hook` and `--mcp` modes, for `-u`/`--update` (the command that explains how to upgrade) and for contextual help; when the published version cannot be determined (offline), the tool runs normally.

### **18. Adaptive Spinner**

During AI calls, the `spinner.py` runs on a background thread with braille characters, "thinking words" discovered letter by letter (remotely controlled list, cached by version) and speed adaptive to the sentence length.

### **19. Multi-Forge SCM (ScmProvider)**

PR and issue publication is not GitHub-only: `src/infrastructure/scm/` abstracts the Git hosting forges behind one contract (GitHub, GitLab, Bitbucket Cloud and Azure DevOps are fully supported):

* **`base.py`** — `ScmProvider` ABC (PR, diff, comment, issues, sub-issues, project cleanup, reviewers, connection test, repo parsing), the `RepoRef`/`PullRequestRequest`/`PullRequestResult`/`IssueRequest`/`IssueResult` dataclasses and the `ScmProviderError` / `ScmNotSupportedError` hierarchy.
* **Providers** — one module per forge (`github_provider.py`, `gitlab_provider.py`, `bitbucket_provider.py`, `azure_devops_provider.py`), each implementing the same verbs with forge-specific auth and payloads; `list_pull_requests(repo, state, since, until)` is paginated in all four and `supports_reviewable_diff` / `supports_merged_dates` declare capabilities before any network call. Providers **raise** `ScmProviderError` (`http_status` 0 = network) — the old silent `(ok, data, status)` tuples survive only at the UI boundary (`src/github_api.py` is now a deprecated shim).
* **`factory.py`** — `resolve_scm_provider()` builds the provider from the flat settings `src/scm_settings.py` resolves per repository (project override → origin remote → `github`); `detect_provider_from_remote()` guesses the forge from the origin remote URL and, with `default=None`, reports "unknown" instead of assuming GitHub.
* **`--init` wizard** — `core.run_scm_init_wizard()` detects the forge, collects provider extras (Azure organization/project, Bitbucket username) and the access token, validates it via `test_connection()` (3 attempts, 401 re-prompt) and persists **only on success**: the token in its forge's slot (Fernet) plus the base URL and extras in `~/.gitpr/.env`, and the project override when it differs from the detected forge.
* **Design notes** — see [scm-multiforge.md](scm-multiforge.md) and the [Multi-Forge glossary and ADR](plans/glossary-scm-multiforge.md) in `docs/plans/` for forge-specific quirks (Azure `api-version`, GitLab `iid` vs `id`, Bitbucket App Password, Azure textual diff summary), the approved deviations and per-repository provisioning (ADR-0028 / ADR-0033).

### **20. Project-Local PR Target (project_config.py)**

The branch a pull request is opened against is no longer only a flag or a machine-wide default. `src/project_config.py` owns a **versioned file at the repository root** — `.gitpr/conf/gitpr.config.yml` — so the target travels with the project instead of living in each developer's `~/.gitpr/.env`:

```yaml
# Project configuration for GitPR — versioned with the repository.
pull_request:
  base_branch: develop
```

* **Resolution chain** — `resolve_pull_request_base()` applies `--base` → project file → `PR_DEFAULT_BASE` → detected `origin/HEAD` → `main`. Every consumer (default PR flow, `--no-edit`, `PrPublishApp`, MCP `publish_pull_request`) goes through this one resolver; a broken YAML is reported and the resolution continues down the chain, never repaired.
* **Seeding** — the file is created on the first invocation inside a repository and by `--install`, and is never overwritten. `GITPR_SKIP_PROJECT_CONFIG_SEED` disables it (the test suite).
* **Validation** — `verify_remote_base()` refuses a target that is missing from `origin` (with the `git fetch` command to run) and, before that, a target equal to the checked-out branch, raising `CurrentBranchError` — a narrower `BaseBranchError`, so the CLI and the MCP error mapping keep working unchanged.
* **Repair** — an interactive publish (no `--base`, stdin a tty, not `--quiet`) whose project target is the current branch opens `src/ui/pr_base_app.py::BaseBranchPromptApp`, writes the chosen branch to the project file and resolves again. `--quiet`, a non-interactive stdin and an explicit `--base` keep the error instead of rewriting the repository.
* **Configuration TUI** — `gitpr config` gained a **Project** category backed by `ConfigField.store` (`STORE_ENV` / `STORE_PROJECT`). The branch row is a picker over `list_branches()` (local branches plus `origin/*`, `origin/HEAD` excluded) that never offers the current branch, labels a stored current value as **(current branch)** and refuses an edit that would write it. Each field can also carry a per-field documentation link: `ConfigField.doc` drives the `📚 Documentation` button and link row rendered by `FieldRow` with a language-aware URL (`config-tui.md` §1.5).
* The project file controls the **PR target only**: the AI diff base is still the detected default branch. That split is known debt, recorded in [ADR-0016](adr/0016-project-local-pr-base.md).

### **21. Fix Subpackage (src/fix/, gitpr fix)**

Review findings become reviewable unified diffs inside the `src/fix/` sub-package (ADR-0005). The flow is read-only until `--apply`:

* **Extraction and classification** — `patch_extractor.py` turns fenced code blocks of the cached review into validated unified diffs; `patch_safety_classifier.py` is pure (no I/O) and classifies each patch as `SAFE`, `REVIEW_REQUIRED` or `EXPERIMENTAL` from size limits and excluded paths (`GITPR_FIX_SAFE_MAX_LINES_CHANGED`, `GITPR_FIX_SAFE_EXCLUDED_PATHS`).
* **Application and history** — `apply_fix.py` runs `git apply --check` through `src/infrastructure/git/patch_applier.py` before touching the tree; every applied patch is recorded in `.gitpr/fix_history.json` (`fix_history.py`).
* **Rollback** — `rollback_fix.py` reverses a recorded patch with `git apply --reverse`; `patch_provenance.py` holds the data contract shared by the modules.

### **22. Remote PR Review (src/review/, gitpr review-pr)**

`gitpr review-pr` reviews a pull request already open on the forge without checking out the branch (ADR-0006):

* **Diff source outside the engine** — `diff_source.py` models `DiffOrigin`/`DiffSource` (provenance and cache scope) and `diff_normalizer.py` validates the diff and applies smart excludes in Python.
* **Forge metadata and gate** — `remote_pr.py` orchestrates forge retrieval through `ScmProvider.get_pull_request()` and `get_pull_request_diff()`; `supports_reviewable_diff` gates the flow before any network call (Azure DevOps returns a file list, not a unified diff).
* **Shared rendering** — `render.py` composes the review artefact for both local and remote flows; `--post-comment` publishes the result back to the PR through the provider.

### **23. Atomic Commit Split (src/split/, gitpr split)**

`gitpr split` proposes one commit per logical group of hunks without mutating the working tree until `--apply` (ADR-0007):

* **Pure parsing** — `hunk_parser.py` converts diff text to `Hunk`/`OpaqueSection`/`ChangeUnit` models and rebuilds patches (`build_patch`), never running git; `split_plan.py` defines the data contract.
* **AI grouping and pre-validation** — `hunk_grouper.py` renders the prompt under a budget, calls the AI once and validates the grouping; `generate_split_plan.py` runs the conflict pre-validation and stays read-only.
* **Selective application** — only `apply_split_plan.py` mutates: it stages hunks through `src/infrastructure/git/selective_stager.py`, checks them at `HEAD` and commits one group at a time.

### **24. Release Engine (release_engine.py, gitpr release)**

The `gitpr release` sub-command (ADR-0003 / ADR-0004) anchors the commit range on **the previous version section of the changelog**, not on `git describe`:

* **Range and classification** — `release_engine.py` reads the previous section, drops commits whose short hash already appears in another section (`_drop_released`) and aborts when nothing survives; `commit_classifier.py` classifies Conventional Commits and `version_bump.py` suggests the semantic bump.
* **Changelog and links** — `changelog_builder.py` writes bullets in the format `- subject ([hash](url)) — scope · [#n](url) · date`; a second pass over merge commits recovers PR numbers and `src/infrastructure/scm/web_links.py` builds commit/PR/user URLs.
* **Summary and publication** — `upsert_changelog(force=True)` replaces only the `## [x.y.z]` section of `CHANGELOG.md`; an AI executive summary is generated and `--publish` creates the release on the forge.

### **25. Issues Suite (--pr, Transfer, Sub-issues, Auto-close)**

The `-is` command grew a family of features sharing the `IssueApp` TUI and the `ScmProvider` issue contract:

* **Retroactive issues from PRs (`--pr`)** — `src/ui/pr_picker_app.py` lists pull requests through the paginated `list_pull_requests()`; the PR metadata, description and diff feed the issue context engine (`issue-by-pr.md`).
* **Cross-repository transfer** — `src/ui/transfer_issue_screen.py` and the provider transfer methods move a freshly created issue to another repository of the same forge (GitHub and GitLab), tracked by the `issue.transfer_enabled` project setting with the global `GITPR_ISSUE_TRANSFER` fallback (`issue-transfer.md`).
* **Native GitHub sub-issues (`--parent`, `--remove-from-projects`)** — `parse_issue_url()` (exported by `src/infrastructure/scm/`) accepts a number, `#number` or GitHub issue URL (including another repository); `GitHubProvider.add_sub_issue(parent_repo=...)` resolves the parent node ID in that repository and runs `addSubIssue`. The form switch `#create_sub_issue` is opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`) and reveals the `#parent_issue` field; a cross-repository parent URL skips `TransferIssueScreen` so the issue stays in the current repository. `remove_issue_from_projects()` paginates `projectItems` and calls `deleteProjectV2Item`, waiting for GitHub Projects automation (`project_cleanup_delay`, 2.5 s, 2 passes); linking and cleanup run as **independent operations** with graceful degradation (`sub-issues.md`).
* **Automatic issue closure** — `src/issue_autoclose/` keeps a per-repository registry, resolves the issue to close and inserts the close line into the next PR description (ADR-0020 to ADR-0027, multi-forge by ADR-0027).
* **Shared invariants** — non-GitHub forges raise `ScmNotSupportedError` instead of failing the flow; `--parent` forces the sub-issue switch on, and a missing or invalid parent only warns — the issue is still created; `--parent` and `--remove-from-projects` are modifiers of `--issue` and raise a usage error when used alone.

### **26. Quality Pipeline and Layered Architecture**

The quality features (check, risk, policy, baseline, mentor, explain, tests) follow a layered split that keeps domain rules pure and I/O at the edges:

* **Application use cases (`src/application/use_cases/`)** — 15 use cases orchestrate the flows: `activate_policy_pack`, `baseline_gate`, `baseline_summary`, `calculate_risk`, `compare_against_baseline`, `create_baseline`, `generate_mentor_explanation`, `generate_pr_explanation`, `generate_test_file`, `install_policy_pack`, `publish_pull_request`, `resolve_effective_policy`, `run_check`, `suppress_finding` and `validate_policy_pack`.
* **Domain (`src/domain/`)** — pure sub-packages `baseline`, `check`, `finding`, `linter`, `mentor`, `policy`, `pr`, `risk` and `tests_generation` hold fingerprinted findings, comparison, policy resolution, risk rules and scaffold builders.
* **Infrastructure (`src/infrastructure/`)** — `baseline` (`local_baseline_repository.py`), `policy` (`local_policy_repository.py`, `policy_pack_loader.py`), `ci` (`sarif_builder.py`, `junit_builder.py`, `masking.py`), `git` (`identity.py`, `risk_history_reader.py`, `test_matcher.py`, `patch_applier.py`, `selective_stager.py`) and `linter/external` bridge the filesystem and tools.
* **Unified check (`gitpr check`)** — `src/application/use_cases/run_check.py` runs linter, secrets, external bridges, optional AI review, risk and baseline, then `src/infrastructure/ci/` emits SARIF 2.1.0, JSON or JUnit XML with exit codes `0` (pass), `1` (violations) and `2` (error); `action.yml` wraps this command (ADR-0014, ADR-0029).
* **Policy, risk and baseline commands** — `gitpr policy` resolves and locks policy packs (`src/policy_packs/`: laravel-quality, node-quality, php-security, vue-quality); `gitpr risk` scores diffs (`domain/risk/risk_calculator.py`); `gitpr baseline` classifies findings against `.gitpr/baseline.json`, while `mentor` and `explain` enrich reviews and PR descriptions (ADR-0010 to ADR-0013, ADR-0018).

### **27. Usage Log, Guided Demo and Adoption Badge**

Three supporting surfaces help adoption and observability without touching the core pipeline:

* **Usage log** — `src/usage_log.py` records every invocation with version, language and command in a local file for diagnostics and support (`usage-log.md`).
* **Guided demo** — `src/demo/` ships `demo_runner.py`, `fake_ai_provider.py` and recorded scenarios (`laravel_bug_fix`, `security_issue`); `gitpr demo` runs the real pipeline with no API key, no repository and no network, rendering through the `src/ui/demo/` Textual apps (`demo.md`).
* **Adoption badge** — `src/branding/badge_builder.py` and `badge_data.py` render BadgeForge badges for README snippets and published pull requests (`badge.md`).

### **28. Editor Extension and GitHub Action**

GitPR integrates with editors and CI through thin integration surfaces that delegate all work to the CLI or the MCP server:

* **VS Code extension** — `extensions/vscode/` is an MCP **thin client** that spawns `gitpr-mcp` and exposes its tools, resources and prompts inside the editor (ADR-0015).
* **Composite GitHub Action** — `action.yml` runs the unified `gitpr check` pipeline, accepts provider, API key and artifact format (`sarif`, `json`, `junit`) and uploads the reports (ADR-0029).
* **Documentation site** — the extension documentation and marketplace guide (`editor-extension.md`, `marketplace-publishing-guide.md`) follow the multilingual fallback contract of the docs site (ADR-0030).

---

## **💻 Technology Stack**

| Component | Technology |
| --- | --- |
| CLI framework | click >= 8.0.0 |
| TUI (issues, PRs, chat, dashboard, demo) | Textual (ModalScreen, App, bindings) |
| AI (Gemini) | `google-genai` SDK |
| AI (DeepSeek / Ollama) | `openai` SDK (API compatible) |
| MCP Server | `mcp` (official Python SDK) |
| Forge APIs | `requests` (REST + GraphQL, PAT via header) |
| Local ledger | SQLite (WAL, `PRAGMA user_version`) |
| CI artifacts | SARIF 2.1.0, JUnit XML, JSON |
| i18n | Custom `__()` engine inspired by Laravel |
| Config/Build | `pyproject.toml` + setuptools >= 61 |
| Encryption | `cryptography.fernet` (symmetric) |
| Linter | `pyyaml` (rules) + regex |
| Tests | pytest + unittest.mock |
| Packaging | PyPI package (wheel + sdist, `build`/`twine`) |

---

## **🗂️ Project Structure**

```text
src/
├── main.py                 # CLI (Click) — command and flag routing
├── core.py                 # Orchestration — git ops, AI prompts, cache, skills, hooks
├── config.py               # Configuration, .env, API keys, models, plugins
├── config_schema.py        # Declarative schema of `gitpr config` (fields, categories, stores, per-field docs links)
├── project_config.py       # Project-local config (.gitpr/conf/gitpr.config.yml): seed, resolve, verify
├── scm_settings.py         # Per-repository forge resolution and credential slots
├── security.py             # Fernet encryption (API keys at rest)
├── security_ruleset.py     # Embedded secret scanning rules
├── cache.py                # Local AI response cache (MD5, repo+branch)
├── ai_providers.py         # Unified AI call layer (Gemini + DeepSeek + Ollama)
├── spinner.py              # Animated braille spinner with thinking words
├── i18n.py                 # Internationalization engine (__())
├── doc_links.py            # Language-aware documentation URL builder
├── net.py                  # Network connectivity guard
├── skill_frontmatter.py    # YAML front matter reader for skills (release language)
├── linter_engine.py        # Static analysis with regex (YAML rules) + external linters
├── linter_wizard.py        # External linters setup wizard (Checkstyle bridge)
├── blame_engine.py         # Code archaeology with git blame + AI
├── issue_engine.py         # AI-powered issue generation (4 context engines)
├── diff_parser.py          # Diff parsing helpers
├── chat_memory.py          # Chat session persistence (repo+branch, diff history)
├── tui_issue.py            # SCM token validation + TUI entry point
├── ledger.py               # SQLite usage ledger (synchronous writer)
├── metrics.py              # Metrics read surfaces, cost table and cycle section
├── ascii_chart.py          # ASCII charts for the metrics dashboard
├── usage_log.py            # Local invocation log
├── reviewer_resolution.py  # Reviewer login resolution
├── reviewer_suggestion.py  # Suggested reviewer computation
├── suggest_reviewers.py    # Suggested reviewers PR integration
├── release_engine.py       # `gitpr release` orchestration
├── changelog_builder.py    # Changelog section builder
├── commit_classifier.py    # Conventional Commits classifier
├── version_bump.py         # Semantic version bump suggestion
├── github_api.py           # DEPRECATED shim → src/infrastructure/scm/github_provider.py
├── application/            # Application use cases
│   └── use_cases/          # 15 use cases (check, risk, policy, baseline, mentor, explain, tests...)
├── domain/                 # Pure domain rules
│   ├── baseline/           # Fingerprints, comparison, manifest, suppressions
│   ├── check/              # Check config, output and types
│   ├── finding/            # Normalized finding types
│   ├── linter/             # SAST finding mapper
│   ├── mentor/             # Mentor explanation builder
│   ├── policy/             # Policy resolver, checksum, manifest, compatibility
│   ├── pr/                 # PR explain section builder
│   ├── risk/               # Risk calculator, explanation, rules, types
│   └── tests_generation/   # Framework detector and scaffold builder
├── fix/                    # `gitpr fix` — patches from review findings
├── review/                 # `gitpr review-pr` — remote PR review
├── split/                  # `gitpr split` — atomic commit split
├── issue_autoclose/        # Automatic issue closure registry and close line
├── branding/               # Adoption badge builder and data
├── demo/                   # Guided demo runner, fake AI provider, scenarios
├── policy_packs/           # Built-in policy packs (laravel, node, php-security, vue)
├── infrastructure/         # Boundary code shared by features
│   ├── scm/                # Multi-forge SCM: base, providers, factory, web_links
│   ├── git/                # patch_applier, selective_stager, identity, risk_history_reader, test_matcher
│   ├── baseline/           # Local baseline repository
│   ├── policy/             # Local policy repository and pack loader
│   ├── ci/                 # SARIF/JUnit builders and masking
│   └── linter/external/    # Checkstyle/SAST bridges (semgrep, gitleaks, bandit)
├── mcp_server.py           # MCP server (stdio) + 18 tools / 19 resources / 7 prompts + --tool mode
├── updater.py              # Version check (PyPI), mandatory update block and version markers
└── ui/                     # Sub-package: TUI components (Textual)
    ├── config_app.py       # `gitpr config` TUI (env + project stores)
    ├── issue_app.py        # Issue editing and publishing TUI (config-gated sub-issue switch, number/URL parent field)
    ├── pr_picker_app.py    # Retroactive issue PR picker
    ├── transfer_issue_screen.py # Cross-repository issue transfer screen
    ├── commit_app.py       # Commit message TUI
    ├── pr_base_app.py      # Publish-time base-branch repair modal
    ├── pr_publish_app.py   # PR publisher TUI + staging selection + commit screens
    ├── chat_app.py         # Pair-programming chat TUI
    ├── metrics_app.py      # Metrics dashboard TUI (ASCII charts)
    ├── metrics_migration_app.py # Metrics ledger migration screen
    ├── linter_app.py       # Linter violations display
    ├── help_screen.py      # Help modal (F1) — shortcuts and instructions
    ├── pr_publish_help.py  # PR publisher help modal
    └── demo/               # Guided demo TUI apps

scripts/            # Localized git hook templates (5 languages)
templates/          # Remote templates served from GitHub (--skill)
langs/              # Translation files (pt_br, pt_pt, es, es_es, fr, fr_fr)
extensions/vscode/  # Thin MCP client VS Code extension
action.yml          # Composite GitHub Action (gitpr check)
tests/              # Unit tests (unittest + mock)
docs/               # Technical documentation (EN canonical + language suffixes)
docs/adr/           # Architecture Decision Records (0001..0035)
```

---

## **📜 Architecture Decision Records**

Architectural decisions are recorded as numbered ADRs in [docs/adr/](adr/):

| ADR | Title |
| --- | --- |
| [ADR-0001](adr/0001-scm-abstraction.md) | Multi-Forge SCM Abstraction (`ScmProvider`) |
| [ADR-0002](adr/0002-reviewer-suggestion.md) | Reviewer Suggestion for Pull Requests (`suggest_reviewers`) |
| [ADR-0003](adr/0003-gitpr-release-subcommand.md) | First CLI Subcommand (`gitpr release` via `click.group`) |
| [ADR-0004](adr/0004-gitpr-release-flat-modules.md) | `gitpr release` Feature in Flat Modules (no DDD layers) |
| [ADR-0005](adr/0005-fix-subcommand-package.md) | `gitpr fix` Feature in the `src/fix/` Subpackage |
| [ADR-0006](adr/0006-review-pr-subcommand.md) | Remote PR Review as `gitpr review-pr` with `DiffSource` Outside the Engine |
| [ADR-0007](adr/0007-split-apply-safety.md) | Split Uses Its Own Diff Capture, Requires Clean Index, No Smart Excludes |
| [ADR-0008](adr/0008-secret-ruleset-location-and-severity.md) | Security Ruleset Is Embedded and Uses Only `error`/`warning` |
| [ADR-0009](adr/0009-metrics-ledger.md) | Usage Ledger Is SQLite, One Row per Run, Written Synchronously |
| [ADR-0010](adr/0010-mentor-domain-package.md) | Domain Structure and Coupling of `gitpr mentor` |
| [ADR-0011](adr/0011-risk-scoring-domain-structure.md) | `gitpr risk` Domain Architecture and Ingestion |
| [ADR-0012](adr/0012-policy-packs.md) | Policy Packs: Declarative Manifest Over Fixed Skills |
| [ADR-0013](adr/0013-baseline-suppressions.md) | Findings Baseline: Fingerprint Identity, Auditable Decisions, Layers |
| [ADR-0014](adr/0014-check-ci-command.md) | `gitpr check`: Unified CI Command |
| [ADR-0015](adr/0015-editor-extension-thin-client.md) | Editor Extension as an MCP Thin Client |
| [ADR-0016](adr/0016-project-local-pr-base.md) | Project-Local Pull Request Target Base |
| [ADR-0017](adr/0017-secret-ruleset-coverage-extension.md) | Embedded Security Ruleset Coverage Extension |
| [ADR-0018](adr/0018-reviewer-attach-returns-read-back.md) | `request_pull_request_reviewers` Returns the Read-Back |
| [ADR-0019](adr/0019-canonical-package-version-ssot.md) | Canonical Package Version SSOT and Agent Documentation Sync |
| [ADR-0020](adr/0020-local-formato-registro.md) | Issue Registry: Location, Format and Versioning |
| [ADR-0021](adr/0021-sem-chave-de-usuario.md) | Single Registry per Repository, No User Key |
| [ADR-0022](adr/0022-verificacao-de-estado.md) | State Verification and Failure Policy |
| [ADR-0023](adr/0023-insercao-e-idempotencia.md) | Description Insertion and Idempotency |
| [ADR-0024](adr/0024-momento-da-pergunta-e-modos.md) | Timing of the Prompt and Execution Modes |
| [ADR-0025](adr/0025-uso-do-scmprovider.md) | Use of `ScmProvider` and GitHub Scope |
| [ADR-0026](adr/0026-ciclo-de-vida-do-registro.md) | Registry Lifecycle |
| [ADR-0027](adr/0027-multiforge-issue-autoclose.md) | Multi-Forge Issue Auto-Close (GitLab, Bitbucket, Azure) |
| [ADR-0028](adr/0028-per-provider-scm-settings.md) | Per-Repository Forge and Per-Provider Credential |
| [ADR-0029](adr/0029-action-unified-check-migration.md) | Composite Action Contract Break with `gitpr check` |
| [ADR-0030](adr/0030-documentation-site-language-fallback.md) | Multilingual Fallback Contract on the Documentation Site |
| [ADR-0031](adr/0031-dashboard-ascii-charts-and-tabbed-navigation.md) | 2D ASCII Charts and Tabbed Navigation in the Metrics Dashboard |
| [ADR-0032](adr/0032-project-configuration-seed-segregation.md) | Runtime Auto-Seed vs Explicit Project Configuration Provisioning |
| [ADR-0033](adr/0033-per-repo-scm-provisioning-migration.md) | Per-Repository SCM Migration Note and Automated Provisioning |
| [ADR-0034](adr/0034-strict-boolean-update-check-migration.md) | Strict Evaluation of the Update Check Switch (`GITPR_SKIP_UPDATE_CHECK`) |
| [ADR-0035](adr/0035-map-reduce-per-provider-token-partitioning.md) | Intra-File Slicing and Per-Provider Token Limits in Map-Reduce |

---

## **📚 Detailed Documentation**

Each feature has a dedicated guide in `docs/` (English canonical + `.pt_br` / `.pt_pt` / `.es_es` / `.fr_fr`):

* [pull-request-publication.md](pull-request-publication.md) — PR Publisher (TUI, auto-commit, merge)
* [config-tui.md](config-tui.md) — `gitpr config`: categories, env + project stores, PR target base
* [pr-descricao-padrao.md](pr-descricao-padrao.md) — Default PR description mode
* [understanding_chat_functionality.md](understanding_chat_functionality.md) — Pair-programming chat
* [mcp-integration.md](mcp-integration.md) — MCP integration with editors
* [mcp-annotations.md](mcp-annotations.md) — MCP tool annotations
* [mcp-prompts.md](mcp-prompts.md) — MCP predefined prompts
* [metricas-telemetria.md](metricas-telemetria.md) — Metrics and local telemetry
* [plugins-system.md](plugins-system.md) — Global plugin system
* [map-reduce-diff.md](map-reduce-diff.md) — Map-reduce for giant diffs
* [smart-excludes.md](smart-excludes.md) — Token optimization
* [hooks-versioning.md](hooks-versioning.md) — Hook versioning and auto-sync
* [git-hooks-locais.md](git-hooks-locais.md) — Local git hooks guide
* [linter-regras-customizadas.md](linter-regras-customizadas.md) — Linter rules and external linters
* [guia-regex-gitpr.md](guia-regex-gitpr.md) — Regex guide for linter rules
* [github-ci-linter.md](github-ci-linter.md) — CI integration for the linter
* [blame-arqueologo.md](blame-arqueologo.md) — Code archaeology (git blame)
* [issue-tui-help.md](issue-tui-help.md) — Standardized issues and TUI
* [gitpr-issue-option.md](gitpr-issue-option.md) — Issue generation options
* [issue-by-pr.md](issue-by-pr.md) — Retroactive issues from existing Pull Requests (`--pr`)
* [issue-transfer.md](issue-transfer.md) — Cross-repository issue transfer
* [sub-issues.md](sub-issues.md) — Native GitHub sub-issues and Project board cleanup
* [issue-autoclose.md](issue-autoclose.md) — Automatic issue closure (`--close-issue`)
* [commit-message-ia.md](commit-message-ia.md) — AI commit messages
* [code-review-ia.md](code-review-ia.md) — AI code review
* [review-pr.md](review-pr.md) — Remote pull request review (`gitpr review-pr`)
* [fix-command.md](fix-command.md) — Review findings as reviewable patches (`gitpr fix`)
* [split-command.md](split-command.md) — Atomic commit splitter (`gitpr split`)
* [release-notes.md](release-notes.md) — Changelog and release notes (`gitpr release`)
* [check-ci.md](check-ci.md) — Unified CI check (`gitpr check`)
* [risk-scoring.md](risk-scoring.md) — Local risk scoring (`gitpr risk`)
* [policy-packs.md](policy-packs.md) — Shared quality policy packs (`gitpr policy`)
* [baseline-suppressions.md](baseline-suppressions.md) — Baseline and auditable suppressions (`gitpr baseline`)
* [mentor-mode.md](mentor-mode.md) — Pedagogical mentor explanations (`gitpr mentor`)
* [explain-pr.md](explain-pr.md) — Reviewer guide generator (`gitpr explain`)
* [tests-generate.md](tests-generate.md) — AI test suite generation (`gitpr tests generate`)
* [suggested-reviewers.md](suggested-reviewers.md) — Suggested reviewers for pull requests
* [scm-multiforge.md](scm-multiforge.md) — Multi-forge SCM support
* [demo.md](demo.md) — Guided demo (`gitpr demo`)
* [badge.md](badge.md) — Adoption badge (`gitpr badge`)
* [editor-extension.md](editor-extension.md) — VS Code editor extension
* [marketplace-publishing-guide.md](marketplace-publishing-guide.md) — Publishing the extension to the marketplace
* [usage-log.md](usage-log.md) — Local usage log
* [install-wizard.md](install-wizard.md) — Setup wizard
* [i18n_explanation.md](i18n_explanation.md) — i18n engine
* [github-pat-integration.md](github-pat-integration.md) — GitHub PAT security
* [git-status.md](git-status.md) — Uncommitted file status listing
* [untracked-files.md](untracked-files.md) — Untracked files explanation
* [auto-update.md](auto-update.md) — Auto-updater and mandatory update block
* [version-markers.md](version-markers.md) — Version markers and OTA resources
* [tutorial/install-from-source.md](tutorial/install-from-source.md) — Installing from source and unblocking the update gate
* [providers-ia.md](providers-ia.md) — AI providers (Gemini, DeepSeek, Ollama)
* [skill-template.md](skill-template.md) — Skills and templates system
* [animated-spinner.md](animated-spinner.md) — Animated spinner and thinking words
* [smart-cache.md](smart-cache.md) — Local MD5 prompt cache
* [secret-scanning.md](secret-scanning.md) — Built-in secret scanning ruleset
* [sast-bridges.md](sast-bridges.md) — SAST bridges (Semgrep, Gitleaks, Bandit)
* [testing-and-ci.md](testing-and-ci.md) — Test suite and CI workflows

Tutorials (Portuguese only):

* [github-issue-prompt-com-gh.md](extra/github-issue-prompt-com-gh.md) — Formatting and updating issues via gh CLI
* [como_reverter_commit_git_localmente.md](extra/como_reverter_commit_git_localmente.md) — Reverting commits locally
* [testar_sem_usar_pypi.md](extra/testar_sem_usar_pypi.md) — Testing without spending a PyPI version
* [otimizacao-de-tokens.md](otimizacao-de-tokens.md) — Token optimization in context files (.gitpr.*.md)

---
