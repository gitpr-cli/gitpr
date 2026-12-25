# Plan Facts — Sub-issue analysis, 5-language docs and i18n

- **Date:** 2026-12-23
- **Branch:** develop_natan
- **Task:** sub_issue_docs_i18n
- **Origin:** `/grill-with-docs` session (2 Q&A rounds, shared understanding confirmed) + approved plan

## Decisions (from the grill rounds)

| # | Question | Decision |
|---|----------|----------|
| 1 | i18n scope | Fix fully: add missing keys to all 6 `langs/*.json`, wrap `base.py` messages in `__()`, add `HELP_MAP`/`HELP_PRIORITY`, bump `__lang_version__` |
| 2 | Docs scope | Full parity in 5 languages: `sub-issues` in 5 langs, `gitpr-issue-option` section in 3 missing langs, `issue-tui-help` parent field in 5 langs, README index in 5 READMEs |
| 3 | Behavior defects | Fix all in code (not just document) |
| 4 | Documentation style | Enrich `docs/sub-issues*` with behavior nuances + mandatory Completion Report |
| 5 | Link vs cleanup | Independent operations — cleanup runs even if link fails/unsupported |
| 6 | `--parent`/`--remove-from-projects` without `-is` | `click.UsageError` (exit code 2) |
| 7 | Provider message i18n | Wrap the 3 new `base.py` messages + the `_resolve_issue_node_id` f-string only; pre-existing messages untouched |
| 8 | Tests | Update and expand |

## Execution outline

1. **Provider fixes** — `src/infrastructure/scm/base.py` (`__()` on 3 new messages), `src/infrastructure/scm/github_provider.py` (i18n resolve message, paginated `projectItems`).
2. **TUI decoupling** — `src/ui/issue_app.py`: separate try/except blocks for `add_sub_issue` and `remove_issue_from_projects`; own cleanup-failure warning key.
3. **CLI** — `src/main.py`: `UsageError` when modifiers used without `--issue`; `HELP_MAP` entries `parent`/`remove-from-projects`; `HELP_PRIORITY` 23/24.
4. **i18n** — add 18 sub-issue keys + translate 37 pre-existing missing keys (`--pr` picker and issue-transfer) + remove 1 orphan key in all 6 `langs/*.json`; bump `__lang_version__` to `v0.0.46`.
5. **Docs (5 languages)** — `docs/sub-issues.{md,pt_br,pt_pt,es_es,fr_fr}.md`; `gitpr-issue-option` sub-issue section (pt_pt/es_es/fr_fr); `issue-tui-help` parent field (5 langs); README index (5 files).
6. **Tests** — `tests/scm/test_github_subissues.py`: pagination, decoupled cleanup, cleanup-failure warning, CLI validation, contextual help (`-h --parent 123`).
7. **Artifacts** — Completion Report, plan facts (this file), survey facts.

## Verification

- `python -m pytest tests/test_i18n.py tests/unit/test_docs_translation_parity.py tests/scm/test_github_subissues.py tests/test_doc_links.py -q` → 52 passed.
- `python -m pytest tests/scm/ -q` → 387 passed, 2 skipped.
- `python run.py --parent 123` → exit code 2 with usage error.
- `python run.py -h --parent 123` → contextual help shown with doc link.
- All 6 `langs/*.json` valid JSON with equal key count (1861).
- No git commit/push/add performed (CLAUDE.md rule); changes left in working tree.
