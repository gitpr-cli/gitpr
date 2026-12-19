# Technical Documentation: Cross-Repository Issue Transfer

When enabled for a repository, `gitpr -is` lets you transfer a newly created issue to another repository on the same SCM provider right after publishing it. When you later open a pull request from the origin repository, automatic issue closure uses the **full URL** of the transferred issue so the forge links and closes it across repositories.

---

## 1. Enabling Per Repository

The feature is **opt-in** and stored per repository (`STORE_PROJECT`) in `.gitpr/conf/gitpr.config.yml` — it is disabled by default so repositories that do not need it keep the normal `gitpr -is` flow with zero extra API calls.

You can enable it from the configuration screen (`gitpr config` → **Issue** → **Transfer Issue to Another Repository**), or directly in `.gitpr/conf/gitpr.config.yml`:

```yaml
issue:
  transfer_enabled: true
```

**Precedence:**
1. Project setting (`.gitpr/conf/gitpr.config.yml` → `issue.transfer_enabled`)
2. Global fallback (`~/.gitpr/.env` → `GITPR_ISSUE_TRANSFER`)
3. Default: `false`

---

## 2. Provider Support

| Provider | Issues in GitPR | Native transfer API | Notes |
| --- | --- | --- | --- |
| **GitHub** | Yes | **Yes** — GraphQL `transferIssue` | Requires write/triage permission on both repos; **same owner (user or org) only**; private → public is blocked by GitHub. |
| **GitLab** | Yes | **Yes** — REST `POST /projects/:id/issues/:issue_iid/move` | Closes the original issue and creates a new one in the target project with cross-referenced system notes. Supports moving across accessible namespaces. |
| **Bitbucket Cloud** | Yes | **No** | REST API v2.0 has no native move/transfer endpoint; the step is skipped gracefully. |
| **Azure DevOps** | No | **No** | Issues are not supported in GitPR for Azure DevOps; the step is skipped gracefully. |

---

## 3. Workflow (`gitpr -is`)

1. Run `gitpr -is` and edit the generated issue draft as usual.
2. Press **F3** to create the issue in the current repository.
3. If `issue.transfer_enabled` is `true` and the provider supports transfers, GitPR fetches up to **100** eligible non-archived repositories (excluding the source repository):
   - Repositories belonging to the **same owner/namespace** appear first (marked with `★`).
   - On **GitLab**, other accessible repositories follow.
   - On **GitHub**, only repositories under the same owner/organization are listed (API rule).
4. A modal selector opens with **"Do not transfer (keep in this repository)"** selected by default.
   - Choose a destination repository and press **Confirm** to transfer.
   - Press **Do not transfer** or **Esc** to keep the issue in the current repository.
5. If transferring fails (permissions, network, visibility rule, etc.), the created issue is **preserved** in the current repository, the local record keeps pointing to it, and a warning is displayed.

---

## 4. Automatic Issue Closure (`--close-issue`)

When an issue is transferred, GitPR writes `.gitpr/conf/issue.yml` with:
- `repo`, `number`, and `url` pointing to the **destination** repository.
- `origin_repo` pointing to the **source** repository where the issue was created.

When you later run `gitpr` (PR flow) in the **source** repository:
- GitPR recognizes the transferred issue via `origin_repo` and verifies its status in the destination repository.
- Instead of `close #N`, it adds the **full URL** closing line:
  - **GitHub:** `close https://github.com/owner/target-repo/issues/42`
  - **GitLab:** `Closes https://gitlab.com/group/target-project/-/issues/42`
- If the PR body already closes that full URL, GitPR does not duplicate it.

---

## 5. Related Documentation

- [Automatic Issue Closure (`--close-issue`)](issue-autoclose.md)
- [Configuration Screen (`gitpr config`)](config-tui.md)
- [Multi-Forge SCM Integration](scm-multiforge.md)
