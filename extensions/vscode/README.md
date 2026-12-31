# GitPR Editor Extension (VS Code & Cursor)

**GitPR** brings AI-powered Conventional Commits, Code Reviews, Pull Request generation/publishing, and Unified CI Check diagnostics directly into **VS Code** and **Cursor** as a lightweight **MCP thin client**.

## Features

- **Zero Duplicated Logic**: Communicates over stdio with the local `gitpr-mcp` server. All prompts, skills (`.gitpr/skill/`), Fernet-encrypted credentials (`~/.gitpr/.env`), and baselines remain managed by `gitpr-cli`.
- **Commands & Status Bar Shortcuts**:
  - `GitPR: Commit (Generate Message)` — Generates a Conventional Commits message and populates the Source Control input box (never commits automatically).
  - `GitPR: Review (Local Changes)` — Runs AI code review on `git diff HEAD` and opens a Markdown preview.
  - `GitPR: Full Review (Against Base Branch)` — Reviews the full branch diff against `origin/main`.
  - `GitPR: Review (Junior Mentor Mode)` — Appends didactic explanations for review findings.
  - `GitPR: Generate PR Draft` — Generates an editable Pull Request draft (`line 1` = title, rest = Markdown body).
  - `GitPR: Generate PR Draft (with Reviewer Guide)` — Includes the `Explain my PR` Reviewer Guide section.
  - `GitPR: Publish PR from Active Draft` — Confirms in a modal and publishes the edited draft to your SCM forge (GitHub, GitLab, Bitbucket, Azure DevOps).
  - `GitPR: Check (Unified Linter & Security Diagnostics)` — Runs `gitpr check` and populates the VS Code **Problems** panel with file, line, and severity diagnostics.

## Requirements

Install and configure `gitpr-cli` (`>= 0.0.37`):

```bash
pip install --upgrade gitpr-cli
gitpr --install
```

## Extension Settings

| Setting | Default | Description |
|---|---|---|
| `gitpr.mcpCommand` | `"gitpr-mcp"` | Executable used to launch the GitPR MCP server. |
| `gitpr.mcpArgs` | `[]` | Additional arguments passed to the MCP server executable. |
| `gitpr.provider` | `""` | Optional AI provider override (`gemini`, `deepseek`, `ollama`). Empty inherits `~/.gitpr/.env`. |
| `gitpr.check.useAI` | `false` | Enable AI code review inside `GitPR: Check` (disabled by default for fast, token-free editor checks). |

## Tool Output Contracts & Fixtures

`src/tool_contracts.ts` holds the TypeScript types for the JSON payloads of all 18 MCP tools (unions discriminated by `status`):

| Tool | Contract type |
|---|---|
| `get_git_context` | `GetGitContextResponse` |
| `analyze_diff`, `analyze_unstaged_diff`, `get_full_diff` | `DiffPayloadResponse` and its aliases `AnalyzeDiffResponse`, `AnalyzeUnstagedDiffResponse`, `GetFullDiffResponse` |
| `list_unstaged_files` | `ListUnstagedFilesResponse` |
| `generate_commit_message` | `GenerateCommitMessageResponse` |
| `review_code`, `full_review` | `ReviewToolResponse`, `FullReviewResponse` (alias) |
| `generate_pr_description` | `GeneratePrResponse` |
| `generate_issue` | `GenerateIssueResponse` |
| `run_linter` | `RunLinterResponse` |
| `analyze_blame` | `AnalyzeBlameResponse` |
| `list_fix_candidates` | `ListFixCandidatesResponse` |
| `review_remote_pr` | `ReviewRemotePrResponse` |
| `get_baseline_status` | `GetBaselineStatusResponse` |
| `get_usage_metrics` | `GetUsageMetricsResponse` |
| `run_check` | `CheckEnvelopeResponse` |
| `publish_pull_request` | `PublishPullRequestResponse` (early error or full payload) |

`src/test/fixtures/` holds real captures of those payloads (one file per capture, secrets masked) and `src/test/tool_contracts.test.ts` checks the fixtures against the types. `publish_pull_request` has no fixture on purpose — the tool mutates the forge and is never executed for capture; its contract is checked with typed literals only.

Fixtures are a manual snapshot — there is no generator script. To recapture, run from the repository root with the working-tree code (the `gitpr-mcp` on `PATH` may be an older PyPI release). A clean tree returns the `no_changes` variants; an uncommitted change (plus configured API keys where noted) gives the `changes_found`/`success` variants:

```bash
# clean tree (no_changes)
python -m src.mcp_server --tool analyze_diff
python -m src.mcp_server --tool analyze_unstaged_diff
python -m src.mcp_server --tool list_unstaged_files
python -m src.mcp_server --tool get_full_diff
python -m src.mcp_server --tool run_linter
python -m src.mcp_server --tool generate_commit_message
python -m src.mcp_server --tool full_review

# with an uncommitted change (changes_found / success)
# same commands as above, plus the AI ones (generate_commit_message, full_review)

# natural-state captures
python -m src.mcp_server --tool get_git_context
python -m src.mcp_server --tool get_baseline_status
python -m src.mcp_server --tool get_usage_metrics
python -m src.mcp_server --tool analyze_blame --tool-args '{"file_path":"src/mcp_server.py","start_line":"364","end_line":"376"}'
python -m src.mcp_server --tool list_fix_candidates
python -m src.mcp_server --tool review_remote_pr --tool-args '{"pr_number":"abc"}'

# session 2 tools
python -m src.mcp_server --tool run_check --tool-args '{"no_ia": true}'
python -m src.mcp_server --tool review_code --tool-args '{"mentor": false}'
python -m src.mcp_server --tool generate_issue --tool-args '{"context_type": "diff"}'
python -m src.mcp_server --tool generate_pr_description --tool-args '{"explain": false}'
```

`review_code`, `generate_issue`, and `generate_pr_description` return `status: "no_changes"` on a clean tree; an uncommitted change (plus configured API keys) is needed for `status: "success"`. `run_check`, `get_git_context`, `get_baseline_status`, `get_usage_metrics`, `analyze_blame`, `list_fix_candidates` are local and need no key (`get_full_diff` and `review_remote_pr` may touch the network). Mask secrets before saving a capture — reuse `maskSensitiveText` from `src/masking.ts`.

## Privacy & Security

- **100% Local Transport**: The extension opens no external network connections; it communicates exclusively with your local `gitpr-mcp` process over stdio.
- **No Plaintext Secrets**: API keys and SCM tokens are never stored in VS Code settings. Defense-in-depth masking redacts sensitive tokens from notifications and OutputChannel logs.
