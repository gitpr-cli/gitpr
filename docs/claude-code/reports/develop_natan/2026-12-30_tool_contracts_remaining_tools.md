## Completion Report — Remaining MCP tool contracts in `tool_contracts.ts`

### What was done
- Added TypeScript contracts for the 14 MCP tools missing from `extensions/vscode/src/tool_contracts.ts`, mirroring the real JSON returned by the handlers in `src/mcp_server.py`: `GetGitContextResponse`, `DiffPayloadResponse` (+ `AnalyzeDiffResponse`, `AnalyzeUnstagedDiffResponse`, `GetFullDiffResponse`), `ListUnstagedFilesResponse`, `GenerateCommitMessageResponse`, `FullReviewResponse`, `RunLinterResponse`, `AnalyzeBlameResponse`, `ListFixCandidatesResponse`, `ReviewRemotePrResponse`, `GetBaselineStatusResponse`, `GetUsageMetricsResponse`, `PublishPullRequestResponse` (early error variant or full payload).
- Replaced stale local interfaces in consumers: `commit.ts` (`CommitToolResponse`), `publish_pr.ts` (`GitContextResponse`, `PublishPrResponse` — now a re-export alias), `review.ts` (`FullReviewResponse` for `full_review`), `mcp_client.test.ts`.
- Captured and sanitized 20 real fixtures into `extensions/vscode/src/test/fixtures/` with `python -m src.mcp_server --tool ...` + `maskSensitiveText`: `no_changes` variants from a clean temp git repo (the real working tree holds this task's uncommitted changes), `changes_found`/`success` variants from the real repo's uncommitted changes, and natural-state captures (`get_git_context`, `get_baseline_status`, `get_usage_metrics`, `analyze_blame`, `list_fix_candidates`, `review_remote_pr` error). `publish_pull_request` was never executed (mutates the forge) and has no fixture.
- Extended `extensions/vscode/src/test/tool_contracts.test.ts` with 13 tests covering each fixture, the status discriminators, nested key fields, and typed-literal checks for the type-only variants.
- Updated the "Tool Output Contracts & Fixtures" section of `extensions/vscode/README.md` with the full tool table and capture commands.
- Created the grill artifacts (survey facts, plan facts, plan) and this report. No `git add`, `git commit` or `git push`; no Python changes.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| extensions/vscode/src/tool_contracts.ts | feat | Contracts for the remaining 14 MCP tools |
| extensions/vscode/src/commands/commit.ts | refactor | Uses `GenerateCommitMessageResponse`; narrows by status |
| extensions/vscode/src/commands/publish_pr.ts | refactor | Uses `GetGitContextResponse` / `PublishPullRequestResponse`; keeps `PublishPrResponse` alias |
| extensions/vscode/src/commands/review.ts | refactor | `FullReviewResponse` for full reviews |
| extensions/vscode/src/test/mcp_client.test.ts | test | Uses `GetGitContextResponse` |
| extensions/vscode/src/test/tool_contracts.test.ts | test | 13 new fixture/contract tests |
| extensions/vscode/src/test/fixtures/*.json | test | 20 new real captures (secrets masked) |
| extensions/vscode/README.md | docs | Full contract table and capture commands |
| docs/survey/20261230_tool_contracts_remaining_tools_surveyfacts.md | docs | Grill survey and facts |
| docs/plans/develop_natan/20261230_tool_contracts_remaining_tools_plansfacts.md | docs | Grill plan facts |
| docs/claude-code/plans/develop_natan/2026-12-30_develop_natan_tool_contracts_remaining_tools.md | docs | Implementation plan |
| docs/claude-code/reports/develop_natan/2026-12-30_tool_contracts_remaining_tools.md | docs | This report |

### Impact
- **Functionality:** No runtime behavior change; all consumers now compile against the real payload shapes. `publish_pr.ts` keeps the exported `PublishPrResponse` name as an alias.
- **Performance:** None.
- **Compatibility:** Fixtures are a manual snapshot. `get_usage_metrics`/`get_baseline_status` fixtures carry local absolute paths from the capturing machine (not secrets). `list_fix_candidates.success.json` reflects a cached review available at capture time. `publish_pull_request`, `analyze_blame` `no_data`/`error`, `list_fix_candidates` `no_data`/`error`, and `review_remote_pr` success are typed but have no fixture.

### Verification
- `cd extensions/vscode && npm test` → 26 passing (5 pre-existing + 2 MCP + 6 session-2 contract + 13 new).
- `git status --short` → only the expected task files plus the pre-existing untracked `.gitpr/reports/pr_desc/develop_natan_20261230111724_PR_DESC.md`. No tracked file was modified temporarily (changes_found captures used the task's own uncommitted changes; clean captures ran in an isolated temp git repo).

### Next steps (if applicable)
- Review and commit the working-tree changes; nothing is staged.
- Capture `list_fix_candidates` `no_data`/`error` and `review_remote_pr` success fixtures if a safe scenario becomes available.
- `publish_pull_request` fixtures should only be captured against a disposable forge repository, if ever.
