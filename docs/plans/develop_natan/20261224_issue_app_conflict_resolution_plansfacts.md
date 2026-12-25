# Plan Facts — Resolve merge conflict in src/ui/issue_app.py (origin/main into develop_natan)

- **Date:** 2026-12-24
- **Branch:** develop_natan
- **Task:** issue_app_conflict_resolution
- **Origin:** `/grill-with-docs` session (1 Q&A round, shared understanding confirmed) + approved plan

## Context

- Mid-merge state: `origin/main` (`d8be393`, PR #351 — "fix(issue): wait for GitHub Projects automation before cleaning up sub-issue", commit `bb7c35b`) merged into `develop_natan` (HEAD `e765050` — "fix: paginate board removal and decouple sub-issue cleanup"). Merge base `a66deb5`. `MERGE_HEAD` = `d8be39307ce13af36c0608cec866aee52300e8f3`.
- Only unmerged file: `src/ui/issue_app.py` (conflict at lines 319–362, `_link_sub_issue_if_requested`). `tests/scm/test_github_subissues.py` auto-merged in the index.
- HEAD side: decoupled sub-issue link and Project board cleanup (independent `try/except` + separate warnings, cleanup runs when linking fails).
- Main side: `import time`, `project_cleanup_delay: float = 2.5` param/attribute (already auto-merged), and a 2-pass cleanup retry loop that sleeps `project_cleanup_delay` per pass and breaks when a pass returns 0 after a removal.

## Decisions (from the grill round)

| # | Question | Decision |
|---|----------|----------|
| 1 | Conflict resolution strategy | Keep both (Recommended): HEAD's decoupled `try/except` structure with separate warnings, and main's delay/2-pass retry loop inside the cleanup block |
| 2 | Auto-merged tests | Adapt both HEAD tests (Recommended): add `project_cleanup_delay=0.0`; `test_cleanup_runs_even_when_linking_fails` uses `side_effect=[1, 0]` and expects `call_count == 2` |
| 3 | Finishing the merge | Edit only, unstaged (Recommended per CLAUDE.md): no `git add`/`commit`/`push`; the user stages and commits |

## Execution outline

1. **`src/ui/issue_app.py`** — replace the conflict block in `_link_sub_issue_if_requested` with the combined implementation (link block with `ScmNotSupportedError`/`ScmProviderError` warnings; cleanup block with `removed = 0`, `for _ in range(2)`, sleep when `project_cleanup_delay > 0`, accumulate `batch`, break on `batch == 0 and removed > 0`; single cleanup warning on `(ScmNotSupportedError, ScmProviderError)`).
2. **`tests/scm/test_github_subissues.py`** — adapt `test_cleanup_runs_even_when_linking_fails` and `test_cleanup_failure_reports_its_own_warning`; leave `test_link_sub_issue_and_remove_from_projects` (already adapted by the auto-merge) untouched.
3. **Verification** — sub-issues tests, broader SCM/issue suites, marker and whitespace checks, `git status` check.
4. **Artifacts** — Completion Report, plan facts (this file), survey facts.

## Verification

- `grep -nE "^(<<<<<<<|=======|>>>>>>>)" src/ui/issue_app.py tests/scm/test_github_subissues.py` → no matches; `git diff --check` → clean (exit 0).
- `python -m pytest tests/scm/test_github_subissues.py -q` → 16 passed; slowest test 0.46 s (no 2.5 s sleeps left).
- `python -m pytest tests/scm tests/test_issue_by_pr.py tests/issue_autoclose -q` → 520 passed, 2 skipped, 95 subtests passed.
- `git status --short` → `UU src/ui/issue_app.py` (edited, unstaged by design) and `MM tests/scm/test_github_subissues.py` (auto-merge staged + test adaptation unstaged). No `git add`/`commit`/`push` performed; user concludes with `git add src/ui/issue_app.py tests/scm/test_github_subissues.py && git commit`.
