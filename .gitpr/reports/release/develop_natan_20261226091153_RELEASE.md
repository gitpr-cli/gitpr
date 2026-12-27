## [1.10.1] - 2026-12-26

### Summary
This release adds native support for linking sub-issues and cleaning up GitHub Project boards, with an opt-in switch for sub-issues and support for parent issue links across repositories. Board removal is now paginated and sub-issue cleanup runs independently, and the automation waits for GitHub Projects to finish before removing sub-issues. Displayed text is now localized with enforced translation coverage, and new documentation covers sub-issue linking and project cleanup options.

### ✨ Features
- localize displayed text and enforce coverage ([c0cce58](https://github.com/gitpr-cli/gitpr/commit/c0cce58e9b1970f93323e3a293804c865878d890)) · 2026-12-26
- add opt-in sub-issue switch and cross-repo parent URLs ([db0b1c3](https://github.com/gitpr-cli/gitpr/commit/db0b1c36948cb97d7c2b3d90d4f4e8fe87de438a)) · 2026-12-25
- add native GitHub sub-issue linking and Project board cleanup ([07e67fb](https://github.com/gitpr-cli/gitpr/commit/07e67fb0d1428c6d62eef73f104c575852dfeea4)) — issue · [#350](https://github.com/gitpr-cli/gitpr/pull/350) · 2026-12-23

### 🐛 Fixes
- paginate board removal and decouple sub-issue cleanup ([e765050](https://github.com/gitpr-cli/gitpr/commit/e765050e64c7d572c6938f3ac195782d44bb50cb)) · 2026-12-24
- wait for GitHub Projects automation before cleaning up sub-issue ([bb7c35b](https://github.com/gitpr-cli/gitpr/commit/bb7c35bff5632353ce16b4e6fa4b0a172fca90a5)) — issue · [#351](https://github.com/gitpr-cli/gitpr/pull/351) · 2026-12-24

### 📚 Docs
- document sub-issue linking and project cleanup options ([52a1f2d](https://github.com/gitpr-cli/gitpr/commit/52a1f2da08bd59074bca277ed3dcc00a3c8b3578)) — issue · [#350](https://github.com/gitpr-cli/gitpr/pull/350) · 2026-12-23

**Contributors:** [@natanfiuza](https://github.com/natanfiuza), [@nicollasfigueredodelima](https://github.com/nicollasfigueredodelima)
