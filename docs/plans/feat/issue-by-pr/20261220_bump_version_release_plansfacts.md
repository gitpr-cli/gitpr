# Plano de Execução — Bump de versão 1.10.0 e geração de release local com `gitpr`

- **Data:** 2026-12-20
- **Branch:** `feat/issue-by-pr`
- **Versão alvo:** `1.10.0` (anterior: `1.9.0`)
- **Asset version (`__lang_version__`):** `v0.0.45` (anterior: `v0.0.44`)
- **Asset version (`__scripts_version__`):** `v0.0.4` (mantida)

## Passos

1. **Atualizar a SSOT de versão em `src/updater.py`:**
   - Alterar `__version__` de `"1.9.0"` para `"1.10.0"`.
   - Alterar `__lang_version__` de `"v0.0.44"` para `"v0.0.45"`.
2. **Sincronizar documentação de agentes (ADR-0014 / `test_version_consistency.py`):**
   - Atualizar `- **Current version:** 1.8.0` para `- **Current version:** 1.10.0` em `CLAUDE.md`.
   - Atualizar `- **Current version:** 1.8.0` para `- **Current version:** 1.10.0` em `GEMINI.md`.
3. **Gerar release notes localmente com `gitpr`:**
   - Executar `gitpr release --version 1.10.0` (com `GITPR_SKIP_UPDATE_CHECK=1` se necessário) em modo local (sem `--publish`).
   - Verificar atualização de `CHANGELOG.md` e geração do arquivo em `.gitpr/reports/`.
4. **Validar consistência:**
   - Executar `python -m pytest tests/unit/test_version_consistency.py -v`.
   - Conferir `git status` e `git diff` (sem `git add`, `git commit`, `git push` ou `git tag`).
5. **Relatório obrigatório (`GEMINI.md`):**
   - Gerar relatório de conclusão em `docs/gemini/reports/feat/issue-by-pr/2026-12-20_bump_version_1_10_0_release.md`.

## Restrições

- Não executar `git add`, `git commit`, `git push` ou criação de tag `v1.10.0`.
- A publicação no PyPI e GitHub Release permanece sob controle do usuário via `.github/workflows/release.yml` após merge/tag.
