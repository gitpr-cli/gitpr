## Completion Report — Architecture docs refresh (5 languages) and docs link guard

### What was done
- Brought `docs/ARCHITECTURE.md` and its 4 translations (`pt_br`, `pt_pt`, `es_es`, `fr_fr`) back in sync with the code: sub-issue linking (`--parent N|#N|URL`, cross-repo, opt-in switch, `--remove-from-projects`), 5-step wizard, new `gitpr seed` / `--seed` feature, full 11-skill list in §2 with `.gitpr.linter.yml` / `.gitpr.risk.yml` marked as non-skill config, i18n AST guard + 6 catalogs + untranslated technical terms in §15, per-field documentation links in §20, transfer fallback + sub-issue internals + invariants in §25, tree comments for `config_schema.py` / `issue_app.py`, restored verbatim `-b file:lines` in the translations.
- Corrected the companion docs in all 5 languages: `docs/mcp-integration.md` (18 tools / 19 resources), `docs/skill-template.md` (11 skills, mapping table, "eleven"), `docs/gitpr-issue-option.md` (`--parent TEXT` and opt-in switch). Updated `CLAUDE.md` to 18 tools with `run_check` and `publish_pull_request`.
- Closed the unclosed ```YAML fences in the 4 `docs/linter-regras-customizadas.*.md` translations (no fence left swallowing prose).
- Removed the now-stale `"skill-template"` entry from `_PARITY_EXCEPTIONS` in `tests/unit/test_docs_translation_parity.py` (translations now structurally match EN).
- Added `TestDocsRelativeLinks` to `tests/test_doc_links.py`: scans every top-level `docs/*.md` (EN + 4 variants) for relative markdown links, ignoring fenced code, inline code spans, external URLs and pure anchors.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| docs/ARCHITECTURE.md | docs | Sync sub-issues, wizard, seed, skills, i18n guard, config docs links, issue internals, tree comments |
| docs/ARCHITECTURE.pt_br.md | docs | Mirror of EN edits; restored verbatim `-b file:lines` |
| docs/ARCHITECTURE.pt_pt.md | docs | Mirror of EN edits; restored verbatim `-b file:lines` |
| docs/ARCHITECTURE.es_es.md | docs | Mirror of EN edits; restored verbatim `-b file:lines` |
| docs/ARCHITECTURE.fr_fr.md | docs | Mirror of EN edits; restored verbatim `-b file:lines` |
| docs/mcp-integration.md | docs | Added 5 tool rows and 2 resource rows (18 tools / 19 resources) |
| docs/mcp-integration.pt_br.md | docs | Same table additions in Portuguese |
| docs/mcp-integration.pt_pt.md | docs | Same table additions in Portuguese (PT-PT) |
| docs/mcp-integration.es_es.md | docs | Same table additions in Spanish |
| docs/mcp-integration.fr_fr.md | docs | Same table additions in French |
| docs/skill-template.md | docs | §1 lists 11 skills + linter catalogue note; §2 mapping table; §5 "eleven" |
| docs/skill-template.pt_br.md | docs | Same corrections in Portuguese |
| docs/skill-template.pt_pt.md | docs | Same corrections in Portuguese (PT-PT) |
| docs/skill-template.es_es.md | docs | Same corrections in Spanish |
| docs/skill-template.fr_fr.md | docs | Same corrections in French |
| docs/gitpr-issue-option.md | docs | `--parent TEXT` (number/#N/URL), opt-in switch, `--remove-from-projects` |
| docs/gitpr-issue-option.pt_br.md | docs | Same sub-issue block in Portuguese |
| docs/gitpr-issue-option.pt_pt.md | docs | Same sub-issue block in Portuguese (PT-PT) |
| docs/gitpr-issue-option.es_es.md | docs | Same sub-issue block in Spanish |
| docs/gitpr-issue-option.fr_fr.md | docs | Same sub-issue block in French |
| docs/linter-regras-customizadas.pt_br.md | fix | Closed 4 unclosed YAML fences |
| docs/linter-regras-customizadas.pt_pt.md | fix | Closed 3 unclosed YAML fences |
| docs/linter-regras-customizadas.es_es.md | fix | Closed 3 unclosed YAML fences |
| docs/linter-regras-customizadas.fr_fr.md | fix | Closed 3 unclosed YAML fences |
| CLAUDE.md | docs | `**Tools (16):**` → `**Tools (18):**`; added `run_check` and `publish_pull_request` rows |
| tests/unit/test_docs_translation_parity.py | test | Removed stale `skill-template` entry from `_PARITY_EXCEPTIONS` |
| tests/test_doc_links.py | test | Added `TestDocsRelativeLinks` (3 tests) scanning all top-level `docs/*.md` |
| docs/plans/develop_natan/20261226_architecture_docs_refresh_plansfacts.md | docs | Plan facts artifact |
| docs/survey/20261226_architecture_docs_refresh_surveyfacts.md | docs | Survey facts artifact |

### Impact
- **Functionality:** None — documentation and tests only.
- **Performance:** None.
- **Compatibility:** No API, CLI, config or catalog changes. Prior uncommitted i18n working-tree changes were left untouched.

### Next steps (if applicable)
- `docs/version-markers.md` still shows stale example values (`v0.0.39`, `1.5.0`).
- `docs/gitpr-issue-option.md` heading still says "Triple Context Engine" (4 engines exist — diff, history, blame, transfer); not touched to keep this change focused on the confirmed drift.
- Remaining `CLAUDE.md` sync notes (skills type list still names `linter.yml`; architecture tree omits newer modules) were deliberately left untouched per the "tools count only" decision.
- Verify: structural signature now identical across the 5 languages for ARCHITECTURE, mcp-integration, skill-template and gitpr-issue-option; docs parity suite passes; new link test passes.
