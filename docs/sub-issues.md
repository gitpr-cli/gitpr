# 🔗 Native GitHub Sub-issues and Project Board Cleanup

When working with large features or epics organized under a **Parent Issue**, creating standalone issues for every commit or PR can clutter your **GitHub Projects v2** Kanban board.

GitPR supports linking newly created issues directly as **native GitHub sub-issues** and optionally removing them from automated Project boards.

---

## 1. CLI Options

| Flag | Description |
| :--- | :--- |
| `--parent INTEGER` | Parent issue number to link the created issue as a native GitHub sub-issue. |
| `--remove-from-projects` | Removes the created issue from any GitHub Projects v2 board it was automatically added to. Runs independently of the sub-issue link. |

Both flags are modifiers of `--issue` (`-is`) and cannot be used alone: passing either one without `--issue` aborts with a usage error. Run `gitpr -h --parent 123` or `gitpr -h --remove-from-projects` for contextual help.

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

1. The **Parent Issue #** field (`#parent_issue`) is pre-filled when `--parent` is passed, and can also be typed or edited manually in the TUI (e.g., `14387` or `#14387`). Empty or invalid input simply disables the link.
2. Press **`F3`** to create the issue.
3. If **Issue Transfer** is enabled for the repository (`TransferIssueScreen`), GitPR links the sub-issue in the **final destination repository** using the transferred issue number.
4. When `--remove-from-projects` is active, GitPR pages through every `projectItems` page of the created issue and removes each item via `deleteProjectV2Item`.

---

## 4. Behavior and Failure Handling

- **Independent operations:** sub-issue linking and Project board cleanup run as separate steps. If linking fails or is not supported, the created issue stays in place and the cleanup still runs when `--remove-from-projects` was requested.
- **Graceful degradation:** every failure is reported as a warning line in the final summary; the created issue is never rolled back.
- **Parent must exist:** the parent issue must exist in the same repository (after a transfer, the destination repository). An unresolvable number produces a warning and the issue remains created.
- **Permissions:** GitHub tokens need the `repo` scope and, for Project board cleanup, the `project` scope (classic PAT) or the equivalent fine-grained permissions.

---

## 5. Forge Compatibility

| Forge | Native sub-issues | Remove from Project boards |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ warning, issue kept | ❌ warning, issue kept |
| Bitbucket | ❌ warning, issue kept | ❌ warning, issue kept |
| Azure DevOps | ❌ warning, issue kept | ❌ warning, issue kept |

- **GitHub:** Uses the GitHub GraphQL API (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** Each operation raises `ScmNotSupportedError`. GitPR degrades gracefully — the issue itself remains created and a warning is shown in the final summary.

---

## 6. Related Documentation

- [gitpr-issue-option.md](gitpr-issue-option.md) — issue creation options and context engines.
- [issue-tui-help.md](issue-tui-help.md) — Issues TUI fields and shortcuts.
- [issue-transfer.md](issue-transfer.md) — transferring a created issue to another repository.
