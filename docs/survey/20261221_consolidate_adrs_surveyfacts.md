# Survey — Consolidate all ADRs into `docs/adr/` with chronological renumbering

- **Date:** 2026-12-21
- **Branch:** develop_natan
- **Task:** move every ADR scattered across `docs/` into `docs/adr/` and renumber them from oldest to newest.

## Task context

The user asked to move all ADRs scattered across `docs/` into `docs/adr/`, renumbered by age (oldest → newest).

## Survey facts

### Inventory (35 ADR files, 3 locations)

| Location | Files | Existing numbering | Date range (in-file / git first-add) |
|---|---|---|---|
| `docs/plans/ADR-*` | 17 | `ADR-001`–`ADR-016`, **duplicate `ADR-002`** (release-subcommand + reviewer-suggestion), `002`/`003` release pair | 2026-09-05 → 2026-11-07 |
| `docs/adr/` (existed, tracked, no index) | 11 | `0008`–`0022` with **gaps** 0012/0013/0015/0016; `0014` has no number in its title | 2026-10-31 → 2026-11-11 |
| `docs/specs/issue-autoclose/adrs/` | 7 | spec-local Portuguese `ADR-001`–`ADR-007`, added in one commit 2026-11-01 | 2026-11-01 |

No ADR has localized variants. `CONTEXT.md` exists (domain glossary, no ADR convention); `CONTEXT-MAP.md` does not exist. `.claude/skills/domain-modeling/ADR-FORMAT.md` (mirrored in `.agents/`) mandates `docs/adr/NNNN-slug.md`.

### Date basis

- In-file dates (`**Data:**` or `**Status:** Accepted (YYYY-MM-DD)`) exist for most plans ADRs and docs/adr ADRs; `0014-canonical` and the 7 spec ADRs have no in-file date.
- Both date sources (in-file date vs git first-add) produce the **same** global ordering for every file.
- Ties: `ADR-002-gitpr-release-subcommand` vs `ADR-003-gitpr-release-flat-modules` (same date, same commit); the 7 spec ADRs (same commit); docs/adr `0008`/`0009`/`0014` on 2026-10-31; docs/adr `0017`–`0020` on 2026-11-10; docs/adr `0021`/`0022` on 2026-11-11. Tie-break: current relative order.

### Number collisions

- `ADR-001`..`ADR-007`: plans set vs specs set (unrelated).
- `ADR-002` duplicated inside `docs/plans/`.
- `ADR-008`/`009` (plans) vs `docs/adr/0008`/`0009`; `ADR-010`..`016` (plans) vs `docs/adr/0010`/`0011`/`0014`/`0017`..`0022`.
- A 4-digit mention like `ADR-0014` in docs/adr cross-refs means `docs/adr/0014-canonical-package-version-ssot.md`, not `docs/plans/ADR-014-editor-extension-thin-client.md`.

### Reference map (live surfaces)

- `CLAUDE.md`: paths `docs/plans/ADR-001-scm-abstraction.md`, `ADR-008-metrics-ledger.md`, `ADR-015-project-local-pr-base.md`; bare `ADR-004`, `ADR-006`; `docs/plans/ADR-016-per-provider-scm-settings.md`.
- `docs/*.md` guides + 4 language variants (`.pt_br`, `.pt_pt`, `.es_es`, `.fr_fr`): `ARCHITECTURE.md`, `scm-multiforge.*`, `suggested-reviewers.*`, `issue-autoclose.*`, `pull-request-publication.*`, `baseline-suppressions.*`, `auto-update.*`, `map-reduce-diff.*`, `tutorial/install-from-source.*`, `config-tui.*`.
- `src/` docstrings/comments: `main.py`, `config.py`, `config_schema.py`, `core.py`, `mcp_server.py`, `project_config.py`, `scm_settings.py`, `tui_issue.py`, `ui/config_app.py`, `security_ruleset.py`, `ledger.py`, `changelog_builder.py`, `review/diff_source.py`, `application/use_cases/run_check.py`, `domain/policy/*`, `domain/baseline/*`, `infrastructure/scm/*`, `issue_autoclose/*`.
- `tests/`: parity tests hardcode `docs/adr/` filenames — `tests/unit/test_scm_multiforge_docs_parity.py` (0020 + asserts `"ADR-016" in content`), `test_auto_update_docs_parity.py` (0021 + `0014-canonical-...`), `test_check_ci_docs_parity.py` (0011), `test_project_config_seed_docs.py` (0019); plus docstrings in `tests/issue_autoclose/*`, `tests/scm/*`, `tests/test_*.py`.
- `docs/plans/glossary-*.md` (15 files): header link `[ADR-NNN](ADR-NNN-slug.md)`.
- `docs/specs/issue-autoclose/`: `README.md:11` index row `adrs/ADR-001..007`; `00-SPEC.md` (ADR-001, ADR-003, ADR-004); `entrevista.md` (ADR-001); `PROMPT-CLAUDE-CODE.md:1` (`adrs/`).
- Historical records (NOT rewritten): `CHANGELOG.md`, `docs/reports/relatorio_estado_v0.0.13..27.md`, `docs/survey/`, `docs/claude-code/{plans,reports}/`, `docs/gemini/`, `.gitpr/reports/`, dated `docs/plans/YYYYMMDD_*` and `docs/plans/{develop_natan,main,feat}/`.
- `templates/`, `extensions/`, `scripts/` have zero ADR references.

## Decisions (grill rounds)

| # | Question | Decision |
|---|---|---|
| Q1 | Scope | **All 35 ADRs** in one chronological series under `docs/adr/` (plans + docs/adr + specs). |
| Q2 | Filename convention | `NNNN-slug.md` (matches existing `docs/adr/` and the domain-modeling skill). |
| Q3 | Heading inside each ADR | Normalize all 35 to `# ADR-NNNN — <title>` (add the number to `0019-canonical…`, which has none). |
| Q4 | Which references rewritten | **Live surfaces only** (CLAUDE.md, 5-language guides, src, tests, glossary headers, spec docs, ADR cross-links). Historical records untouched. |
| Q5 | Date basis | In-file date when present, else git first-add date; ties keep current relative order. |
| Q6 | Index file | None — only the 35 ADR files in `docs/adr/`. |
| Q7 | Spec docs under `docs/specs/issue-autoclose/` | Update them to the moved ADR files; remove the `adrs/` row/folder reference. |
| Q8 | Dated `docs/plans/YYYYMMDD_*` files | Historical — untouched. |

## Final mapping (35 files, oldest → newest)

| New (`docs/adr/`) | Old location | Basis date |
|---|---|---|
| `0001-scm-abstraction.md` | `docs/plans/ADR-001-scm-abstraction.md` | 2026-09-05 |
| `0002-reviewer-suggestion.md` | `docs/plans/ADR-002-reviewer-suggestion.md` | 2026-09-06 |
| `0003-gitpr-release-subcommand.md` | `docs/plans/ADR-002-gitpr-release-subcommand.md` | 2026-09-07 |
| `0004-gitpr-release-flat-modules.md` | `docs/plans/ADR-003-gitpr-release-flat-modules.md` | 2026-09-07 |
| `0005-fix-subcommand-package.md` | `docs/plans/ADR-004-fix-subcommand-package.md` | 2026-09-13 |
| `0006-review-pr-subcommand.md` | `docs/plans/ADR-005-review-pr-subcommand.md` | 2026-09-17 |
| `0007-split-apply-safety.md` | `docs/plans/ADR-006-split-apply-safety.md` | 2026-09-20 |
| `0008-secret-ruleset-location-and-severity.md` | `docs/plans/ADR-007-secret-ruleset-location-and-severity.md` | 2026-09-21 |
| `0009-metrics-ledger.md` | `docs/plans/ADR-008-metrics-ledger.md` | 2026-09-27 |
| `0010-mentor-domain-package.md` | `docs/plans/ADR-009-mentor-domain-package.md` | 2026-10-06 |
| `0011-risk-scoring-domain-structure.md` | `docs/plans/ADR-010-risk-scoring-domain-structure.md` | 2026-10-07 |
| `0012-policy-packs.md` | `docs/plans/ADR-011-policy-packs.md` | 2026-10-09 |
| `0013-baseline-suppressions.md` | `docs/plans/ADR-012-baseline-suppressions.md` | 2026-10-10 |
| `0014-check-ci-command.md` | `docs/plans/ADR-013-check-ci-command.md` | 2026-10-14 |
| `0015-editor-extension-thin-client.md` | `docs/plans/ADR-014-editor-extension-thin-client.md` | 2026-10-16 |
| `0016-project-local-pr-base.md` | `docs/plans/ADR-015-project-local-pr-base.md` | 2026-10-30 |
| `0017-secret-ruleset-coverage-extension.md` | `docs/adr/0008-secret-ruleset-coverage-extension.md` | 2026-10-31 |
| `0018-reviewer-attach-returns-read-back.md` | `docs/adr/0009-reviewer-attach-returns-read-back.md` | 2026-10-31 |
| `0019-canonical-package-version-ssot.md` | `docs/adr/0014-canonical-package-version-ssot.md` | git-add 2026-10-31 21:04 |
| `0020-local-formato-registro.md` | `docs/specs/issue-autoclose/adrs/ADR-001-local-formato-registro.md` | git-add 2026-11-01 |
| `0021-sem-chave-de-usuario.md` | `docs/specs/issue-autoclose/adrs/ADR-002-sem-chave-de-usuario.md` | git-add 2026-11-01 |
| `0022-verificacao-de-estado.md` | `docs/specs/issue-autoclose/adrs/ADR-003-verificacao-de-estado.md` | git-add 2026-11-01 |
| `0023-insercao-e-idempotencia.md` | `docs/specs/issue-autoclose/adrs/ADR-004-insercao-e-idempotencia.md` | git-add 2026-11-01 |
| `0024-momento-da-pergunta-e-modos.md` | `docs/specs/issue-autoclose/adrs/ADR-005-momento-da-pergunta-e-modos.md` | git-add 2026-11-01 |
| `0025-uso-do-scmprovider.md` | `docs/specs/issue-autoclose/adrs/ADR-006-uso-do-scmprovider.md` | git-add 2026-11-01 |
| `0026-ciclo-de-vida-do-registro.md` | `docs/specs/issue-autoclose/adrs/ADR-007-ciclo-de-vida-do-registro.md` | git-add 2026-11-01 |
| `0027-multiforge-issue-autoclose.md` | `docs/adr/0010-multiforge-issue-autoclose.md` | 2026-11-06 |
| `0028-per-provider-scm-settings.md` | `docs/plans/ADR-016-per-provider-scm-settings.md` | 2026-11-07 |
| `0029-action-unified-check-migration.md` | `docs/adr/0011-action-unified-check-migration.md` | 2026-11-09 |
| `0030-documentation-site-language-fallback.md` | `docs/adr/0017-documentation-site-language-fallback.md` | 2026-11-10 |
| `0031-dashboard-ascii-charts-and-tabbed-navigation.md` | `docs/adr/0018-dashboard-ascii-charts-and-tabbed-navigation.md` | 2026-11-10 |
| `0032-project-configuration-seed-segregation.md` | `docs/adr/0019-project-configuration-seed-segregation.md` | 2026-11-10 |
| `0033-per-repo-scm-provisioning-migration.md` | `docs/adr/0020-per-repo-scm-provisioning-migration.md` | 2026-11-10 |
| `0034-strict-boolean-update-check-migration.md` | `docs/adr/0021-strict-boolean-update-check-migration.md` | 2026-11-11 |
| `0035-map-reduce-per-provider-token-partitioning.md` | `docs/adr/0022-map-reduce-per-provider-token-partitioning.md` | 2026-11-11 |

Old→new number maps:
- Plans set: `ADR-001→0001`, `002-reviewer→0002`, `002-release→0003`, `003→0004`, `004→0005`, `005→0006`, `006→0007`, `007→0008`, `008→0009`, `009→0010`, `010→0011`, `011→0012`, `012→0013`, `013→0014`, `014→0015`, `015→0016`, `016→0028`.
- docs/adr set: `0008→0017`, `0009→0018`, `0010→0027`, `0011→0029`, `0014→0019`, `0017→0030`, `0018→0031`, `0019→0032`, `0020→0033`, `0021→0034`, `0022→0035`.
- Specs set: `ADR-001→0020` … `ADR-007→0026` (specN → 0019+N).
