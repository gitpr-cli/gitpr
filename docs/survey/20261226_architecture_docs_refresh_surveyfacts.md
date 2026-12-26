# Survey facts — Architecture docs refresh: sync `docs/ARCHITECTURE.md` (5 languages), companion docs and a docs link guard

- Branch: `develop_natan`
- Date: 2026-12-26
- Request: "Atualize docs\ARCHITECTURE.md e em todos os idiomas suportados" — update `docs/ARCHITECTURE.md` and every supported language variant.

## Facts gathered before the change

- Docs contract (repo): canonical `<name>.md` + `.pt_br`, `.pt_pt`, `.es_es`, `.fr_fr`; identical heading structure, table row count, bullet count and code fence count across the 5; inter-doc links keep the EN base filenames; code, flags, env vars, paths and anchors stay verbatim in code spans.
- `tests/unit/test_docs_translation_parity.py`: every top-level `docs/*.md` needs 4 non-empty translations with the same structural signature; `_PARITY_EXCEPTIONS` entries must still diverge (`test_parity_exceptions_are_still_real`); `ARCHITECTURE` is not exempt. Other parity suites: `test_auto_update_docs_parity.py`, `test_check_ci_docs_parity.py`, `test_marketplace_publishing_guide_docs_parity.py`, `test_scm_multiforge_docs_parity.py`, `test_project_config_seed_docs.py`.
- `docs/ARCHITECTURE.md` + 4 translations: 486 lines, 35 headings, 53 table rows, identical link multiset, 0 broken relative links (99 targets). Naive scan of `docs/*.md` flagged 40 "broken" links in 20 files: 36 were code samples in well-formed fences/spans; 4 were real defects — the 4 `linter-regras-customizadas` translations had unclosed ```YAML fences.
- Real counts from code: MCP server 18 tools / 19 resources / 7 prompts (`src/mcp_server.py`); skill files 11 — `commit`, `pr`, `review`, `filereview`, `issue`, `blame`, `release`, `fix`, `tests`, `explain`, `mentor` (`src/config.py:87-100`); `.gitpr.linter.yml` is not a skill (`src/config.py:81-86`); `.gitpr.risk.yml` is the risk rules config (`src/domain/risk/risk_rules.py:202-204`); setup wizard 5 steps (`src/core.py:2343-2427`); `gitpr seed` / `--seed` exists (`src/main.py:4359`, documented in `docs/install-wizard.md`).
- Post-2026-12-24 behaviour changes not yet in ARCHITECTURE: opt-in sub-issue switch `issue.sub_issue_enabled` / `GITPR_ISSUE_SUBSUE`, `--parent` accepting `N`, `#N` or a GitHub issue URL (including another repository), `parse_issue_url()`, `add_sub_issue(parent_repo=...)`, `remove_issue_from_projects()` paginated with `project_cleanup_delay` (2.5 s, 2 passes); `GITPR_ISSUE_TRANSFER` fallback; `ConfigField.doc` per-field documentation links; i18n AST guard `TestDisplayedTextUsesI18n` in `tests/test_i18n.py` and 6 catalogs in `langs/`.
- Companion docs drift: `docs/mcp-integration.md` 13 of 18 tools, 9 of 19 resources; `docs/skill-template.md` 7 skills + linter, "the seven `.gitpr.*.md` files", missing `gitpr fix` mapping; `docs/gitpr-issue-option.md` `--parent N` only; `CLAUDE.md` `**Tools (16):**` missing `run_check` and `publish_pull_request`.
- ADR table: 35 files `0001..0035`, all linked — nothing to add. Use-case count (15) accurate. MCP counts already accurate in ARCHITECTURE.

## Decisions (grill rounds)

- **Round 1** — Escopo: "Corrigir todo drift (Recomendado)" — surgical edits in `docs/ARCHITECTURE.md` + `.pt_br`/`.pt_pt`/`.es_es`/`.fr_fr`, no rewrite, identical structure and links across 5 files. Docs vizinhos: "ARCHITECTURE + todos" — also fix `docs/mcp-integration.md`, `docs/skill-template.md`, `docs/gitpr-issue-option.md` (5 languages each) and `CLAUDE.md` (tools count 16 → 18). i18n §15: "Incluir tudo (Recomendado)". Teste de links: "Adicionar teste de links".
- **Round 2** — Escopo do teste: "Todos os docs/*.md" (EN + 4 variants). Profundidade in companion docs: "Correção completa (Recomendado)" — mcp-integration tables to 18 tools / 19 resources; skill-template 11 skills (add fix/tests/explain/mentor, fix "seven", mapping table, linter kept out of the skills list); gitpr-issue-option `--parent TEXT` (number/#N/URL), opt-in switch `issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`, `--remove-from-projects` in 5 languages; CLAUDE.md `Tools (16)` → `Tools (18)` with `run_check` and `publish_pull_request` rows.
- Plan approved via ExitPlanMode.

## Facts reported after implementation

- ARCHITECTURE ×5: sub-issue bullet, 5-step wizard, `gitpr seed`/`--seed` feature bullet, §2 11 skill files (+ linter rule catalogue, risk rules config notes), §15 AST guard + 6 catalogs + untranslated technical terms, §20 per-field documentation link, §25 transfer fallback + sub-issue internals + invariants, tree comments for `config_schema.py` and `issue_app.py`; restored verbatim `-b file:lines` in the 4 translations.
- Companion docs: mcp-integration 18 tools / 19 resources in all 5 languages; skill-template 11 skills + mapping rows (`gitpr fix`, `gitpr tests generate`, `gitpr explain`, `gitpr mentor`, `gitpr release` added in translations) + "eleven"; gitpr-issue-option sub-issue block rewritten in 5 languages; `CLAUDE.md` 18 tools with the two new rows.
- Parity test: removed stale `"skill-template"` exception from `_PARITY_EXCEPTIONS`.
- `linter-regras-customizadas` translations: unclosed ```YAML fences closed; marker counts even (pt_br 10, pt_pt/es_es/fr_fr 8).
- `tests/test_doc_links.py`: `TestDocsRelativeLinks` added (all top-level `docs/*.md`, skips fences/inline code/external/anchors, reports `file:line: target`), plus two parser self-tests.
- Results: structural signature script — ARCHITECTURE 35/53/158/4, mcp-integration 20/43/19/16, skill-template 6/26/4/6, gitpr-issue-option 9/0/13/0, identical across the 5 languages; pytest docs set = 35 passed; `git diff --check` exit 0 (only LF→CRLF notices).
- Temp scripts (`check_docs_signature.py`, `check_fences.py`) deleted.
- No `git add`/`commit`/`push` performed; prior i18n working-tree changes untouched.
