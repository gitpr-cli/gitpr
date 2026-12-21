# Plan — Consolidate all ADRs into `docs/adr/` with chronological renumbering

- **Date:** 2026-12-21
- **Branch:** develop_natan

## Context

35 ADRs are scattered across `docs/plans/` (17, `ADR-001`–`016` with a duplicate `002`), `docs/adr/` (11, `0008`–`0022` with gaps, `0014` with no number in its heading) and `docs/specs/issue-autoclose/adrs/` (7, spec-local `001`–`007`). Numbers collide across the sets. Goal: one `docs/adr/` directory with a single `NNNN-slug.md` series 0001→0035 ordered oldest → newest, with live references rewritten.

## Settled decisions (grill)

| # | Decision |
|---|---|
| Q1 | All 35 ADRs in a single chronological series under `docs/adr/`. |
| Q2 | Filename `NNNN-slug.md`. |
| Q3 | Normalize every H1 to `# ADR-NNNN — <title>` (including `0019-canonical…`). |
| Q4 | Rewrite references on live surfaces only; leave point-in-time records untouched (`CHANGELOG.md`, `docs/reports/`, `docs/survey/`, `docs/claude-code/`, `docs/gemini/`, `.gitpr/`, dated `docs/plans/YYYYMMDD_*`). |
| Q5 | Date basis: in-file date when present, else git first-add date; ties keep current relative order. |
| Q6 | No index file. |
| Q7 | Update `docs/specs/issue-autoclose/{README,00-SPEC,entrevista,PROMPT-CLAUDE-CODE}.md` to the moved ADRs; drop `adrs/` reference. |
| Q8 | Dated `docs/plans/YYYYMMDD_*` files untouched. |

## Final mapping (oldest → newest)

| New (`docs/adr/`) | Old |
|---|---|
| `0001-scm-abstraction.md` | `docs/plans/ADR-001-scm-abstraction.md` |
| `0002-reviewer-suggestion.md` | `docs/plans/ADR-002-reviewer-suggestion.md` |
| `0003-gitpr-release-subcommand.md` | `docs/plans/ADR-002-gitpr-release-subcommand.md` |
| `0004-gitpr-release-flat-modules.md` | `docs/plans/ADR-003-gitpr-release-flat-modules.md` |
| `0005-fix-subcommand-package.md` | `docs/plans/ADR-004-fix-subcommand-package.md` |
| `0006-review-pr-subcommand.md` | `docs/plans/ADR-005-review-pr-subcommand.md` |
| `0007-split-apply-safety.md` | `docs/plans/ADR-006-split-apply-safety.md` |
| `0008-secret-ruleset-location-and-severity.md` | `docs/plans/ADR-007-secret-ruleset-location-and-severity.md` |
| `0009-metrics-ledger.md` | `docs/plans/ADR-008-metrics-ledger.md` |
| `0010-mentor-domain-package.md` | `docs/plans/ADR-009-mentor-domain-package.md` |
| `0011-risk-scoring-domain-structure.md` | `docs/plans/ADR-010-risk-scoring-domain-structure.md` |
| `0012-policy-packs.md` | `docs/plans/ADR-011-policy-packs.md` |
| `0013-baseline-suppressions.md` | `docs/plans/ADR-012-baseline-suppressions.md` |
| `0014-check-ci-command.md` | `docs/plans/ADR-013-check-ci-command.md` |
| `0015-editor-extension-thin-client.md` | `docs/plans/ADR-014-editor-extension-thin-client.md` |
| `0016-project-local-pr-base.md` | `docs/plans/ADR-015-project-local-pr-base.md` |
| `0017-secret-ruleset-coverage-extension.md` | `docs/adr/0008-secret-ruleset-coverage-extension.md` |
| `0018-reviewer-attach-returns-read-back.md` | `docs/adr/0009-reviewer-attach-returns-read-back.md` |
| `0019-canonical-package-version-ssot.md` | `docs/adr/0014-canonical-package-version-ssot.md` |
| `0020-local-formato-registro.md` | `docs/specs/issue-autoclose/adrs/ADR-001-local-formato-registro.md` |
| `0021-sem-chave-de-usuario.md` | `docs/specs/issue-autoclose/adrs/ADR-002-sem-chave-de-usuario.md` |
| `0022-verificacao-de-estado.md` | `docs/specs/issue-autoclose/adrs/ADR-003-verificacao-de-estado.md` |
| `0023-insercao-e-idempotencia.md` | `docs/specs/issue-autoclose/adrs/ADR-004-insercao-e-idempotencia.md` |
| `0024-momento-da-pergunta-e-modos.md` | `docs/specs/issue-autoclose/adrs/ADR-005-momento-da-pergunta-e-modos.md` |
| `0025-uso-do-scmprovider.md` | `docs/specs/issue-autoclose/adrs/ADR-006-uso-do-scmprovider.md` |
| `0026-ciclo-de-vida-do-registro.md` | `docs/specs/issue-autoclose/adrs/ADR-007-ciclo-de-vida-do-registro.md` |
| `0027-multiforge-issue-autoclose.md` | `docs/adr/0010-multiforge-issue-autoclose.md` |
| `0028-per-provider-scm-settings.md` | `docs/plans/ADR-016-per-provider-scm-settings.md` |
| `0029-action-unified-check-migration.md` | `docs/adr/0011-action-unified-check-migration.md` |
| `0030-documentation-site-language-fallback.md` | `docs/adr/0017-documentation-site-language-fallback.md` |
| `0031-dashboard-ascii-charts-and-tabbed-navigation.md` | `docs/adr/0018-dashboard-ascii-charts-and-tabbed-navigation.md` |
| `0032-project-configuration-seed-segregation.md` | `docs/adr/0019-project-configuration-seed-segregation.md` |
| `0033-per-repo-scm-provisioning-migration.md` | `docs/adr/0020-per-repo-scm-provisioning-migration.md` |
| `0034-strict-boolean-update-check-migration.md` | `docs/adr/0021-strict-boolean-update-check-migration.md` |
| `0035-map-reduce-per-provider-token-partitioning.md` | `docs/adr/0022-map-reduce-per-provider-token-partitioning.md` |

## Old→new number maps

- Plans set: `ADR-001→0001`, `002-reviewer→0002`, `002-release→0003`, `003→0004`, `004→0005`, `005→0006`, `006→0007`, `007→0008`, `008→0009`, `009→0010`, `010→0011`, `011→0012`, `012→0013`, `013→0014`, `014→0015`, `015→0016`, `016→0028`.
- docs/adr set: `0008→0017`, `0009→0018`, `0010→0027`, `0011→0029`, `0014→0019`, `0017→0030`, `0018→0031`, `0019→0032`, `0020→0033`, `0021→0034`, `0022→0035`.
- Specs set: `ADR-001→0020` … `ADR-007→0026` (`specN → 0019+N`).

## Execution steps

1. Save survey/plan artifacts (this file + `docs/survey/20261221_consolidate_adrs_surveyfacts.md`).
2. Move/rename all 35 files into `docs/adr/` with plain filesystem moves (no `git mv`/`git add`/commit). Remove the empty `docs/specs/issue-autoclose/adrs/` folder.
3. Normalize H1 headings to `# ADR-NNNN — <title>` in all 35.
4. Fix relative links inside the 35 ADRs for the new location: `glossary-*.md` / dated files → `../plans/…`; `../src/…` → `../../src/…`; `../../../src/…` → `../../src/…`; `../plans/ADR-…`, `../adr/…`, sibling `ADR-…` / old `NNNN-…` → sibling `NEW-NNNN-slug.md`; `file:///docs/plans/…` malformed links → `0016-…`/`0028-…`; prose ADR numbers updated per target set.
5. Rewrite live-surface references (CLAUDE.md, 5-language guides in docs/, src/, tests/, glossary headers, spec docs). Never blind-replace bare numbers; resolve target set by context. Historical records untouched.
6. Update parity tests (`tests/unit/test_scm_multiforge_docs_parity.py`, `test_auto_update_docs_parity.py`, `test_check_ci_docs_parity.py`, `test_project_config_seed_docs.py`) plus test docstrings.
7. Verify: 35 sequential files `0001`–`0035`; old paths gone from live surfaces; relative link check passes; `python -m pytest tests/ -v` green; `python -c "import src.main"`.
8. Write completion report at `docs/claude-code/reports/develop_natan/2026-12-21_consolidate_adrs.md`. Leave changes uncommitted.
