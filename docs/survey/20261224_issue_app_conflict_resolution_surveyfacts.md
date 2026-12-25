# Survey Facts — Resolve merge conflict in src/ui/issue_app.py (origin/main into develop_natan)

- **Date:** 2026-12-24
- **Branch:** develop_natan
- **Trigger:** `/grill-with-docs` — "Resolva os conflitos em src\ui\issue_app.py / Alterações foram feitas antes de eu subir as alterações"

## Task context

- The repository was in the middle of a merge: `git status` reported `On branch develop_natan`, "You have unmerged paths", `MERGE_HEAD` = `d8be39307ce13af36c0608cec866aee52300e8f3` (`origin/main`, merge commit of PR #351 from `fix/subissue-project-cleanup-delay`, commit `bb7c35b` "fix(issue): wait for GitHub Projects automation before cleaning up sub-issue"), merge base `a66deb5` (`Merge pull request #350 ... feat/sub-issues-support`).
- HEAD was `e765050` "fix: paginate board removal and decouple sub-issue cleanup" (`develop_natan` ahead of `origin/develop_natan` by 5 commits), which already contained the sub-issues feature, its tests, its i18n strings and the 2026-12-24 docs refresh.
- Unmerged paths: `src/ui/issue_app.py` only (conflict markers at lines 319–362 inside `_link_sub_issue_if_requested`). `tests/scm/test_github_subissues.py` was auto-merged (`M ` in index).
- **HEAD side (`e765050`)**: `_link_sub_issue_if_requested` rewritten so sub-issue linking and Project cleanup are independent blocks — linking guarded by `if parent_num:` with its own warnings ("sub-issue linking is not supported" for `ScmNotSupportedError`, "failed to link as sub-issue of #{parent_number}" for `ScmProviderError`); cleanup guarded by `if self.remove_from_projects:` with its own warning "failed to remove from Project boards" for `(ScmNotSupportedError, ScmProviderError)`. Cleanup runs even when linking fails.
- **Main side (`d8be393` / `bb7c35b`)**: added `import time`, `project_cleanup_delay: float = 2.5` to `IssueApp.__init__` (`self.project_cleanup_delay = max(0.0, float(project_cleanup_delay))`), and changed the cleanup to a 2-pass loop: sleep `project_cleanup_delay` (when > 0), call `remove_issue_from_projects`, accumulate `removed`, break when `batch == 0 and removed > 0`. Its test change made `test_link_sub_issue_and_remove_from_projects` use `side_effect=[2, 0]`, `project_cleanup_delay=0.0` and `call_count == 2`.
- **Test interaction after auto-merge**: HEAD's `test_cleanup_runs_even_when_linking_fails` (`remove_issue_from_projects.return_value = 1`, no delay override) would sleep 5 s, call twice and fail the stale "Removed from 1 Project board(s)." / single-call assertions; `test_cleanup_failure_reports_its_own_warning` (raising `side_effect`, no delay override) would sleep 2.5 s before raising.
- Other `IssueApp` consumers (`src/main.py` at two construction sites, `tests/issue_autoclose/test_register_created_issue.py`, `tests/test_issue_by_pr.py`) do not pass or depend on `project_cleanup_delay` and were unaffected. No new i18n keys needed; `docs/sub-issues*.md` describe the cleanup without timing and were left untouched.

## Round 1 — decisions

| Question | Answer |
|----------|--------|
| Conflict resolution strategy | Keep both (Recommended) — decoupled `try/except` structure from HEAD with separate warnings + main's delay/2-pass retry loop inside the cleanup block |
| Auto-merged tests | Adapt both (Recommended) — `project_cleanup_delay=0.0` on both; `test_cleanup_runs_even_when_linking_fails` uses `side_effect=[1, 0]`, expects `call_count == 2`, keeps "Removed from 1 Project board(s)." |
| Finishing the merge | Edit only, unstaged (Recommended per CLAUDE.md) — no `git add`/`commit`/`push`; user runs `git add ... && git commit` |

## Facts report

- **Resolution applied** in `_link_sub_issue_if_requested`: `if self.provider is None: return`; `parent_num = self._pending_parent_issue`; link block unchanged from HEAD; cleanup block is HEAD's `if self.remove_from_projects:` / `try:` with main's `removed = 0` + `for _ in range(2)` loop and HEAD's `if removed:` message and cleanup `except (ScmNotSupportedError, ScmProviderError)`; closing message "🧹 Removed from {count} Project board(s)." and warning "⚠️ Issue created, but failed to remove from Project boards: {error}" kept.
- **Auto-merged parts kept as-is**: `import time` (line 2), `project_cleanup_delay: float = 2.5` (line 57), `self.project_cleanup_delay = max(0.0, float(project_cleanup_delay))` (line 68); `test_link_sub_issue_and_remove_from_projects` as adapted by main.
- **Tests adapted**: `test_cleanup_runs_even_when_linking_fails` → `side_effect = [1, 0]`, `project_cleanup_delay = 0.0`, assertion `self.assertEqual(provider.remove_issue_from_projects.call_count, 2)`; `test_cleanup_failure_reports_its_own_warning` → added `project_cleanup_delay = 0.0`.
- **Verification results**:
  - No conflict markers left in `src/ui/issue_app.py` or `tests/scm/test_github_subissues.py`; `git diff --check` clean.
  - `python -m pytest tests/scm/test_github_subissues.py -q` → 16 passed; slowest test 0.46 s (no 2.5 s delay sleeps).
  - `python -m pytest tests/scm tests/test_issue_by_pr.py tests/issue_autoclose -q` → 520 passed, 2 skipped, 12 warnings, 95 subtests passed.
  - `git status --short` → `UU src/ui/issue_app.py`, `MM tests/scm/test_github_subissues.py`.
- **Git constraint:** no `git add`, `git commit` or `git push` was run; the merge is left in progress for the user to conclude (`git add src/ui/issue_app.py tests/scm/test_github_subissues.py && git commit`; `.git/MERGE_MSG` already holds "Merge branch 'main' of github.com:gitpr-cli/gitpr into develop_natan").
