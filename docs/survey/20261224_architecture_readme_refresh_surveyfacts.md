# Survey Facts — ARCHITECTURE.md refresh (5 languages) and README recent-features update (5 languages)

- **Date:** 2026-12-24
- **Branch:** develop_natan
- **Trigger:** `/grill-with-docs` — "Atualize o docs\ARCHITECTURE.md e nos outros idiomas suportados / E tambem atualize as novas implementações recentes em README.md e nos outros idiomas suportados"

## Task context

Both documents lagged behind the current codebase (v1.10.0):

- **`docs/ARCHITECTURE.md`** (277 lines at survey time) still described the pre-1.0 architecture: 20 numbered sections; Key Features missing `fix`, `review-pr`, `split`, `release`, `check`, `risk`, `policy`, `baseline`, `mentor`, `explain`, `tests generate`, `demo`, `badge`, the editor extension and the GitHub Action; MCP described as "12 tools" (actual: 18); Issues described with "3 context engines" (actual: 4, including `--pr`); §11 spoke of telemetry in daemon threads (actual: synchronous SQLite ledger in `src/ledger.py`); §19 said multi-forge was "in development after v0.0.37"; the project tree lacked `application/`, `domain/`, `fix/`, `review/`, `split/`, `issue_autoclose/`, `branding/`, `demo/`, `policy_packs/`, `infrastructure/{git,baseline,ci,linter/external,policy}`, many modules/UIs, `extensions/`, `action.yml` and `docs/adr/`; the docs index omitted 22 top-level docs and 34 of the 35 ADRs.
- **ARCHITECTURE translations** (pt_br, pt_pt, es_es, fr_fr) had drifted from EN (missing §20 and tree entries; headings 27 vs 26, bullets 77 vs 69, fences 4 vs 2), which is why `"ARCHITECTURE"` sat in `_PARITY_EXCEPTIONS` of `tests/unit/test_docs_translation_parity.py`.
- **READMEs (5 languages):** sub-issues only appeared in the index row; `--pr` only in the index and the `-is` bullet still said "3 context engines"; `docs/issue-transfer` was the only top-level doc without an index row; `gitpr metrics` was absent from the advanced-command list; the MCP count said 16 (actual 18 — `get_baseline_status` and `get_usage_metrics` missing from the table); translation drift: `README.fr_fr.md` `review-pr` bullet had no docs link and no `--post-comment`, the `code-review-ia` bullets in pt_pt/es_es/fr_fr omitted remote PR review, and `README.fr_fr.md` had an extra blank line between the `demo` and `badge` index rows.
- Working tree note: uncommitted changes from the prior sub-issues i18n/docs task were present (including the `sub-issues` index row in the five READMEs) — to be preserved and complemented, not reverted.

## Round 1 — decisions

| Question | Answer |
|----------|--------|
| ARCHITECTURE scope | Refresh completo (Recommended) — Key Features, tech stack, full project tree, new sections for recent subsystems, fix the "in development" note, complete docs index + reference all 35 ADRs |
| ARCHITECTURE translations | Traduzir tudo em paridade e remover a exceção (Recommended) — rewrite all 4 translations structurally identical to EN; remove `"ARCHITECTURE"` from `_PARITY_EXCEPTIONS` |
| README recent implementations | All four selected (Recommended each): sub-issues (`--parent`/`--remove-from-projects`), `--pr` + fix 3 → 4 context engines, issue transfer (index row + mention in `-is`), `gitpr metrics` command |
| README parity fixes | Corrigir tudo (Recommended) — fr_fr `review-pr` link + `--post-comment`; `code-review-ia` remote PR review in pt_pt/es_es/fr_fr; fr_fr stray blank line; 16 → 18 annotated tools + add `get_baseline_status`/`get_usage_metrics` rows |

## Round 2 — decisions

| Question | Answer |
|----------|--------|
| Section structure | Manter 1–20 + novas 21+ (append new numbered sections, same heading style `### **N. Title (file)**`) |
| ADRs | Link to `docs/adr/` + tabela das 35 ADRs (`| ADR | Title |`, 35 rows, `[ADR-NNNN](adr/NNNN-slug.md)`) |

## Facts report

- **Parity test mechanics:** `tests/unit/test_docs_translation_parity.py` requires every top-level `docs/*.md` to have `.pt_br/.pt_pt/.es_es/.fr_fr` siblings with an identical signature: heading-level sequence, count of table rows (`^\|`), count of bullets (`^\s*[-*]\s`), and count of code fences. `_EN_ONLY = {}`; `_PARITY_EXCEPTIONS` still holds check-ci, git-hooks-locais, git-status, linter-regras-customizadas, mentor-mode and skill-template after removing ARCHITECTURE.
- **Real code facts confirmed during the survey:**
  - MCP tools in `src/mcp_server.py`: 18 (incl. `list_fix_candidates`, `review_remote_pr`, `get_baseline_status`, `get_usage_metrics`); 19 resources; 7 prompts.
  - `-is`: 4 context engines (`diff` default, `-ht`/`--history`, `-b`/`--blame`, `--pr [number]` optional, mutually exclusive with `-ht`/`-b`); `--parent INTEGER` and `--remove-from-projects` are modifiers of `--issue` (`click.UsageError` when used alone); `--pr` picks interactively when the number is omitted and reads the PR via `list_pull_requests`/`get_pull_request` (`pr_picker_app.py`).
  - Sub-issues: native GitHub GraphQL `addSubIssue`; `--remove-from-projects` removes each `ProjectV2Item` (paginated); both steps run independently and degrade gracefully on other forges.
  - Issue transfer: opt-in per repository through `issue.transfer_enabled` in `.gitpr/conf/gitpr.config.yml` (seeded in `src/project_config.py`), global fallback `GITPR_ISSUE_TRANSFER`, default `false`; GitHub same-owner only, GitLab any accessible project; Bitbucket/Azure skipped gracefully; `TransferIssueScreen` UI; automatic close follows the transferred issue.
  - Metrics: `src/ledger.py` SQLite at `~/.gitpr/metrics/telemetry.db` (WAL, UUID PK, `PRAGMA user_version`), synchronous writes; `gitpr metrics` subcommands `export`, `bundle`, `merge`, `migrate`, `prune`, `purge`, `dashboard`, hidden `hook-event`; cost table overridable via `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`; `GITPR_METRICS_CURRENCY`.
  - ADRs: 35 files in `docs/adr/` (`0001-scm-abstraction.md` .. `0035-map-reduce-per-provider-token-partitioning.md`).
- **Conventions applied:**
  - ARCHITECTURE translations keep English filenames in relative links (`[adr/0001-scm-abstraction.md](adr/0001-scm-abstraction.md)`) with translated link text; heading format `### **N. Title (file)**`; §20 YAML fence content identical across languages; ADR titles translated; "Tutorials (Portuguese only):" is a plain text line, not a heading (keeps heading counts equal).
  - README docs-site links: `https://gitpr.natanfiuza.dev.br/docs/<slug>?lang=pt_br|pt_pt|es|fr`; EN has no query; es_es → `es`, fr_fr → `fr`.
- **Findings kept out of scope:** `docs/gitpr-issue-option.md` (§1 "Triple Context Engine") and `docs/issue-tui-help.md` (§2 "Context Engines (3 Generation Modes)") still describe three engines; the README index rows describing them were left untouched, and the issue is noted in the Completion Report's next steps.
- **Verification results:**
  - Structural signature equal for all 5 `docs/ARCHITECTURE*.md`: 36 headings `(1, 2, 2, 2, 3×28, 2, 2, 2, 2)`, 53 table rows, 153 bullets, 4 fences; 486 lines each.
  - Relative links in each ARCHITECTURE: 99 matches, all resolve (2 are `url` placeholders inside the backticked changelog format); 35 ADR rows per file; no stale markers (`12 tools`, `in development`, `v0.0.37`, `3 context engines`, `16 tools`, `16 annotated`).
  - Tests: `tests/unit/test_docs_translation_parity.py`, `tests/test_doc_links.py`, and 6 more docs/i18n parity suites → 54 passed; `tests/unit` → 29 passed.
  - READMEs: 18 MCP tool rows in all 5; `issue-transfer` linked in all 5; `18 annotated tools` in EN; `gitpr metrics` line in each; `?lang=` link count 92 in pt_br, pt_pt, es_es and fr_fr (up from 87/87/87/86: +4 new links each plus the fr_fr `review-pr` link).
- **Git constraint:** no `git add`, `git commit` or `git push`; all changes remain uncommitted in the working tree, alongside the untouched prior-task changes.
