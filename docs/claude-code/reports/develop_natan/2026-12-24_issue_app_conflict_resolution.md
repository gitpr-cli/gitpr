## Completion Report — Resolve merge conflict in src/ui/issue_app.py (origin/main into develop_natan)

### What was done
- Resolved the merge conflict in `src/ui/issue_app.py` inside `_link_sub_issue_if_requested` (merge of `origin/main` `d8be393` / PR #351 "wait for GitHub Projects automation before cleaning up sub-issue" into `develop_natan` `e765050` "paginate board removal and decouple sub-issue cleanup").
- Kept both behaviours:
  - **HEAD (`e765050`)**: sub-issue linking and Project board cleanup stay decoupled — each has its own `try/except` and its own warning message ("sub-issue linking is not supported", "failed to link as sub-issue of #N", "failed to remove from Project boards"), so cleanup still runs when linking fails.
  - **Main (`d8be393`)**: the cleanup block now runs the delay/retry loop (`project_cleanup_delay`, default 2.5 s, up to 2 passes, breaks when a pass returns 0 after a removal), accumulating `removed` across passes.
- No other lines changed: `import time`, the `project_cleanup_delay` constructor parameter and `self.project_cleanup_delay` attribute had already been auto-merged.
- Adapted the two tests from HEAD that did not account for the retry loop:
  - `test_cleanup_runs_even_when_linking_fails`: `remove_issue_from_projects.side_effect = [1, 0]`, `project_cleanup_delay=0.0`, asserts `call_count == 2` (keeps the "failed to link as sub-issue of #999" and "Removed from 1 Project board(s)." checks).
  - `test_cleanup_failure_reports_its_own_warning`: added `project_cleanup_delay=0.0` (raising `side_effect` still exercises the cleanup warning on the first pass).
- Verified: `tests/scm/test_github_subissues.py` 16 passed (no 2.5 s sleeps; slowest test 0.46 s); `tests/scm tests/test_issue_by_pr.py tests/issue_autoclose` 520 passed, 2 skipped.
- No `git add`, `git commit` or `git push` was run (CLAUDE.md rule); the merge remains in progress for the user to conclude.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| src/ui/issue_app.py | fix | Conflict resolved in `_link_sub_issue_if_requested`: decoupled link/cleanup error handling (HEAD) combined with the delayed 2-pass cleanup retry (main) |
| tests/scm/test_github_subissues.py | test | Adapted the two HEAD tests to the retry loop (`project_cleanup_delay=0.0`, `side_effect=[1, 0]`, `call_count == 2`) |

### Impact
- **Functionality:** Sub-issue linking failures no longer prevent Project board cleanup, and the cleanup now waits `project_cleanup_delay` (2.5 s) per pass and runs a second pass to catch items added later by GitHub Projects automation. No new i18n keys.
- **Performance:** Cleanup adds up to 2 × 2.5 s only when the user passes `--remove-from-projects`; the delay is injectable via `project_cleanup_delay` (tests set it to 0).
- **Compatibility:** No CLI/API change; `IssueApp` keeps the default `project_cleanup_delay=2.5` from main. Merge state: working tree edits are not staged.

### Next steps (if applicable)
- Conclude the merge from the repository root: `git add src/ui/issue_app.py tests/scm/test_github_subissues.py && git commit` (the `MERGE_MSG` "Merge branch 'main' ... into develop_natan" is already prepared), then push `develop_natan`.
