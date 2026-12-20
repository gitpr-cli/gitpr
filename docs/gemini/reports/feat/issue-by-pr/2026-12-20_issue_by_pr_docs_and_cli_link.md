## Completion Report — Issue-by-PR Documentation & CLI Learn-More Link

### What was done
- Created `docs/issue-by-pr.md` and its 4 localized mirrors (`.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`) with identical structural parity (`headings`, `table_rows`, `bullets`, `fences`).
- Included canonical website URLs (`https://gitpr.natanfiuza.dev.br/docs/issue-by-pr`) following the `src/doc_links.py` `?lang=` contract (omitted for EN, `?lang=pt_br`, `?lang=pt_pt`, `?lang=es`, `?lang=fr`).
- Added optional `learn_more_doc: str | None = None` to `IssueApp` in `src/ui/issue_app.py`, reusing the existing `__('Learn more:')` i18n key and `get_doc_url(...)` to print `📖 Learn more: {doc_url}` when an issue is created in `--pr` mode.
- Updated `src/main.py` to pass `learn_more_doc="issue-by-pr.md"` in the `--pr` `IssueApp(...)` call and pointed `HELP_MAP["pr"]` to `get_doc_url("issue-by-pr.md")`.
- Added website links to `README.md`, `README.pt_br.md`, `README.pt_pt.md`, `README.es_es.md`, and `README.fr_fr.md`.
- Added cross-references to `issue-by-pr` in all 5 language variants of `docs/gitpr-issue-option*.md` and `docs/issue-tui-help*.md` preserving exact structural parity.
- Extended `test_issue_app_skip_registry_but_keeps_transfer_flow` in `tests/test_issue_by_pr.py` to assert the `issue-by-pr` documentation URL is emitted in `final_message`.
- Saved `/grill-with-docs` session artifacts in `docs/plans/feat/issue-by-pr/20261220_issue_by_pr_docs_plansfacts.md` and `docs/survey/20261220_issue_by_pr_docs_surveyfacts.md`.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| `docs/issue-by-pr.md` | docs | Canonical English documentation for `gitpr -is --pr` |
| `docs/issue-by-pr.pt_br.md` | docs | PT-BR translation matching English structure |
| `docs/issue-by-pr.pt_pt.md` | docs | PT-PT translation matching English structure |
| `docs/issue-by-pr.es_es.md` | docs | ES-ES translation matching English structure |
| `docs/issue-by-pr.fr_fr.md` | docs | FR-FR translation matching English structure |
| `docs/gitpr-issue-option*.md` (5 files) | docs | Added `gitpr -is --pr` subsection with cross-reference and site URL |
| `docs/issue-tui-help*.md` (5 files) | docs | Added blockquote cross-reference to `issue-by-pr` and site URL |
| `README.md`, `README.pt_br.md`, `README.pt_pt.md`, `README.es_es.md`, `README.fr_fr.md` | docs | Added `issue-by-pr` link with valid `?lang=` query param |
| `src/ui/issue_app.py` | feat | Added optional `learn_more_doc` to print `📖 Learn more: {doc_url}` on issue creation |
| `src/main.py` | feat | Passed `learn_more_doc="issue-by-pr.md"` for `--pr` mode and updated `HELP_MAP["pr"]` URL |
| `tests/test_issue_by_pr.py` | test | Asserted `https://gitpr.natanfiuza.dev.br/docs/issue-by-pr` appears in `final_message` |
| `docs/plans/feat/issue-by-pr/20261220_issue_by_pr_docs_plansfacts.md` | docs | `/grill-with-docs` execution plan artifact |
| `docs/survey/20261220_issue_by_pr_docs_surveyfacts.md` | docs | `/grill-with-docs` survey artifact |

### Verification
- `python -m pytest tests/test_issue_by_pr.py tests/test_doc_links.py tests/unit/test_docs_translation_parity.py tests/test_i18n.py -v`
  - `tests/test_issue_by_pr.py`: 7/7 passed
  - `tests/test_doc_links.py`: 11/11 passed
  - `tests/unit/test_docs_translation_parity.py`: 3/3 passed
  - `tests/test_i18n.py`: 20/22 passed; 2 pre-existing failures from commits `a68aa7d` and `86af6ed` (37 missing `__()` keys and 1 orphan key in `langs/*.json`). Zero new keys were introduced by this task.

### Impact
- **Functionality:** Users creating an issue via `gitpr -is --pr` now see a localized `📖 Learn more: <url>` link pointing to the GitPR documentation website, and `gitpr -h --pr` points to `issue-by-pr`.
- **Performance:** None.
- **Compatibility:** Backwards compatible (`learn_more_doc` defaults to `None`).

### Next steps (if applicable)
- Run `python tests/sync_i18n.py` and translate the 37 pre-existing `__()` keys from `feat/transfer-issue` and `feat/issue-by-pr` (plus remove the 1 orphan key) in all 6 `langs/*.json` files so `tests/test_i18n.py` returns 100% green.
