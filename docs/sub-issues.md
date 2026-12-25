# 🔗 Native GitHub Sub-issues and Project Board Cleanup

When working with large features or epics organized under a **Parent Issue**, creating standalone issues for every commit or PR can clutter your **GitHub Projects v2** Kanban board.

GitPR supports linking newly created issues directly as **native GitHub sub-issues** and optionally removing them from automated Project boards.

---

## 1. CLI Options

| Flag | Description |
| :--- | :--- |
| `--parent TEXT` | Parent issue number, `#number`, or GitHub issue URL (including an issue in another repository) to link the created issue as a native GitHub sub-issue. |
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

### Parent issue in another repository
```bash
gitpr -is --parent https://github.com/owner/repo/issues/14387 --remove-from-projects
```

---

## 3. Configuration (`gitpr config`)

The sub-issue question in the issue form is opt-in and stored per repository:

1. Run `gitpr config` and open the **Issue** tab.
2. Turn on **Ask to Create as Sub-issue** (the last switch of the tab) and save.
3. GitPR writes `issue.sub_issue_enabled: true` to `.gitpr/conf/gitpr.config.yml`. Without a project value, the global `~/.gitpr/.env` key `GITPR_ISSUE_SUBISSUE` is used as a fallback. Both are disabled by default.

---

## 4. TUI Workflow (`IssueApp`)

When `--issue` (`-is`) opens the interactive terminal interface:

1. With the configuration switch enabled, the form shows a **Create as Sub-issue?** switch (`#create_sub_issue`), off by default. Turning it on reveals the **Parent Issue #** field (`#parent_issue`). With the switch off the form shows only Title and Body. Passing `--parent` on the CLI pre-fills the field and turns the switch on; the form question is shown on every forge and unsupported forges degrade with a warning.
2. Type a parent issue number (`14387`, `#14387`) or the GitHub URL of an issue in another repository (e.g., `https://github.com/owner/repo/issues/14387`, after a transfer) in the **Parent Issue #** field.
3. Press **`F3`** to create the issue. When the switch is on and the parent number or URL is missing or invalid, the issue is created without the link and a warning is appended to the final message.
4. If **Issue Transfer** is enabled for the repository (`TransferIssueScreen`) and the parent is in the same repository (or none was given), GitPR links the sub-issue in the **final destination repository** using the transferred issue number. When the parent URL points to another repository, the transfer prompt is **skipped** so the created issue stays in the current repository, linked to the other repository's parent.
5. When `--remove-from-projects` is active, GitPR pages through every `projectItems` page of the created issue and removes each item via `deleteProjectV2Item`.

---

## 5. Behavior and Failure Handling

- **Independent operations:** sub-issue linking and Project board cleanup run as separate steps. If linking fails or is not supported, the created issue stays in place and the cleanup still runs when `--remove-from-projects` was requested.
- **Graceful degradation:** every failure is reported as a warning line in the final summary; the created issue is never rolled back.
- **Parent must exist:** the parent issue must exist in the same repository (after a transfer, the destination repository), or in the repository named by a full GitHub issue URL. An unresolvable number or URL produces a warning and the issue remains created.
- **Parent in another repository:** when a GitHub issue URL from another repository is given, the issue transfer prompt is skipped — the created issue stays in the current repository and is linked as a sub-issue of that repository's parent, even if the link call fails.
- **Invalid URL:** a URL from another forge (GitLab, Bitbucket, Azure DevOps) or unparseable text counts as an invalid parent; the issue is created without the link, the warning is shown and the transfer prompt keeps its normal behavior.
- **Permissions:** GitHub tokens need the `repo` scope and, for Project board cleanup, the `project` scope (classic PAT) or the equivalent fine-grained permissions.

---

## 6. Forge Compatibility

| Forge | Native sub-issues | Remove from Project boards |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ warning, issue kept | ❌ warning, issue kept |
| Bitbucket | ❌ warning, issue kept | ❌ warning, issue kept |
| Azure DevOps | ❌ warning, issue kept | ❌ warning, issue kept |

- **GitHub:** Uses the GitHub GraphQL API (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** Each operation raises `ScmNotSupportedError`. GitPR degrades gracefully — the issue itself remains created and a warning is shown in the final summary.

---

## 7. Related Documentation

- [gitpr-issue-option.md](gitpr-issue-option.md) — issue creation options and context engines.
- [issue-tui-help.md](issue-tui-help.md) — Issues TUI fields and shortcuts.
- [issue-transfer.md](issue-transfer.md) — transferring a created issue to another repository.
