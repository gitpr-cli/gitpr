# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
feat(issue): add opt-in sub-issue linking with cross-repo parent URLs
```

---

## 🎯 Summary
Adds opt-in native GitHub sub-issue linking to the issue creation flow (`gitpr -is`). The feature is disabled by default and can be turned on via the new `GITPR_ISSUE_SUBISSUE` config (project file `issue.sub_issue_enabled`, env fallback), exposing a compact `Create as Sub-issue?` switch in the TUI. Parent issues can now be referenced by number or by a full GitHub issue URL, and cross-repository parents are supported end-to-end. The configuration TUI also gains per-field `📚 Documentation` shortcuts so fields with dedicated pages stop embedding URLs in their descriptions, and `remove_issue_from_projects` now paginates over GitHub Projects v2 items instead of stopping at the first page.

## 🛠️ Technical Changes
- Add `parse_issue_url` in `github_provider` and re-export it from `src.infrastructure.scm`; parses `https://github.com/<owner>/<repo>/issues/<n>` (strips query/fragment, requires `github.com` host) and rejects malformed URLs.
- Extend `ScmProvider.add_sub_issue` with an optional `parent_repo` parameter; `GitHubProvider` resolves the parent node in `parent_repo` (falls back to the child repo), enabling links to issues in another repository.
- Extend `IssueApp` with a `Create as Sub-issue?` switch and optional `Parent Issue #` field, gated by `resolve_issue_subissue_enabled()`; the field accepts numbers, `#number`, or GitHub issue URLs.
- Normalize same-repo parent URLs to local links and skip the existing transfer screen when a cross-repo parent URL is used.
- Register `GITPR_ISSUE_SUBISSUE` in `src/config_schema.py` (kind `bool`, default `false`, project store, `doc="sub-issues.md"`); add `issue.sub_issue_enabled` read/write to `src/project_config.py` and `issue_subissue_enabled()` env fallback.
- Add a `doc` attribute to `ConfigField` and render a `📚 Documentation` button + URL row per field in the config TUI; drop the inline docs URL from the issue-transfer description.
- Rework `GitHubProvider.remove_issue_from_projects` to paginate `projectItems` with a cursor until `hasNextPage` is false; accumulate and delete items across pages.
- Change `--parent` CLI option from `int` to `str` (accepts numbers or URLs) and refuse `--parent` / `--remove-from-projects` when `--issue (-is)` is not set.
- Refresh all language packs (`es`, `es_es`, `fr`, `fr_fr`, `pt_br`, `pt_pt`) with the new strings and bump `__lang_version__` to `v0.0.46`.

## ⚠️ Impact/Warnings
- New opt-in config/env key `GITPR_ISSUE_SUBISSUE` (default `false`) and project file field `issue.sub_issue_enabled`; no behavior change unless enabled or `--parent` is supplied.
- `ScmProvider.add_sub_issue` gains an optional `parent_repo` argument (backward compatible; existing same-repo callers unchanged).
- `remove_issue_from_projects` may perform more API calls for issues attached to multiple pages of GitHub Projects v2 items.
- `--parent` CLI type relaxed from `int` to `str`; existing numeric usage keeps working, invalid values are rejected when the TUI/CLI parses them.
- Language dictionary version bumped to `v0.0.46` (asset update); localization files expanded.

close #352

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/no_issues.svg?color=brightgreen&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)