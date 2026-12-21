# Plano de Execução — Atualizar release/tag `v1.10.0` no GitHub sem criar nova versão

- **Data:** 2026-12-21
- **Branch:** `develop_natan`
- **Tag afetada:** `v1.10.0` (atualmente em `f6708cc`, onde `src/updater.py::__version__ == "1.9.0"`)
- **Status no PyPI:** `1.10.0` ainda **não** foi publicado (permite mover a tag sem bump para `1.10.1`)

## Pré-requisito de segurança

- Conferir `git status` antes de `git add` (em especial se deseja ou não incluir `gitpr-results.sarif`).
- Garantir que `src/updater.py` está com `__version__ = "1.10.0"` e `__lang_version__ = "v0.0.45"`.
- Garantir que `CLAUDE.md` e `GEMINI.md` estão em `1.10.0` (`pytest tests/unit/test_version_consistency.py -v`).

## Passos (para o usuário executar)

1. **Commitar tudo (bump `1.10.0` + consolidação de ADRs) na `develop_natan`:**
   ```bash
   git add -A
   # Opcional: se não quiser versionar o relatório SARIF local
   # git reset HEAD -- gitpr-results.sarif
   git commit -m "chore: bump version to 1.10.0 and consolidate ADRs"
   ```
2. **Enviar o commit para `origin/develop_natan`:**
   ```bash
   git push origin develop_natan
   ```
3. **Remover o release incorreto no GitHub (sem apagar a branch):**
   - Pela UI do GitHub em *Releases → v1.10.0 → Delete*, ou via GitHub CLI:
     ```bash
     gh release delete v1.10.0 --yes
     ```
4. **Mover a tag local `v1.10.0` para o novo `HEAD` e atualizar no remote:**
   ```bash
   git tag -fa v1.10.0 -m "Release v1.10.0"
   git push --force origin v1.10.0
   ```
5. **Acompanhar o workflow `.github/workflows/release.yml`:**
   - Verifica `tag == v{src.updater.__version__}` (`v1.10.0 == v1.10.0`).
   - Executa `pytest`, faz `build`, valida com `twine check --strict`, publica no **PyPI** e recria o **GitHub Release** `v1.10.0` com os artefatos `dist/*` e release notes.

## Restrições

- O agente não executa `git add`, `git commit`, `git push`, `git tag` nem `gh release delete` (conforme regra do `GEMINI.md`).
