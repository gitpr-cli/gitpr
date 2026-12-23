# 🔗 Native GitHub Sub-issues and Project Board Cleanup

When working with large features or epics organized under a **Parent Issue**, creating standalone issues for every commit or PR can clutter your **GitHub Projects v2** Kanban board.

GitPR supports linking newly created issues directly as **native GitHub sub-issues** and optionally removing them from automated Project boards.

---

## 1. CLI Options

| Flag | Description |
| :--- | :--- |
| `--parent INTEGER` | Parent issue number to link the created issue as a native GitHub sub-issue. |
| `--remove-from-projects` | Removes the created sub-issue from any GitHub Projects v2 boards attached by repository automations. |

---

## 2. Usage Examples

### From uncommitted changes (`git diff`)
```bash
gitpr -is --parent 14387 --remove-from-projects
```

### From an existing Pull Request
```bash
gitpr -is --pr 2288 --parent 14387 --remove-from-projects
```

### From the full branch history
```bash
gitpr -is -ht --parent 14387 --remove-from-projects
```

---

## 3. TUI Workflow (`IssueApp`)

When `--issue` (`-is`) opens the interactive terminal interface:

1. The **Parent Issue #** field (`#parent_issue`) is pre-filled when `--parent` is passed, and can also be typed or edited manually in the TUI (e.g., `14387` or `#14387`).
2. Press **`F3`** to create the issue.
3. If **Issue Transfer** is enabled for the repository (`TransferIssueScreen`), GitPR links the sub-issue in the **final destination repository** using the transferred issue number.
4. When `--remove-from-projects` is active, GitPR queries `projectItems` on the newly linked sub-issue and removes them via `deleteProjectV2Item`.

---

## 4. Forge Compatibility

- **GitHub:** Uses the GitHub GraphQL API (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** Sub-issue linking raises `ScmNotSupportedError`. GitPR degrades gracefully — the issue itself remains created and a warning is shown in the final summary.
