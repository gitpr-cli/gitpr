# Plan facts — Cross-repo parent issue URL in the sub-issue form (skip transfer modal)

- Branch: `develop_natan`
- Date: 2026-12-25
- Task: allow the sub-issue **Parent Issue #** field (and CLI `--parent`) to take a GitHub issue URL from another repository, link the created issue as a sub-issue of that parent, skip the `TransferIssueScreen` modal in that case, and update the sub-issue docs.

## Confirmed decisions

1. Accepted formats: plain number, `#N`, or GitHub issue web URL `https://github.com/owner/repo/issues/N` (optionally `www.`, query/fragment/trailing slash ignored). URLs from other forges or unparseable text fall into the existing invalid-parent warning. Native linking stays GitHub-only.
2. CLI `--parent` changed from `type=int` to `type=str`, accepting number or URL; both `IssueApp(..., parent_issue=parent)` call sites unchanged.
3. Transfer modal is skipped whenever a valid parent in another repository is given — even if the link call later fails (warning appended). Same-repo parent (number, `#N`, or same-repo URL) keeps the normal transfer prompt.
4. Docs scope: `docs/sub-issues*.md`, `docs/issue-tui-help*.md` §4.1 and `README*.md` sub-issues bullet, in all 5 languages.

## Implementation

- `src/infrastructure/scm/github_provider.py`: added `parse_issue_url(url) -> tuple[RepoRef, int] | None` with `_ISSUE_URL_RE`; `add_sub_issue(..., parent_repo: RepoRef | None = None)` resolves the parent node in `parent_repo or repo` and the child in `repo`.
- `src/infrastructure/scm/base.py`: `ScmProvider.add_sub_issue` signature gains `parent_repo: RepoRef | None = None`; other forges keep raising `ScmNotSupportedError`.
- `src/infrastructure/scm/__init__.py`: export `parse_issue_url`.
- `src/ui/issue_app.py`: `parent_issue: int | str | None`; `_parent_prefill`; `_parse_parent_value` (int / `#N` / URL); `_normalize_parent_repo` (same-repo URL → same-repo flow); `_pending_parent_repo`; `cross_repo_parent` guard around the `TransferIssueScreen` block; same-repo `add_sub_issue` call unchanged, cross-repo passes `parent_repo=`; messages use `{parent_ref}` (`#N` or `owner/repo#N`).
- `src/main.py`: `--parent` `type=str` with updated help and `HELP_MAP["parent"]` description.
- `langs/*.json` (6 files): updated placeholder/help/warning keys, synced with `tests/sync_i18n.py` (1866 active keys).
- Docs (5 languages each): `docs/sub-issues*.md` (options table `--parent TEXT`, new cross-repo example, TUI workflow steps 2–4, behavior bullets for another-repository parent and invalid URL), `docs/issue-tui-help*.md` §4.1, `README*.md` sub-issues bullet.
- Tests (`tests/scm/test_github_subissues.py`): `TestParseIssueUrl`, provider cross-repo lookup test, `TestIssueAppCrossRepoParent` (link + skip modal, skip modal even on link failure, same-repo URL keeps modal, invalid URL warning + modal still offered, `--parent <url>` prefill/link), CLI URL acceptance and contextual help tests.

## Verification

- `tests/scm/test_github_subissues.py` → 34 passed.
- `tests/scm tests/test_i18n.py tests/test_doc_links.py tests/unit/test_docs_translation_parity.py tests/unit/test_project_config_seed_docs.py` → 445 passed, 2 skipped.
- `tests/test_issue_by_pr.py tests/test_transfer_issue.py tests/test_subissue_config.py tests/test_config_schema.py tests/issue_autoclose tests/test_tui_issue_token.py tests/test_issue_engine.py` → 226 passed.
- `python run.py -h --parent 123` shows updated help; `git diff --check` shows only pre-existing LF→CRLF warnings on `docs/sub-issues*.md`.
- No `git add`/`commit`/`push` performed.
