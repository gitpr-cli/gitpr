# Survey Facts — Sub-issue analysis, 5-language docs and i18n

- **Date:** 2026-12-23
- **Branch:** develop_natan
- **Trigger:** `/grill-with-docs` — "Analise a criação da sub issue / Crie a sua documentação em docs/ lembrando de criar nos 5 idiomas / Verifique se foi aplicado i18n nesta nova implementação de sub issue"

## Task context

The native GitHub sub-issue feature landed in commits `07e67fb` (code: `--parent`, `--remove-from-projects`) and `52a1f2d` (docs: English + pt_br). The audit found three gaps:

1. **Incomplete i18n** — the 8 new UI strings were wrapped in `__()`, but none of those keys existed in the 6 `langs/*.json` files, so all fell back to English and `tests/test_i18n.py::test_no_missing_keys` failed. Three new messages in `src/infrastructure/scm/base.py` were raw literals; `--parent`/`--remove-from-projects` had no `HELP_MAP`/`HELP_PRIORITY` entries; `__lang_version__` was not bumped.
2. **Docs only EN + pt_br** — `docs/sub-issues.md` lacked pt_pt/es_es/fr_fr; the new section in `gitpr-issue-option` existed only in EN/pt_br; `issue-tui-help` (5 languages) did not mention the Parent Issue field; README did not index `sub-issues`. `tests/unit/test_docs_translation_parity.py` failed.
3. **Behavior defects** — Project board cleanup was nested inside sub-issue link success; cleanup errors were reported as link failures; `projectItems(first: 20)` had no pagination; `--parent`/`--remove-from-projects` were accepted without `-is`.

## Round 1 — decisions

- i18n: **Fix everything** (all 6 lang files, `__()` wrapping in `base.py`, HELP_MAP entries, version bump).
- Docs: **Full parity** in 5 languages across sub-issues, gitpr-issue-option, issue-tui-help, README.
- Code: **Fix all behavior issues** rather than only documenting them.
- Analysis output: **Documentation + Completion Report**.

## Round 2 — decisions

- Sub-issue link and `--remove-from-projects` cleanup: **Independent operations** (cleanup still runs if the link fails or is unsupported).
- Modifiers without `-is`: **`click.UsageError`** (exit code 2).
- Provider i18n scope: **The 3 new `base.py` messages + the `_resolve_issue_node_id` f-string**; pre-existing messages left untouched.
- Tests: **Update and expand**.

## Facts report

- i18n engine: `src/i18n.py` uses the English text as the key and `str.format(**kwargs)` for placeholders; 6 lang files `langs/{pt_br,pt_pt,es,es_es,fr,fr_fr}.json` kept in parity (`es`=`es_es`, `fr`=`fr_fr`).
- Pre-existing i18n debt discovered during verification: 37 keys missing from all 6 lang files (originating from the `--pr` PR-picker and issue-transfer features) plus 1 orphan key per file (old 3-context-engine HELP_MAP description). All translated/removed so `tests/test_i18n.py` passes; key count is now 1861 in all 6 files.
- Docs parity rule: `tests/unit/test_docs_translation_parity.py` requires every top-level `docs/*.md` to have `.pt_br/.pt_pt/.es_es/.fr_fr` siblings with identical structural signature.
- `--parent` is declared as `type=int` (value-taking), so contextual help requires `gitpr -h --parent 123`; docs were corrected accordingly.
- Verification results: 52 passed (i18n, docs parity, sub-issues, doc links); full `tests/scm/` 387 passed, 2 skipped; CLI `--parent 123` without `-is` exits 2; `-h --parent 123` shows contextual help with docs URL.
- No commits, pushes or staging were performed (CLAUDE.md rule); all changes remain in the working tree.
