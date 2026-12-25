# Survey facts — Cross-repo parent issue URL in the sub-issue form (skip transfer modal)

- Branch: `develop_natan`
- Date: 2026-12-25
- Request: when the sub-issue option is enabled and the Parent Issue field is shown, allow pasting the link of an issue in another repository so the new issue becomes a sub-issue of a transferred parent; in that case do not show the modal to transfer the newly created sub-issue; update the sub-issue documentation with the configuration and this transfer-with-link option.

## Facts gathered before the change

- `IssueApp` (`src/ui/issue_app.py`) accepted only an integer (or `#N`) in `#parent_issue`; `--parent` in `src/main.py` was `type=int` and passed into `IssueApp(parent_issue=parent)` at two call sites.
- `GitHubProvider.add_sub_issue` resolved both parent and child node IDs in the same `repo` (`_resolve_issue_node_id(repo, number)`), then ran the `addSubIssue` GraphQL mutation. Only GitHub implements `add_sub_issue`; other providers raise `ScmNotSupportedError`.
- `IssueApp.action_create_issue` pushed `TransferIssueScreen` after creating the issue when `resolve_issue_transfer_enabled()` and `list_transferable_repos()` returned repositories; `_on_transfer_choice` transfers and then calls `_finalize_created_issue`, which runs `_link_sub_issue_if_requested`.
- No issue-URL parser existed in `src`; `parse_repo_ref` only handles remotes and GitHub's requires a two-segment `owner/repo` path (github.com).
- `docs/sub-issues*.md` already had the §3 Configuration (`gitpr config`) section and §5 bullet saying the parent must exist in the same repository; `docs/issue-tui-help*.md` §4.1 described only numbers; `README*.md` bullet described `--parent <N>`.
- Tests pinning structure: `tests/unit/test_docs_translation_parity.py` requires matching heading/table/bullet/fence structure across the 5 languages (sub-issues, issue-tui-help are not exceptions).

## Decisions (grill round)

- Formats: number, `#N`, GitHub issue URL; other-forge/unparseable URLs are invalid parents.
- CLI: `--parent` accepts number or URL.
- Modal skip: any valid cross-repo parent suppresses the transfer modal, even if the link fails; same-repo parent keeps the modal.
- Docs: sub-issues + issue-tui-help §4.1 + README bullet, 5 languages.

## Facts reported after implementation

- `parse_issue_url` added in `github_provider.py` and exported from `src.infrastructure.scm`.
- `ScmProvider.add_sub_issue`/`GitHubProvider.add_sub_issue` gained optional `parent_repo` (default same repo).
- `IssueApp` parses number/URL, normalizes same-repo URLs, tracks `_pending_parent_repo`, skips `TransferIssueScreen` for cross-repo parents, and formats link messages as `#N` or `owner/repo#N`.
- `--parent` is `type=str`; CLI help and `HELP_MAP["parent"]` mention number or URL including another repository.
- i18n: 6 `langs/*.json` updated and synced (1866 active keys), `tests/test_i18n.py` 22 passed.
- Docs updated in 5 languages with structural parity tests green.
- New tests in `tests/scm/test_github_subissues.py`: 34 passed; regression suites 445 passed/2 skipped and 226 passed.
- No git staging/commit/push performed (working tree only).
