## Completion Report — Consolidate all ADRs into `docs/adr/` with chronological renumbering

### What was done

- Moved all 35 Architecture Decision Records scattered across `docs/plans/ADR-*.md` (17), `docs/adr/*.md` (11) and `docs/specs/issue-autoclose/adrs/ADR-*.md` (7) into `docs/adr/` as a single chronological series `0001`–`0035`, named `NNNN-slug.md`.
- Ordering basis: in-file date (`**Data:**` / `Status: Accepted (date)`) when present, otherwise git first-add date; ties kept the previous relative order (per grill decision Q5).
- Removed the empty `docs/specs/issue-autoclose/adrs/` directory.
- Normalized every H1 heading to `# ADR-NNNN — <title>` (including `0019-canonical-package-version-ssot.md`, which had no number in its heading).
- Re-rooted and renumbered every relative link inside the 35 ADRs (plans siblings → `../plans/…`, `../src/…` → `../../src/…`, specs ADR links → sibling files, malformed `file:///docs/plans/…` links in `0032` fixed, ADR↔ADR prose mentions rewritten with the map of the target ADR's origin set).
- Rewrote all live references (`CLAUDE.md`, 5-language guides in `docs/`, `src/` docstrings/comments, `tests/`, `docs/plans/glossary-*.md` headers, `docs/specs/issue-autoclose/` docs, `.claude/memory/github-api-shared-module.md`) to the new numbering/paths. Each replacement was contextual with occurrence-count assertions (no blind bare-number replacement).
- Updated and renamed the 4 parity tests that hardcode ADR filenames/numbers, plus non-parity test docstrings referencing old ADR numbers.
- Saved grill artifacts: `docs/survey/20261221_consolidate_adrs_surveyfacts.md` and `docs/plans/develop_natan/20261221_consolidate_adrs_plansfacts.md`.
- Deliberately left untouched (per grill decisions Q4/Q7/Q8): `CHANGELOG.md`, `docs/reports/`, `docs/survey/` (except the new survey file), `docs/claude-code/{plans,reports}/`, `docs/gemini/`, `.gitpr/reports/`, dated `docs/plans/YYYYMMDD_*`, `docs/plans/develop_natan/*` (except the new plans-facts file), `docs/plans/{main,feat}/`, and `docs/prompts/relatorio_pendencias_proximos_passos_i18n.md` (point-in-time status report, not in the live/historical explicit lists — left as-is).
- Everything left in the working tree, uncommitted (no `git add`/`commit`/`push`).

### Final mapping (35 files, oldest → newest)

| New file (`docs/adr/`) | Old location |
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

Old→new number maps: **plans set** `001→0001 … 016→0028` (`002` split: reviewer-suggestion→`0002`, release-subcommand→`0003`); **docs/adr set** `0008→0017, 0009→0018, 0010→0027, 0011→0029, 0014→0019, 0017→0030, 0018→0031, 0019→0032, 0020→0033, 0021→0034, 0022→0035`; **specs set** `ADR-00N→0019+N` (`001→0020 … 007→0026`).

### Changed files

| File | Change type | Description |
|------|-------------|-------------|
| `docs/adr/0001…0035-*.md` (35 new) | docs (move) | Old ADR files from the 3 scattered locations; H1 normalized to `# ADR-NNNN — <title>`, internal/cross-ADR links re-rooted and renumbered |
| `docs/plans/ADR-*.md` (17), `docs/adr/0008…0022-*.md` (11), `docs/specs/issue-autoclose/adrs/ADR-*.md` (7) | docs (delete) | Old locations removed (filesystem move, unstaged) |
| `docs/specs/issue-autoclose/adrs/` | docs (delete) | Empty directory removed |
| `CLAUDE.md` | docs | ADR numbers/paths updated (`ADR-0005`, `ADR-0007`, `ADR-0016`, `ADR-0028`, `docs/adr/0001-…`, `docs/adr/0009-…`) |
| `docs/ARCHITECTURE.md` | docs | ADR-015 link → ADR-0016 / `adr/0016-…` |
| `docs/auto-update{,.pt_br,.pt_pt,.es_es,.fr_fr}.md` | docs | ADR-0021 → ADR-0034 and new filename |
| `docs/baseline-suppressions{,…}.md` | docs | ADR-012 path → `docs/adr/0013-baseline-suppressions.md` |
| `docs/issue-autoclose{,…}.md` | docs | ADR-015→0016, ADR-007→0026, ADR-003→0022, spec ADR-001 path → `docs/adr/0020`, `ADR-007` → `docs/adr/0026` |
| `docs/map-reduce-diff{,…}.md` | docs | ADR-0022 → ADR-0035 link |
| `docs/pull-request-publication{,…}.md` | docs | ADR-015 link → ADR-0016 / `adr/0016-…` |
| `docs/scm-multiforge{,…}.md` | docs | ADR-0020→0033, ADR-016→0028, ADR-0009→0018, ADR-001→0001 links |
| `docs/suggested-reviewers{,…}.md` | docs | ADR-002 → ADR-0002 link |
| `docs/tutorial/install-from-source{,…}.md` | docs | ADR-0021 → ADR-0034 and new relative path |
| `docs/plans/glossary-*.md` (13 files) | docs | Header/body ADR links renumbered to the new series (incl. `glossary-review-pr.md` note about the historical duplicate `ADR-002`) |
| `docs/specs/issue-autoclose/{README,00-SPEC,entrevista,PROMPT-CLAUDE-CODE}.md` | docs | Spec-local ADR numbers → `0020`–`0026`; `adrs/` path → `docs/adr/0020..0026` |
| `src/main.py` | docs/comments | ADR mentions in comments/docstrings updated to new numbers |
| `src/config.py`, `src/config_schema.py`, `src/core.py`, `src/mcp_server.py`, `src/tui_issue.py`, `src/ui/config_app.py`, `src/scm_settings.py`, `src/project_config.py` | docs/comments | `ADR-016` → `ADR-0028`, `ADR-015` → `ADR-0016` |
| `src/ledger.py`, `src/changelog_builder.py`, `src/security_ruleset.py`, `src/application/use_cases/run_check.py`, `src/review/diff_source.py` | docs/comments | ADR number/path references updated (0009, 0004, 0008, 0014, 0006) |
| `src/domain/baseline/{__init__,baseline_types}.py`, `src/domain/policy/{__init__,policy_manifest,policy_types}.py` | docs/comments | ADR paths/numbers updated (0013, 0012, 0008) |
| `src/infrastructure/scm/{base,azure_devops_provider,bitbucket_provider}.py` | docs/comments | ADR numbers updated (0001, 0022, 0018) |
| `src/issue_autoclose/{insert_close_line,issue_registry,register_created_issue,resolve_close_issue}.py` | docs/comments | Spec ADR numbers updated (0020, 0022, 0023, 0024, 0026, 0027, 0016) |
| `tests/unit/test_auto_update_docs_parity.py` | test | Hardcoded ADR filename/assertions → `0034-…`/`0019-…`; function renamed `test_adr_0034_exists_and_references_docs_and_updater` |
| `tests/unit/test_check_ci_docs_parity.py` | test | Path `docs/adr/0029-…`; function renamed `test_action_yml_and_adr_0029_reference_migration_guide` |
| `tests/unit/test_project_config_seed_docs.py` | test | Path `docs/adr/0032-…`; function renamed `test_adr_0032_exists_and_references_docs` |
| `tests/unit/test_scm_multiforge_docs_parity.py` | test | Path `docs/adr/0033-…`, assertion `"ADR-0028" in content`; function renamed `test_adr_0033_exists_and_references_docs_and_adr_0028` |
| `tests/issue_autoclose/test_*.py` (4) | test | Docstrings: spec ADR numbers → 0023/0027 |
| `tests/scm/test_{azure_devops_provider,bitbucket_provider,contract,factory,init_wizard,scm_settings}.py` | test | Docstrings: ADR-001→0001, ADR-003→0022, ADR-016→0028 |
| `tests/test_{config_app,config_schema,tui_issue_token}.py` | test | Docstrings: ADR-016→0028 |
| `.claude/memory/github-api-shared-module.md` | docs | `source:` path → `docs/adr/0001-scm-abstraction.md` |
| `docs/survey/20261221_consolidate_adrs_surveyfacts.md` | docs (new) | Grill survey (inventory, dates, collision map, reference map, Q1–Q8) |
| `docs/plans/develop_natan/20261221_consolidate_adrs_plansfacts.md` | docs (new) | Approved execution plan |

### Verification

- `ls docs/adr | wc -l` → **35** (`0001`…`0035`, contiguous); `docs/plans/ADR-*` no longer exists; `docs/specs/issue-autoclose/adrs/` removed.
- Old-path grep on live surfaces: zero hits in source/docs/tests (only generated `build/lib/...` copies, stale artifacts not touched).
- Markdown link check over `docs/adr/*.md`, updated guides, glossaries and spec docs: 930 links checked, 0 label mismatches, 0 broken ADR links. The 71 pre-existing broken links are unrelated regex-example/doc-template links and pre-existing broken links in plan-origin glossaries (left untouched).
- `python -c "import src.main"` → OK.
- `python -m pytest tests/ -q` (full suite, 3497 tests: 3492 passed, 3 skipped, 2 failed): the 2 failures are **pre-existing and unrelated** to this task — verified that no changed line calls `__()` and no file under `langs/` or `tests/test_i18n.py` was touched:
  - `tests/test_i18n.py::TestNoMissingKeys::test_no_missing_keys` (37 keys missing in `pt_br.json`, e.g. the cross-repo issue transfer keys)
  - `tests/test_i18n.py::TestNoMissingKeys::test_no_orphan_keys` (1 orphan key in `pt_br.json`: the old issue tool description)
- Deselected known pre-existing failure: `tests/test_config_schema.py::TestProjectSection::test_every_other_field_stays_in_the_env_store` (`'project' != 'env'`; the only change in `tests/test_config_schema.py` and `src/config_schema.py` is an ADR comment/docstring number).
- All parity suites (`test_scm_multiforge_docs_parity`, `test_auto_update_docs_parity`, `test_check_ci_docs_parity`, `test_project_config_seed_docs`, `test_docs_translation_parity`, `test_version_consistency`) pass (22 passed).

### Impact

- **Functionality:** No runtime behavior change — docs, comments and docstrings only; parity tests updated to the new numbering.
- **Performance:** None.
- **Compatibility:** ADR numbering changed across three previously colliding sets (`ADR-001`–`007` plans vs specs; `ADR-008`–`011`, `014` plans vs `docs/adr/`). All live references updated; historical records keep the original numbers by design, so a reader must consult the mapping above to correlate old ADR numbers in historical reports/changelogs with the new series.

### Next steps (if applicable)

- Consider fixing the pre-existing `test_every_other_field_stays_in_the_env_store` failure (the `GITPR_SCM_PROJECT` / `project` field is stored in `STORE_PROJECT`, which the test's `not field.key.startswith("PROJECT_")` filter does not exclude).
- Optional: `docs/prompts/relatorio_pendencias_proximos_passos_i18n.md` still cites old ADR numbers (left untouched as a point-in-time status report).
- Note: `GEMINI.md` and `src/updater.py` show a version bump to `1.10.0` and `CLAUDE.md` has the matching "Current version" line change in the working tree — not part of this task (parallel release work), left as-is.
