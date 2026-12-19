# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
feat: migrate badge rendering from shields.io to BadgeForge
```

---

## 🎯 Summary

Replace shields.io as the badge rendering backend with BadgeForge, the project's own service hosted at `devtools.natanfiuza.dev.br`. This removes a third-party runtime dependency for badge rendering and gives full control over badge styling, availability, and the visual identity (the badge now carries the GitPR logo).

The change also introduces an explicit `plastic` style and preserves backward compatibility: PR bodies that already contain a legacy shields.io badge are still recognized, so re-running the tool does not duplicate badges.

## 🛠️ Technical Changes

- Update `BADGEFORGE_BASE` in `src/branding/badge_builder.py` to `https://devtools.natanfiuza.dev.br/api/badges/static/` and switch the badge URL format from `label-message-color` to `label/message.svg?color=...&logo=gitpr`.
- Add `plastic` to `VALID_STYLES` and keep `flat`, `flat-square`, `for-the-badge` supported (social excluded since it ignores color).
- Rework `_escape` for BadgeForge semantics: double underscores, encode spaces as underscores, and pre-encode `/` as `%2F`; dashes and dots remain literal (previously dashes were doubled).
- Append style as `&style=` query parameter instead of `?style=` since the URL now always carries query params.
- Add `_LEGACY_BADGE_MARKER` and update `has_badge` to detect both BadgeForge and legacy shields.io badges, preventing duplicate appends.
- Update the CLI help string and all translation files (`es`, `es_es`, `fr`, `fr_fr`, `pt_br`, `pt_pt`) to reference BadgeForge and the new style set.
- Update the full badge test suite (builder, append, CLI, offline, opt-out, paths, demo) to assert BadgeForge URLs, new escaping rules, the `plastic` style, and legacy-marker recognition.

## ⚠️ Impact/Warnings

- **External dependency shift:** badges now point to `devtools.natanfiuza.dev.br`, so badge rendering depends on that service being reachable from the reader's browser. Availability of BadgeForge becomes a user-facing concern.
- **Visual change:** existing README and PR badges rendered via shields.io remain valid (backward compatible detection), but newly generated badges use the new host, logo, and escaping rules.
- **Escaping semantics differ:** any downstream code or fixtures relying on the old shields.io `_escape` behavior (dash doubling) will need updating.
- No database, schema, or environment-variable changes.

close #338

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/no_issues.svg?color=brightgreen&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)