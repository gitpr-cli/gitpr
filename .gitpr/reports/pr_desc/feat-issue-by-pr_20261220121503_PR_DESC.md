# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
feat: generate retroactive issues from existing pull requests
```

---

## 🎯 Summary

Users often ship a change (a merged or open Pull Request) before producing the standardized issue that documents it. Until now, `--issue` could only analyze the local diff, branch history, or `--blame` archeology, forcing manual work to backfill documentation.

This change introduces a fourth context engine, `--pr`, so `gitpr -is --pr` can generate a retroactive, standardized issue (What / Why / Where / How) from an existing Pull Request. It uses the PR metadata, description, and unified diff as AI context, and still allows local Markdown export or direct publishing to the forge.

## 🛠️ Technical Changes

- **SCM model enrichment (`PullRequestResult`)**: added optional `title` and `description` fields (defaulting to `""`) populated by the GitHub, GitLab, Bitbucket and Azure DevOps providers, using each forge's native title/body field (`body`, `description`).
- **New `build_pr_issue_context(pr, pr_diff)`** in `src/issue_engine.py`: assembles a normalized context block with PR number, resolved state (merged/open/closed), branches, date, URL, description and diff.
- **`generate_issue_content` supports `context_type="pr"`**: dedicated prompt instructing the model to document an existing PR as a standardized retroactive issue, reusing the same map-reduce threshold pipeline used for diffs.
- **New CLI flag `--pr [NUMBER]`** (`src/main.py`): a modifier for `--issue`. With a number it fetches that PR directly; without a number (flag value `0`) it lists recent PRs and opens an interactive picker.
- **Argument validation**: rejects `--pr` when `--issue` is absent, negative PR numbers, and combinations with `--history` or `--blame`.
- **Graceful forge handling**: validates the SCM token, checks `supports_reviewable_diff`, and surfaces `ScmNotSupportedError` / `ScmProviderError` as friendly messages rather than tracebacks.
- **New `PrPickerApp` TUI** (`src/ui/pr_picker_app.py`): sorts PRs newest-first, limits to 30 entries, supports free-text filtering (`#number`, title, branch, state) and normalized state filters (all/open/merged/closed), plus `Enter`/`Esc` bindings.
- **`IssueApp(record_in_registry=...)`**: new flag allowing retroactive issues to skip auto-close registry recording while preserving the existing issue-creation and transfer flow.
- **Help map updated**: `--issue` help now documents four context engines, plus a new `pr` help entry.
- **Tests**: added `tests/test_issue_by_pr.py` covering provider field mapping, context building, the `pr` prompt, picker helpers/filters, CLI validations, and registry-skip behavior.

## ⚠️ Impact/Warnings

- **No database migrations and no new environment variables or dependencies.**
- **SCM API usage**: `--pr` relies on `list_pull_requests`, `get_pull_request`, and `get_pull_request_diff`; forges that do not provide reviewable unified diffs are rejected with a warning.
- **Per-provider caveat**: GitHub uses `body` for the PR description; GitLab, Bitbucket and Azure DevOps use `description`. Azure DevOps incomplete/absent descriptions are safely coerced to empty strings.
- **Backward compatibility**: `title`/`description` are additive with empty defaults, so existing `PullRequestResult` consumers keep working unchanged.
- **Registry behavior change (scoped)**: retroactive issues created via `--pr` intentionally do not register for PR auto-close, to avoid mutating auto-close bookkeeping for already-existing PRs.
- **i18n**: new user-facing strings were added under `src/i18n`, so translation catalogs may need updating.

close #342

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/0_errors_%C2%B7_1_warning.svg?color=yellow&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)