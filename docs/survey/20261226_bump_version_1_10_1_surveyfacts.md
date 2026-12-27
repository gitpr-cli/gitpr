# Survey facts — Release 1.10.1: version bump and local release generation with `gitpr`

- Branch: `develop_natan`
- Date: 2026-12-26
- Request: "Atualizar a versão para 1.10.1 e gerar o release com o gitpr"

## Facts gathered before the change

- Version SSOT: `src/updater.py::__version__ = "1.10.0"`; `pyproject.toml` reads it dynamically (`version = {attr = "src.updater.__version__"}`). `__lang_version__ = "v0.0.47"` (asset) and `__scripts_version__ = "v0.0.4"` are independent of the package version.
- `tests/unit/test_version_consistency.py`: validates PEP 440 version (no leading `v`), pyproject dynamic attr, `CLAUDE.md`/`GEMINI.md` `- **Current version:** <semver>` regex equal to `src.updater.__version__`, and valid distinct asset versions.
- Files hardcoding the package version: only `src/updater.py`, `CLAUDE.md:8`, `GEMINI.md:8`, `CHANGELOG.md`.
- `CHANGELOG.md` top before the release: `# Changelog` then `## [1.10.0] - 2026-12-20` (entries `305c15e`, `86af6ed`, `a68aa7d`, `78ed60c`, `6c7cd90`, `3aee652`), then `## [1.9.0] - 2026-11-15`, `## [1.8.0] - 2026-11-14`.
- Tag `v1.10.0` = `81a015c`. Release engine default anchor: newest hash in the previous changelog section = `305c15e`; commits `7e6697e`, `19eae54`, `81a015c` are ancestors of `v1.10.0` and would be wrongly re-listed.
- Commits since `v1.10.0`: `07e67fb` feat(issue) sub-issue linking + project board cleanup, `52a1f2d` docs(issue), `bb7c35b` fix(issue) wait for GitHub Projects automation, `e765050` fix paginate board removal, `db0b1c3` feat opt-in sub-issue switch and cross-repo parent URLs.
- `src/release_engine.py`: `generate_release_notes(repo_path, since_tag, target_version, ...)`, `upsert_changelog`, `_drop_released` (drops hashes already in other sections), `_summarize_batch`/`_generate_summary` (AI summary prompt includes commit subjects/hashes only — no target version).
- `src/main.py` `release()`: options `--since`, `--version`, `--publish`, `--draft`, `--format`, `--force`; local by default; writes `CHANGELOG.md` plus `.gitpr/reports/release/{branch}_{datetime}_RELEASE.md`; explicit `--version` skips the confirmation prompt; `GITPR_RELEASE_AI_SUMMARY` / `GITPR_RELEASE_AUTO_BUMP` default true.
- `.github/workflows/release.yml`: push of tag `v*` → tests, build, verify tag == `v{src.updater.__version__}`, PyPI trusted publishing, GitHub Release (softprops action).
- `.gitpr/skill/.gitpr.release.md` exists, front matter `language: en_us` (headings and summary in English).
- Prior precedent: 1.10.0 release (`docs/plans/feat/issue-by-pr/20261220_bump_version_release_plansfacts.md`) — local release, no `--publish`, update CLAUDE.md/GEMINI.md, no commit/push/tag.
- Before the release, the working tree held ~55 uncommitted changes (i18n coverage + architecture docs refresh); HEAD was `db0b1c3`. After the user committed, HEAD became `c0cce58` "feat: localize displayed text and enforce coverage".

## Decisions (grill rounds)

- **Round 1** (single round, all questions on the frontier):
  - Working tree: "Commitar antes (Recomendado)" — user commits pending changes first; the release includes them; agent never commits.
  - Range: "--since v1.10.0 (Recomendado)" — avoids re-listing commits already in tag `v1.10.0`.
  - Publication: "Local, sem --publish (Recomendado)" — no tag/Release/push; CI workflow handles PyPI/GitHub Release on tag push.
  - AI summary: "Automático (Recomendado)" — default engine behaviour.
- Plan approved via ExitPlanMode.

## Facts reported after implementation

- Bump: `src/updater.py` `__version__ = "1.10.1"`; `CLAUDE.md:8` and `GEMINI.md:8` → `1.10.1`; `__lang_version__ = "v0.0.47"` and `__scripts_version__ = "v0.0.4"` untouched.
- Release run: `PYTHONIOENCODING=utf-8 GITPR_SKIP_UPDATE_CHECK=1 python run.py release --version 1.10.1 --since v1.10.0` → skill `.gitpr.release.md` loaded; summary via Deepseek (`deepseek-flash`); `CHANGELOG.md` updated; artifact `.gitpr/reports/release/develop_natan_20261226091153_RELEASE.md`; local-mode notice printed (`--publish` not used). No warnings observed in the output tail.
- `CHANGELOG.md` `## [1.10.1] - 2026-12-26`: Features `c0cce58`, `db0b1c3`, `07e67fb`; Fixes `e765050`, `bb7c35b`; Docs `52a1f2d`; Contributors `@natanfiuza`, `@nicollasfigueredodelima`. Summary mentions sub-issue linking, project cleanup, localization and docs — no wrong version cited.
- Integrity check: 6 hashes in `[1.10.1]`, 6 in `[1.10.0]`, overlap `[]`; 25 sections; `[1.10.0]` intact below the new section.
- `PYTHONIOENCODING=utf-8 python -m pytest tests/unit/test_version_consistency.py -q` → 5 passed.
- `git diff --check` exit 0; `git diff --stat`: `CHANGELOG.md` (+19), `CLAUDE.md` (1 ±), `GEMINI.md` (1 ±), `src/updater.py` (1 ±).
- `git status --short`: modified `CHANGELOG.md`, `CLAUDE.md`, `GEMINI.md`, `src/updater.py`; untracked `.gitpr/reports/release/develop_natan_20261226091153_RELEASE.md`, pre-existing untracked `.gitpr/reports/pr_desc/develop_natan_20261226085623_PR_DESC.md`, plus the task artifacts (`docs/plans/develop_natan/20261226_bump_version_1_10_1_plansfacts.md`, `docs/survey/20261226_bump_version_1_10_1_surveyfacts.md`, `docs/claude-code/reports/develop_natan/2026-12-26_bump_version_1_10_1.md`).
- No `git add`/`commit`/`push`/`tag` performed.
