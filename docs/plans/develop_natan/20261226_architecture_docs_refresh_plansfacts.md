# Plan facts — Architecture docs refresh: sync `docs/ARCHITECTURE.md` (5 languages), companion docs and a docs link guard

- Branch: `develop_natan`
- Date: 2026-12-26
- Task: bring `docs/ARCHITECTURE.md` and its 4 translations (`pt_br`, `pt_pt`, `es_es`, `fr_fr`) back in sync with the code, fix the confirmed drift in the companion docs and `CLAUDE.md`, close the broken YAML fences in the `linter-regras-customizadas` translations and add a relative-link guard for all top-level `docs/*.md`.

## Audit facts (before changes)

- `docs/ARCHITECTURE.md` (486 lines) was last rewritten on 2026-12-24 (commit `e765050`). Its 4 translations are line-aligned mirrors enforced by `tests/unit/test_docs_translation_parity.py` (same heading levels, table rows, bullets, code fences, non-empty content).
- All 5 ARCHITECTURE files: 486 lines, 35 headings, 53 table rows, identical link multiset; 0 broken relative links (99 link targets).
- Drift found in ARCHITECTURE: sub-issue bullet missing `#N`/URL parent and `issue.sub_issue_enabled` / `GITPR_ISSUE_SUBSUBE` opt-in (also `--remove-from-projects` wait/retries); setup wizard described as 4 steps (real: 5 — Project Local Configuration, Skill Templates, Git Hooks, MCP, API Key); `gitpr seed` / `--seed` absent from Key Features; §2 Skills listed `.gitpr.linter.yml` as a skill and omitted `tests`/`explain`/`mentor` (11 skill files in `src/config.py:87-100`); §15 i18n missing the AST guard `TestDisplayedTextUsesI18n`, the 6 catalogs and the deliberate untranslated `ORIGIN`/`REFACTORING` terms; §20 missing per-field documentation links (`ConfigField.doc` / `FieldRow`); §25 missing the transfer fallback `GITPR_ISSUE_TRANSFER`, `parse_issue_url()`, cross-repo parent repo resolution, the config-gated switch and the paginated project cleanup with `project_cleanup_delay`; translations translated the code placeholder `-b file:lines`.
- Companion docs: `docs/mcp-integration.md` and translations listed 13 of 18 MCP tools and 9 of 19 resources (missing `list_fix_candidates`, `review_remote_pr`, `get_usage_metrics`, `run_check`, `publish_pull_request`; `skill://release`, `skill://fix`); `docs/skill-template.md` listed 7 skills + the linter and said "the seven `.gitpr.*.md` files", missing `fix`/`tests`/`explain`/`mentor` and the `gitpr fix` mapping; `docs/gitpr-issue-option.md` still documented `--parent N` only; `CLAUDE.md` said `**Tools (16):**` with no `run_check` / `publish_pull_request` rows.
- Markdown defect: the 4 `docs/linter-regras-customizadas.*.md` translations had unclosed ```YAML fences, leaking code blocks into prose (EN closes them). pt_pt/es_es/fr_fr are shorter copies (146 lines vs EN 232), already listed in `_PARITY_EXCEPTIONS`.
- `_PARITY_EXCEPTIONS` in `tests/unit/test_docs_translation_parity.py` still carried `"skill-template": "table rows 20 vs 18"` although the translations can match EN after the fix.

## Confirmed decisions (grill rounds)

1. **Escopo:** fix all confirmed drift in `docs/ARCHITECTURE.md` + 4 translations — surgical edits, no rewrite, identical structure and links across the 5 files.
2. **Docs vizinhos:** also correct `docs/mcp-integration.md`, `docs/skill-template.md`, `docs/gitpr-issue-option.md` (5 languages each) and `CLAUDE.md` (EN only) — complete corrections.
3. **i18n §15:** include the full uncommitted i18n coverage facts (AST guard, catalog sync, 6 catalogs, untranslated technical terms).
4. **Teste de links:** add a test covering all top-level `docs/*.md` (EN + 4 language variants).

## Implementation

- `docs/ARCHITECTURE.{md,pt_br,pt_pt,es_es,fr_fr}.md`: sub-issue bullet (platform, number/`#N`/URL parent, cross-repo, `--remove-from-projects`, opt-in switch, graceful degradation); wizard 5 steps; new `gitpr seed` / `--seed` Key Features bullet; §2 all 11 skill files + `.gitpr.linter.yml` as rule catalogue + `.gitpr.risk.yml` as risk rules config; §15 AST guard, 6 catalogs (`pt_br`, `pt_pt`, `es_es`, `es`, `fr_fr`, `fr`) kept in sync by `tests/sync_i18n.py` (`es` mirrors `es_es`, `fr` mirrors `fr_fr`), technical `ORIGIN`/`REFACTORING` stay untranslated; §20 `ConfigField.doc` / `FieldRow` documentation link; §25 transfer fallback `GITPR_ISSUE_TRANSFER`, sub-issue internals (`parse_issue_url()`, `add_sub_issue(parent_repo=...)`, `#create_sub_issue`/`#parent_issue`, cross-repo skips `TransferIssueScreen`, `remove_issue_from_projects()` paginated + `project_cleanup_delay`, 2.5 s, 2 passes), invariants (`--parent` forces the switch on; invalid parent warns and the issue is still created); tree comments for `config_schema.py` and `issue_app.py`; restored verbatim `-b file:lines` in the 4 translations.
- `docs/mcp-integration.{md,pt_br,pt_pt,es_es,fr_fr}.md`: 18 tool rows (added `list_fix_candidates`, `review_remote_pr`, `get_usage_metrics`, `run_check`, `publish_pull_request`) and 19 resources (added `skill://release`, `skill://fix`).
- `docs/skill-template.{md,pt_br,pt_pt,es_es,fr_fr}.md`: §1 table lists 11 `.gitpr.*.md` skills + plain-paragraph note that `.gitpr.linter.yml` is the linter rule catalogue (not a skill); §2 mapping table includes `gitpr release`, `gitpr fix`, `gitpr tests generate`, `gitpr explain`, `gitpr mentor` (linter row dropped); §5 "seven" → "eleven" (translations localized).
- `docs/gitpr-issue-option.{md,pt_br,pt_pt,es_es,fr_fr}.md`: sub-issue block rewritten for `--parent TEXT` (number, `#123`, or GitHub issue URL including another repository), opt-in `issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`, `--remove-from-projects`, link to `sub-issues.md`.
- `CLAUDE.md`: `**Tools (16):**` → `**Tools (18):**`; `run_check` (`fail_on`, `base`, `no_ia`) and `publish_pull_request` (`title`, `body`, `base`, `draft`) rows added.
- `tests/unit/test_docs_translation_parity.py`: removed the stale `"skill-template"` entry from `_PARITY_EXCEPTIONS` (translations now structurally match EN; `test_parity_exceptions_are_still_real` requires removing stale entries).
- `docs/linter-regras-customizadas.{pt_br,pt_pt,es_es,fr_fr}.md`: closed the unclosed ```YAML fences (check-route-verbs + the last rules block in each file), so each file has an even number of fence markers (pt_br 10 like EN, pt_pt/es_es/fr_fr 8).
- `tests/test_doc_links.py`: added `TestDocsRelativeLinks` (`test_all_docs_relative_links_resolve`, `test_scanner_skips_code_external_links_and_anchors`, `test_scanner_reports_broken_link_with_line_number`) — scans every top-level `docs/*.md` for markdown links, skipping fenced blocks, inline code spans, external schemes, pure anchors and empty targets; resolves relative paths against the file's directory and reports `file:line: target`.

## Verification

- Structural signature script over all edited doc sets: ARCHITECTURE (35 headings / 53 rows / 158 bullets / 4 fences), mcp-integration (20/43/19/16), skill-template (6/26/4/6), gitpr-issue-option (9/0/13/0) — identical across the 5 languages.
- `PYTHONIOENCODING=utf-8 python -m pytest tests/test_doc_links.py tests/unit/test_docs_translation_parity.py tests/unit/test_auto_update_docs_parity.py tests/unit/test_check_ci_docs_parity.py tests/unit/test_marketplace_publishing_guide_docs_parity.py tests/unit/test_scm_multiforge_docs_parity.py tests/unit/test_project_config_seed_docs.py -q` → 35 passed.
- Fence marker check: `linter-regras-customizadas` 10 marks, `.pt_br` 10, `.pt_pt`/`.es_es`/`.fr_fr` 8 — all even, no unclosed fence.
- `git diff --check` clean (exit 0; only Git LF→CRLF notices).
- No `git add` / `commit` / `push`; prior i18n working-tree changes untouched.

## Out of scope / next steps

- `docs/version-markers.md` carries stale example values (`v0.0.39`, `1.5.0`).
- `docs/gitpr-issue-option.md` heading still says "Triple Context Engine" though 4 engines exist (diff, history, blame, transfer).
- Remaining `CLAUDE.md` sync notes (skills type list still names `linter.yml`; architecture tree omits newer modules) were left untouched per the scoped "Tools count only" decision.
