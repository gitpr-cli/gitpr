# Survey de Decisões e Fatos — Atualizar release/tag `v1.10.0` no GitHub

- **Data:** 2026-12-21
- **Branch:** `develop_natan`
- **Task:** `fix_v1_10_0_release_tag`

## Contexto da Tarefa

O usuário gerou um release no GitHub que acabou ficando com a versão `1.9.0` e perguntou como atualizá-lo sem criar uma nova versão (`1.10.1`).

## Fatos Levantados no Repositório

- **Branch atual:** `develop_natan` (`ahead 12` de `origin/develop_natan`).
- **Tag `v1.10.0` local:** aponta para `f6708cc66145a2bc61959e050e7bd620e922cc6a` (`Merge pull request #345 from gitpr-cli/feat/issue-by-pr`).
- **HEAD atual:** `b2216436212e42330eb0a77184e4e562bdac2b88` (`Merge pull request #347 from gitpr-cli:feat/issue-by-pr`).
- **Causa raiz:** Tanto `v1.10.0:src/updater.py` quanto `HEAD:src/updater.py` ainda contêm `__version__ = "1.9.0"` e `__lang_version__ = "v0.0.44"`. A atualização para `1.10.0` / `v0.0.45` está apenas no working tree.
- **Comportamento do workflow `.github/workflows/release.yml`:**
  - Dispara em `push` de tags `v*`.
  - Valida estritamente `GITHUB_REF_NAME == f"v{src.updater.__version__}"`.
  - Publica no PyPI e cria o GitHub Release via `softprops/action-gh-release@v2`.
- **Comportamento de `src/release_engine.py`:** `publish_release()` chama apenas `provider.create_release` (não atualiza releases existentes no forge).
- **Working tree atual:** contém o bump em `src/updater.py`, `CLAUDE.md`, `GEMINI.md` junto com uma consolidação ampla de ADRs (`docs/adr/`, `docs/plans/`, `docs/specs/`, `src/`, `tests/`) e um arquivo untracked `gitpr-results.sarif`.

## Decisões da Rodada de Grill

### Rodada 1
- **Q1 (Publicação no PyPI):** `1.10.0` ainda não foi publicada no PyPI — portanto é seguro reposicionar a tag `v1.10.0` in-place sem criar `1.10.1`.
- **Q2 (Escopo do commit antes de mover a tag):** Subir tudo o que está no working tree na `develop_natan`, incluindo a consolidação dos ADRs.
- **Q3 (Tratamento do Release existente no GitHub):** Deletar o release incorreto (`gh release delete v1.10.0` ou via UI) e deixar o workflow `.github/workflows/release.yml` recriá-lo com os artefatos `1.10.0` após o force-push da tag.
