## Completion Report — Cross-repository parent issue link in the sub-issue form (skip transfer modal) + docs

### What was done
- Added `parse_issue_url()` in `src/infrastructure/scm/github_provider.py` (exported from `src/infrastructure/scm/__init__.py`) that parses GitHub issue web URLs (`https://github.com/owner/repo/issues/N`, `www.`, query/fragment/trailing slash ignored) into `(RepoRef, number)`; non-GitHub or malformed URLs return `None`.
- Extended `ScmProvider.add_sub_issue` and `GitHubProvider.add_sub_issue` with optional `parent_repo: RepoRef | None = None`; the parent node ID is resolved in `parent_repo or repo` and the child in `repo`, using the existing GraphQL `addSubIssue` mutation. Non-GitHub providers still raise `ScmNotSupportedError`.
- `IssueApp` (`src/ui/issue_app.py`): `parent_issue` now accepts `int | str | None`; the field prefill keeps the raw value; `_parse_parent_value` accepts a number, `#N` or GitHub issue URL; a URL pointing at the current repository is normalized to the same-repo flow (`_normalize_parent_repo`); `_pending_parent_repo` carries the cross-repo parent. When a valid cross-repo parent is given, `TransferIssueScreen` is not pushed (even if the link call fails); same-repo parents keep the modal. Cross-repo links call `add_sub_issue(..., parent_repo=...)` and messages render the parent as `owner/repo#N` (same-repo stays `#N`). The invalid-parent warning now mentions "number or URL".
- `src/main.py`: `--parent` changed to `type=str` with updated help text and contextual help (`HELP_MAP["parent"]`) describing number or GitHub issue URL, including another repository.
- i18n: updated all 6 `langs/*.json` (placeholder, link success/failure messages with `{parent_ref}`, invalid-parent warning, CLI help and HELP_MAP description) and synced with `tests/sync_i18n.py` (1866 active keys).
- Docs (5 languages each): `docs/sub-issues*.md` (§1 `--parent TEXT`, new cross-repo CLI example, §4 TUI workflow updated for URL and skipped transfer prompt, §5 bullets for parent in another repository and invalid URL), `docs/issue-tui-help*.md` §4.1 (URL accepted, transfer prompt skipped), `README*.md` sub-issues bullet (`--parent <N|URL>`, cross-repo skips transfer prompt).
- Tests in `tests/scm/test_github_subissues.py`: `TestParseIssueUrl`, provider cross-repo lookup test, `TestIssueAppCrossRepoParent` (link + skip modal, skip modal even when linking fails, same-repo URL keeps modal, invalid URL warning, invalid URL keeps modal, `--parent <url>` prefill/link), CLI URL acceptance and contextual help with URL.
- Verified: `tests/scm/test_github_subissues.py` → 34 passed; `tests/scm tests/test_i18n.py tests/test_doc_links.py tests/unit/test_docs_translation_parity.py tests/unit/test_project_config_seed_docs.py` → 445 passed, 2 skipped; `tests/test_issue_by_pr.py tests/test_transfer_issue.py tests/test_subissue_config.py tests/test_config_schema.py tests/issue_autoclose tests/test_tui_issue_token.py tests/test_issue_engine.py` → 226 passed; `python run.py -h --parent 123` shows the updated help; `git diff --check` only shows the pre-existing LF→CRLF warnings on `docs/sub-issues*.md`.
- No `git add`, `git commit` or `git push` was run (CLAUDE.md rule); all changes remain unstaged in the working tree.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| src/infrastructure/scm/github_provider.py | feat | Added `parse_issue_url()` and optional `parent_repo` in `add_sub_issue` |
| src/infrastructure/scm/base.py | feat | `add_sub_issue` signature/docstring gained optional `parent_repo` |
| src/infrastructure/scm/__init__.py | feat | Exported `parse_issue_url` |
| src/ui/issue_app.py | feat | Parent number/URL parsing, cross-repo tracking, skipped transfer modal, cross-repo link call and `{parent_ref}` messages |
| src/main.py | feat | `--parent` accepts number or URL (`type=str`), updated CLI help and contextual help |
| langs/*.json (6 files) | chore | Updated placeholder, link messages, invalid-parent warning and help translations |
| docs/sub-issues*.md (5 files) | docs | Documented URL support, cross-repo parent behavior, skipped transfer prompt and invalid URL handling |
| docs/issue-tui-help*.md (5 files) | docs | §4.1 mentions parent URL from another repository and skipped transfer prompt |
| README*.md (5 files) | docs | Sub-issues bullet updated for `--parent` accepting a number or URL and cross-repo behavior |
| tests/scm/test_github_subissues.py | test | Parser, provider and IssueApp/CLI cross-repo parent tests |

### Impact
- **Functionality:** the Parent Issue field and `gitpr -is --parent` accept a GitHub issue URL from another repository, linking the created issue as a native sub-issue of that parent; the issue transfer modal is skipped for cross-repo parents so the issue stays in the current repository. Plain numbers and same-repo URLs keep the previous behavior, including the transfer prompt.
- **Performance:** no relevant impact; URL parsing is a single regex match.
- **Compatibility:** `--parent` changes from integer to text (numbers still work); `add_sub_issue` gains an optional keyword parameter so existing callers/tests are unaffected; new/changed UI strings are translated in the 6 language files.

### Next steps (if applicable)
- Review the unstaged changes in the working tree and commit them from the repository root.
- Optionally validate a real cross-repo sub-issue link against GitHub (`addSubIssue` across repositories).
