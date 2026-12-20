# Survey de Decisões e Fatos — Bump de versão 1.10.0 e release local

- **Data:** 2026-12-20
- **Branch:** `feat/issue-by-pr`
- **Task:** `bump_version_release`

## Contexto da Tarefa

O usuário solicitou via `/grill-with-docs`:
1. Atualizar a versão do pacote `gitpr-cli`.
2. Gerar a release com o próprio `gitpr`.

## Fatos Levantados no Repositório

- **SSOT de versão:** `src/updater.py::__version__ = "1.9.0"` (referenciada dinamicamente por `pyproject.toml`).
- **Asset versions em `src/updater.py`:** `__lang_version__ = "v0.0.44"` e `__scripts_version__ = "v0.0.4"`.
- **Última tag git:** `v1.9.0`.
- **Commits em `v1.9.0..HEAD`:**
  - `305c15e` `feat: add learn more doc link to issue creation output`
  - `86af6ed` `feat: create retroactive issues from existing pull requests`
  - `a68aa7d` `feat: add cross-repository issue transfer support`
  - `c2ce9d6` `Merge pull request #339 from gitpr-cli/develop_natan`
  - `78ed60c` `feat: migrate badge rendering from shields.io to BadgeForge`
  - `9824dbc` `Merge pull request #337 from gitpr-cli:develop_natan`
  - `6c7cd90` `docs: add status report v0.0.26`
- **Drift de documentação encontrado:** `CLAUDE.md` (linha 8) e `GEMINI.md` (linha 8) ainda registravam `1.8.0`, divergindo da SSOT e de `docs/adr/0014-canonical-package-version-ssot.md` (validado por `tests/unit/test_version_consistency.py`). O bump anterior (`3aee652`) havia alterado apenas `src/updater.py`, `CHANGELOG.md` e relatórios em `.gitpr/reports/`.
- **Mudanças em assets desde `v1.9.0`:**
  - `langs/`: 6 arquivos alterados (`es.json`, `es_es.json`, `fr.json`, `fr_fr.json`, `pt_br.json`, `pt_pt.json` — 6 inserções, 6 deleções).
  - `scripts/`: sem alterações.
- **Working tree inicial:** arquivo untracked `.gitpr/reports/pr_desc/feat-issue-by-pr_20261220122411_PR_DESC.md`.
- **Comando `gitpr release`:** subcomando em `src/main.py` com opções `--since`, `--version`, `--publish`, `--draft`, `--format`, `--force`. Modo padrão é local (atualiza `CHANGELOG.md` e não cria tags nem altera arquivos de versão).
- **CI/CD de release:** `.github/workflows/release.yml` dispara publicação no PyPI e GitHub Release ao fazer push de tag `v*`, verificando que a tag coincide com `v{src.updater.__version__}`.

## Decisões das Rodadas de Grill

### Rodada 1
- **Q1 (Versão alvo):** `1.10.0` (bump minor, alinhado aos commits `feat:` desde `v1.9.0`).
- **Q2 (Sincronizar `CLAUDE.md` e `GEMINI.md`):** Sim, atualizar ambos para `1.10.0` conforme ADR-0014 e `tests/unit/test_version_consistency.py`.
- **Q3 (Modo do `gitpr release`):** Modo local (padrão), sem `--publish`, sem commit/push/tag automáticos.
- **Q4 (Branch de execução):** Executar na branch atual (`feat/issue-by-pr`).

### Rodada 2
- **Q5 (`__lang_version__`):** Incrementar de `"v0.0.44"` para `"v0.0.45"` devido às alterações nos 6 arquivos em `langs/` desde `v1.9.0` (`__scripts_version__` permanece `"v0.0.4"`).
