## Completion Report — Missing Module Docs (5 topics × 5 languages)

### What was done
- Created the 5 missing technical documentation topics from the v0.0.28 status report audit, each in 5 languages (25 files): `animated-spinner` (§11), `smart-cache` (§13), `secret-scanning` (§31), `sast-bridges` (§32) and `testing-and-ci` (§35) — all with identical structural signature across `.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md` and `.fr_fr.md`.
- Rewrote `docs/plans/develop_natan/20261227_missing_module_docs_plansfacts.md` with the corrected plan and the grill decisions (real suffixes, real test paths, ADR-0008/ADR-0017, `src/domain/policy/policy_types.py`, verified spinner word counts and signatures, correct dedup marker).
- Created `docs/survey/20261227_missing_module_docs_surveyfacts.md` with context, decisions and the discrepancy table (original plan × code/tests, with file paths and lines).
- Updated the indices: README ×5 (+5 bullets each), ARCHITECTURE ×5 (+5 bullets in Detailed Documentation), report `relatorio_estado_v0.0.28.md` (documentation lines in §11, §13, §31, §32, §35; §31 artefacts corrected to ADR-0008 + ADR-0017; §11 word count 264/263; §32 dedup description corrected).
- Added cross-links: `version-markers.*` ×5 (→ animated-spinner), `check-ci.*` ×5 (new §8 with secret-scanning and sast-bridges), `linter-regras-customizadas.*` ×5 (→ secret-scanning and sast-bridges) and corrected the stale "Known gaps in this version" section in EN and pt_br to match `src/security_ruleset.py`.
- No code or template changes were made.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| docs/animated-spinner.md | docs | New topic: animated braille spinner and thinking words (§11) |
| docs/animated-spinner.pt_br.md | docs | New topic translation (PT-BR) |
| docs/animated-spinner.pt_pt.md | docs | New topic translation (PT-PT) |
| docs/animated-spinner.es_es.md | docs | New topic translation (ES-ES) |
| docs/animated-spinner.fr_fr.md | docs | New topic translation (FR-FR) |
| docs/smart-cache.md | docs | New topic: local MD5 prompt cache (§13) |
| docs/smart-cache.pt_br.md | docs | New topic translation (PT-BR) |
| docs/smart-cache.pt_pt.md | docs | New topic translation (PT-PT) |
| docs/smart-cache.es_es.md | docs | New topic translation (ES-ES) |
| docs/smart-cache.fr_fr.md | docs | New topic translation (FR-FR) |
| docs/secret-scanning.md | docs | New topic: built-in secret scanning ruleset (§31) |
| docs/secret-scanning.pt_br.md | docs | New topic translation (PT-BR) |
| docs/secret-scanning.pt_pt.md | docs | New topic translation (PT-PT) |
| docs/secret-scanning.es_es.md | docs | New topic translation (ES-ES) |
| docs/secret-scanning.fr_fr.md | docs | New topic translation (FR-FR) |
| docs/sast-bridges.md | docs | New topic: opt-in SAST bridges — Semgrep, Gitleaks, Bandit (§32) |
| docs/sast-bridges.pt_br.md | docs | New topic translation (PT-BR) |
| docs/sast-bridges.pt_pt.md | docs | New topic translation (PT-PT) |
| docs/sast-bridges.es_es.md | docs | New topic translation (ES-ES) |
| docs/sast-bridges.fr_fr.md | docs | New topic translation (FR-FR) |
| docs/testing-and-ci.md | docs | New topic: test suite, conftest pins and CI workflows (§35) |
| docs/testing-and-ci.pt_br.md | docs | New topic translation (PT-BR) |
| docs/testing-and-ci.pt_pt.md | docs | New topic translation (PT-PT) |
| docs/testing-and-ci.es_es.md | docs | New topic translation (ES-ES) |
| docs/testing-and-ci.fr_fr.md | docs | New topic translation (FR-FR) |
| docs/plans/develop_natan/20261227_missing_module_docs_plansfacts.md | docs (rewrite) | Corrected plan with verified facts and grill decisions |
| docs/survey/20261227_missing_module_docs_surveyfacts.md | docs | Survey with discrepancy table and facts gathered |
| README.md | docs | 5 new doc bullets (secret-scanning, sast-bridges, testing-and-ci, animated-spinner, smart-cache) |
| README.pt_br.md | docs | Same 5 bullets translated, `?lang=pt_br` URLs |
| README.pt_pt.md | docs | Same 5 bullets translated, `?lang=pt_pt` URLs |
| README.es_es.md | docs | Same 5 bullets translated, `?lang=es` URLs |
| README.fr_fr.md | docs | Same 5 bullets translated, `?lang=fr` URLs |
| docs/ARCHITECTURE.md | docs | +5 bullets in Detailed Documentation |
| docs/ARCHITECTURE.pt_br.md | docs | +5 bullets (translated descriptions) |
| docs/ARCHITECTURE.pt_pt.md | docs | +5 bullets (translated descriptions) |
| docs/ARCHITECTURE.es_es.md | docs | +5 bullets (translated descriptions) |
| docs/ARCHITECTURE.fr_fr.md | docs | +5 bullets (translated descriptions) |
| docs/reports/relatorio_estado_v0.0.28.md | docs | Documentation lines in §11/§13/§31/§32/§35; ADR reference fix; fact corrections |
| docs/version-markers.md | docs | +1 link bullet to animated-spinner |
| docs/version-markers.pt_br.md | docs | +1 link bullet to animated-spinner.pt_br |
| docs/version-markers.pt_pt.md | docs | +1 link bullet to animated-spinner.pt_pt |
| docs/version-markers.es_es.md | docs | +1 link bullet to animated-spinner.es_es |
| docs/version-markers.fr_fr.md | docs | +1 link bullet to animated-spinner.fr_fr |
| docs/check-ci.md | docs | New §8 Related Documentation (secret-scanning, sast-bridges) |
| docs/check-ci.pt_br.md | docs | New §8 related section (translated) |
| docs/check-ci.pt_pt.md | docs | New §8 related section (translated) |
| docs/check-ci.es_es.md | docs | New §8 related section (translated) |
| docs/check-ci.fr_fr.md | docs | New §8 related section (translated) |
| docs/linter-regras-customizadas.md | docs | Rules table and coverage notes corrected to match `src/security_ruleset.py`; +2 related links |
| docs/linter-regras-customizadas.pt_br.md | docs | Same corrections in PT-BR; +2 related links |
| docs/linter-regras-customizadas.pt_pt.md | docs | +2 related links |
| docs/linter-regras-customizadas.es_es.md | docs | +2 related links |
| docs/linter-regras-customizadas.fr_fr.md | docs | +2 related links |

### Impact
- **Functionality:** None — documentation only; no source, template or test code touched.
- **Performance:** None.
- **Compatibility:** None — existing 5 parity exceptions keep diverging, `TestDocsRelativeLinks` still passes, all relative/doc links resolve.

### Next steps (if applicable)
- Review the working tree and commit the changes (not staged by this task).
- Optionally run `python -m pytest tests/test_i18n.py tests/unit/test_version_consistency.py -q` to confirm unaffected suites remain green.
