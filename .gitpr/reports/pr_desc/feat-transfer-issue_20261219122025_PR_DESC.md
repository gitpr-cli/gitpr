# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
feat: add cross-repository issue transfer for GitHub and GitLab
```

---

## 🎯 Summary

Add an opt-in workflow to transfer a newly created issue to another repository on the same provider after `gitpr -is` creates it. This helps teams keep issues in the correct repository when work belongs to a different project, while preserving existing behavior by default and keeping automatic PR issue-closing functional after transfer.

## 🛠️ Technical Changes

- Add `GITPR_ISSUE_TRANSFER` configuration support with `false` default, project-level override via `issue.transfer_enabled`, and resolution precedence between project config and global env fallback.
- Extend SCM provider contracts with `TransferTargetRepo`, `list_transferable_repos()`, `transfer_issue()`, and `closing_line_for_url()`.
- Implement GitHub issue transfer using repository listing plus GraphQL issue lookup and `transferIssue` mutation, restricted to same-owner non-archived writable repositories.
- Implement GitLab issue transfer using accessible non-archived project listing and the project issue move endpoint, prioritizing same-namespace targets.
- Keep unsupported providers safe by raising `ScmNotSupportedError` for transfer operations.
- Add a `TransferIssueScreen` modal after issue creation when transfer is enabled and destinations are available, allowing users to keep the issue or select another repository.
- Record `origin_repo` in the local issue registry for transferred issues and resolve auto-close against the destination repository using full-URL closing syntax to avoid closing the wrong repository issue.
- Update close-line insertion to deduplicate full-URL closing references.
- Add unit tests covering GitHub and GitLab transfer behavior, unsupported providers, configuration precedence, transfer options ordering, registry persistence, and cross-repository auto-close resolution.
- Add issue transfer documentation in multiple languages.

## ⚠️ Impact/Warnings

- New environment variable: `GITPR_ISSUE_TRANSFER` (default disabled) and project config field `issue.transfer_enabled` in `.gitpr/conf/gitpr.config.yml`.
- No database migration required.
- GitHub transfers require access to the GraphQL API and are limited to repositories under the same owner/org; GitLab uses `POST /projects/:id/issues/:iid/move`.
- Existing behavior remains unchanged unless issue transfer is explicitly enabled.
- Transferred issues depend on full URL closing syntax, which is supported by GitHub and GitLab.

close #340

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/0_errors_%C2%B7_4_warnings.svg?color=yellow&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)