# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
feat(issue): add learn-more doc link to issue flow output
```

---

## 🎯 Summary

The `--pr` help entry and the issue-by-PR flow were pointing users to a generic TUI help page instead of the dedicated feature documentation, leaving users without direct guidance after creating an issue. This change wires the issue-by-PR documentation into both the CLI help map and the issue creation flow, so the final success message now surfaces a "Learn more" link to the relevant docs. It also aligns the feature with the recently added issue-by-PR documentation set (READMEs, localized docs, and TUI help pages).

## 🛠️ Technical Changes

- Add optional `learn_more_doc` parameter to `IssueApp.__init__`, stored as an instance attribute.
- Append a localized "📖 Learn more: <url>" line to `final_message` when `learn_more_doc` is set, resolved through `get_doc_url`.
- Pass `learn_more_doc="issue-by-pr.md"` from the CLI entry point when launching the issue-by-PR flow.
- Point the `HELP_MAP["pr"]["url"]` entry to `issue-by-pr.md` instead of `issue-tui-help.md`.
- Extend the issue-by-PR test to pass `learn_more_doc` and assert the rendered documentation URL appears in `final_message`.
- Update documentation across README variants, localized `issue-by-pr` and `issue-tui-help` pages, plus supporting plan/survey/report artifacts.

## ⚠️ Impact/Warnings

- **Behavior change:** the issue creation success message now includes an extra documentation link line; any consumer asserting on exact `final_message` content may need updating.
- **No database migrations.**
- **No environment variable changes.**
- **No new or updated dependencies.**
- **Backward compatibility:** `learn_more_doc` is optional and defaults to `None`, so existing callers of `IssueApp` are unaffected.

close #344

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/no_issues.svg?color=brightgreen&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)