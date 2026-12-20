# Technical Documentation: Creating Issues from Pull Requests (`gitpr -is --pr`)

The `--pr` modifier for `gitpr --issue` (`-is`) lets you generate a **retroactive issue** from an existing Pull Request. Instead of reading local uncommitted changes, GitPR fetches the pull request metadata, description, and diff from your SCM provider, builds the issue draft with AI, and opens the standard Issues TUI so you can review, save locally (`F2`), or publish it (`F3`).

Online documentation: [https://gitpr.natanfiuza.dev.br/docs/issue-by-pr](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr)

---

## 1. Usage

Pass a pull request number directly, or omit the number to open the interactive picker:

```bash
gitpr -is --pr 42
gitpr -is --pr
```

| Command | Behavior |
| --- | --- |
| `gitpr -is --pr 42` | Fetches PR `#42` directly and generates the issue draft. |
| `gitpr -is --pr` | Opens the interactive TUI picker with the latest 30 pull requests. |
| `gitpr -is --pr -1` | Rejected with an error (the PR number must be positive). |
| `gitpr --pr 42` | Rejected with an error (`--pr` requires `-is` / `--issue`). |

- `--pr` is mutually exclusive with `--history` (`-ht`) and `--blame` (`-b`).
- GitPR skips the unstaged-files check (`check_unstaged_files`) in `--pr` mode because all context comes from the remote pull request.

---

## 2. Interactive Pull Request Picker (TUI)

When you run `gitpr -is --pr` without a number, GitPR validates your SCM token and launches `PrPickerApp` directly in the terminal:

- Lists up to **30** recent pull requests (`state="all"`, ordered newest first).
- Local text filter by `#number`, title, source/target branch, or state.
- State dropdown filter: `All states`, `Open`, `Merged`, and `Closed`.
- Keyboard shortcuts: `Enter` selects the highlighted PR; `Esc` cancels without generating an issue.

---

## 3. Provider Support

| Provider | Pull request metadata & diff | Issue creation | Notes |
| --- | --- | --- | --- |
| **GitHub** | Yes | Yes | Uses `ScmProvider.list_pull_requests`, `get_pull_request`, and `get_pull_request_diff`. |
| **GitLab** | Yes | Yes | Uses `ScmProvider` API calls for merge request metadata and diff. |
| **Bitbucket Cloud** | Yes | Yes | Uses `ScmProvider` API calls for pull request metadata and diff. |
| **Azure DevOps** | Degrades gracefully | No | Unsupported operations report `ScmNotSupportedError` cleanly. |

---

## 4. AI Context & Issue Registry Behavior

After selecting a PR, GitPR builds the `pr` context and opens the standard `IssueApp` TUI for review and publishing:

- Context type `pr` includes the PR number, title, state, source and target branches, date, URL (when available), PR description, and diff.
- Large diffs reuse the existing Map-Reduce partitioning pipeline when exceeding the configured token threshold.
- **Issue registry (`record_in_registry=False`):** retroactive issues are **not** written to `.gitpr/conf/issue.yml`, so your next PR will not offer to close an issue created from an already-existing pull request.
- **Cross-repository transfer:** if `issue.transfer_enabled` is enabled, `TransferIssueScreen` remains fully available right after creating the issue with `F3`.

---

## 5. Related Documentation

- [Issue Generation TUI (`gitpr -is`)](issue-tui-help.md)
- [Issue Creation Options (`gitpr -is`)](gitpr-issue-option.md)
- [Cross-Repository Issue Transfer](issue-transfer.md)
- [Automatic Issue Closure (`--close-issue`)](issue-autoclose.md)
