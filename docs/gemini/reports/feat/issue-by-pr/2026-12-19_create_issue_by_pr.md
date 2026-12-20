## Completion Report — Create Issue from Existing Pull Request (`gitpr -is --pr`)

### What was done
- Extended `PullRequestResult` in `src/infrastructure/scm/base.py` with optional `title: str = ""` and `description: str = ""` fields.
- Populated `title` and `description` in `github_provider.py` (along with `created_at`/`merged_at`/`closed_at` in `get_pull_request`), `gitlab_provider.py`, `bitbucket_provider.py`, and `azure_devops_provider.py`.
- Added `build_pr_issue_context(pr, pr_diff)` and `context_type="pr"` handling (including Map-Reduce support) in `src/issue_engine.py`.
- Created `src/ui/pr_picker_app.py` (`PrPickerApp`) listing the latest 30 pull requests (`state="all"`, newest-first) with local text and state filters.
- Added `record_in_registry: bool = True` to `IssueApp` in `src/ui/issue_app.py` so retroactive PR issues skip writing `.gitpr/conf/issue.yml` while preserving the full `TransferIssueScreen` issue transfer flow.
- Added `--pr` option (`type=int, is_flag=False, flag_value=0, default=None`) and `HELP_MAP["pr"]` entry in `src/main.py`, with early usage validations before ledger/seed checks (`--pr` requires `-is`, negative numbers rejected, mutually exclusive with `--history` and `--blame`), skipping `check_unstaged_files`, degrading gracefully when `supports_reviewable_diff` is false or `ScmNotSupportedError` is raised.
- Added unit tests in `tests/test_issue_by_pr.py`.
- Added **Retroactive PR issue** to `CONTEXT.md` and saved grill session artifacts in `docs/plans/feat/issue-by-pr/20261219_create_issue_by_pr_plansfacts.md` and `docs/survey/20261219_create_issue_by_pr_surveyfacts.md`.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| `src/infrastructure/scm/base.py` | feat | Added optional `title` and `description` fields to `PullRequestResult` |
| `src/infrastructure/scm/github_provider.py` | feat | Populated `title`, `description`, and dates in `get_pull_request` / `list_pull_requests` |
| `src/infrastructure/scm/gitlab_provider.py` | feat | Populated `title` and `description` in `_to_result` |
| `src/infrastructure/scm/bitbucket_provider.py` | feat | Populated `title` and `description` in `_to_result` |
| `src/infrastructure/scm/azure_devops_provider.py` | feat | Populated `title` and `description` in `_to_result` |
| `src/issue_engine.py` | feat | Added `build_pr_issue_context` and `context_type="pr"` with Map-Reduce |
| `src/ui/pr_picker_app.py` | feat | New Textual TUI picker for selecting a recent PR |
| `src/ui/issue_app.py` | feat | Added `record_in_registry` flag (keeps `TransferIssueScreen` intact) |
| `src/main.py` | feat | Added `--pr` option, early usage validations, PR issue flow, and `HELP_MAP` |
| `tests/test_issue_by_pr.py` | test | Unit tests covering providers, engine, picker TUI, issue transfer/registry skip, and CLI validations |
| `CONTEXT.md` | docs | Added **Retroactive PR issue** glossary term |
| `docs/plans/feat/issue-by-pr/20261219_create_issue_by_pr_plansfacts.md` | docs | Saved confirmed execution plan from `/grill-with-docs` |
| `docs/survey/20261219_create_issue_by_pr_surveyfacts.md` | docs | Saved session survey from `/grill-with-docs` |

### Impact
- **Functionality:** Users can run `gitpr -is --pr <number>` or `gitpr -is --pr` (TUI picker) to generate retroactive issues from existing PRs across supported forges, transfer them to another repository via `TransferIssueScreen`, without polluting `.gitpr/conf/issue.yml`.
- **Performance:** Picker displays up to 30 most recent PRs sorted newest-first; large PR diffs reuse Map-Reduce chunking.
- **Compatibility:** Fully backwards-compatible (`title`/`description` default to `""`, `record_in_registry` defaults to `True`).

### Next steps (if applicable)
- Add optional `limit` short-circuiting to `ScmProvider.list_pull_requests` pagination if very large repositories show slowness when opening the picker.
- Add i18n translation entries in `langs/*.json` for the new user-facing strings.
