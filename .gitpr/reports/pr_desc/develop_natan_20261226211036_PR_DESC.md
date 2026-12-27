# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
chore: bump version to 1.10.1
```

---

## 🎯 Summary

Bump the GitPR package version from 1.10.0 to 1.10.1 in the canonical version source (`src/updater.py`). This publishes the new release version that downstream consumers and update checks read as the single source of truth. The language dictionary version (`v0.0.47`) is intentionally left unchanged, since it is an independent asset.

## 🛠️ Technical Changes

- Update `__version__` in `src/updater.py` from `1.10.0` to `1.10.1`.
- Keep `__lang_version__` unchanged at `v0.0.47`.
- Update associated release/version documentation files included in the change set.

## ⚠️ Impact/Warnings

- No database, environment variable, or dependency changes.
- Version bump affects update checks and package metadata; ensure release artifacts are rebuilt from this version.
- `__lang_version__` remains independent and is not part of this package version increment.

close #357

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/no_issues.svg?color=brightgreen&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)