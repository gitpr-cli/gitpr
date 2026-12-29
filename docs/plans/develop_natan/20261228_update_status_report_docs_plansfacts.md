# Plano — Atualizar o relatório de status v0.0.28 com as documentações novas e reconciliar os números

- **Data:** 2026-12-28
- **Branch:** `develop_natan`
- **Tarefa:** `update_status_report_docs`
- **Origem:** `/grill-with-docs` — "Atualize o ultimo relatorio com as novas documentações geradas v0.0.28"

## Contexto

O último relatório de status é `docs/reports/relatorio_estado_v0.0.28.md` (1050 linhas, CRLF, gerado em 2026-12-26, título e rodapé datados de 2026-12-26). Em 2026-12-27 o commit `ee792aa` ("docs: add missing module docs in five languages and update indexes") já o editou **no lugar** (+8/−3), acrescentando bullets "Documentado em 5 idiomas" aos módulos 11, 13, 31, 32 e 35 e corrigindo a contagem do spinner e um link de ADR, mas deixou a seção 🌐 em **54 tópicos / 270 arquivos** (o real é **59 / 295**) e não refletiu o estado de release, commits, branches e contadores.

A árvore de trabalho contém as documentações geradas em 2026-12-28 pela tarefa `review_pr_docs` (não commitadas): reescrita de `docs/review-pr.*` ×5 (229 → 372 linhas), correções em `docs/risk-scoring.*` ×5, `docs/ARCHITECTURE.*` ×5, `docs/baseline-suppressions.*` ×5, `docs/testing-and-ci.*` ×5 (`gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY`), `README.*` ×4 e `.github/workflows/pr-review.yml` (`provider: 'deepseek'`, secret `DEEPSEEK_API_KEY`), mais os artefatos de tarefa `2026-12-28_review_pr_docs*`.

Objetivo: atualizar `docs/reports/relatorio_estado_v0.0.28.md` **no lugar**, citando as documentações novas e reconciliando contagens, release, repositório e commits com a realidade de 2026-12-28.

## Decisões do grill (rodada 1, 2026-12-28)

- **Q1 — Alvo:** editar `docs/reports/relatorio_estado_v0.0.28.md` **no lugar** (não criar v0.0.29), seguindo o pedido literal e o precedente de `ee792aa`.
- **Q2 — Escopo:** **reconciliar tudo** — docs (59 tópicos / 295 arquivos), contadores de relatórios/planos/surveys, estado do repositório local e commits/PRs desde o relatório (inclui o release, que mudou: 1.10.1 publicada).
- **Q3 — Data/rodapé:** manter título `(2026-12-26)` e rodapé `Relatório gerado em: 2026-12-26`; sem linha "Atualizado em".
- **Q4 — Workflow DeepSeek:** mencionar `.github/workflows/pr-review.yml` (`provider: 'deepseek'`, `DEEPSEEK_API_KEY`) no item 4 do Pipeline e no bullet do módulo 35, citando `docs/testing-and-ci.*` ×5.

## Fatos verificados (2026-12-28)

### Relatório alvo

- `docs/reports/relatorio_estado_v0.0.28.md`: 1050 linhas, 1049 CRLF + 0 LF isolado, última linha sem quebra, 169882 bytes, 58 headings, 217 linhas iniciadas por `|`; rodapé `Relatório gerado em: 2026-12-26`.
- Título: `# **🚀 Relatório de Status do Projeto: GitPR CLI — v0.0.28 (2026-12-26)**`.

### Documentação

- Tópicos canônicos em `docs/*.md` (sufixos `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md` removidos): **59 tópicos × 5 = 295 arquivos, 0 parciais** (contagem recursiva). READMEs ficam na raiz (`README.md`, `.pt_br`, `.pt_pt`, `.es_es`, `.fr_fr`).
- Tópicos novos em 2026-12-27 (`ee792aa`): `animated-spinner` (80 linhas), `sast-bridges` (76), `secret-scanning` (84), `smart-cache` (89), `testing-and-ci` (65) — 5 arquivos cada.
- `docs/review-pr.*` ×5 reescritos em 2026-12-28: 372 linhas cada; assinatura do teste de paridade (`_scan` de `tests/unit/test_docs_translation_parity.py`) idêntica nas 5 línguas — 29 headings, 106 linhas de tabela, 11 bullets, 18 linhas de cerca (9 blocos de código).
- 27/12 também alterados por `ee792aa`: `README.*` ×5 (+5 links: secret-scanning, sast-bridges, testing-and-ci, animated-spinner, smart-cache), `docs/ARCHITECTURE.*` ×5 (+5 links), `docs/check-ci.*` ×5 (`## 8. Related Documentation` → secret-scanning, sast-bridges), `docs/version-markers.*` ×5 (+1 link animated-spinner), `docs/linter-regras-customizadas.*` ×5 (tabela do ruleset de segredos `ASIA…`, `gh[pousr]_…`/`github_pat_…`, `xox[baprscd]-…`; filtros de placeholder/runtime; notas de cobertura).
- 28/12 (working tree): `docs/review-pr.*` ×5 (reescrita), `docs/risk-scoring.*` ×5 (linhas 13 e 87: `--review-pr` → `review-pr`), `docs/ARCHITECTURE.*` ×5 (linha 32: Azure DevOps removido do review-pr), `docs/baseline-suppressions.*` ×5 (linha 70: célula do `gitpr review-pr`), `docs/testing-and-ci.*` ×5 (linhas 43 e 47: `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY`), `README.{md,pt_br,pt_pt,es_es}` ×4 (Azure DevOps removido do bullet do review-pr).
- `docs/extra/` inalterado (6 entradas); `.claude/skills/` 29; `.claude/memory/MEMORY.md` 40 bullets; `CONTEXT.md` 56 termos; nenhuma mudança em `src/`, `templates/`, `langs/` ou testes.

### Release

- PyPI (`https://pypi.org/pypi/gitpr-cli/json` → `info.version`) serve **1.10.1**.
- `src/updater.py`: `__version__` 1.10.1, `__lang_version__` v0.0.47, `__scripts_version__` v0.0.4.
- Bump `9132bf5` ("chore: bump version to 1.10.1", 2026-12-26 21:10:51 −0300) → merge PR #358 `fb8f1cc` (2026-12-26 21:11:31 −0300); tag `v1.10.1` aponta para `fb8f1cc`.
- `CHANGELOG.md` inicia com `## [1.10.1] - 2026-12-26` (Features `c0cce58`, `db0b1c3`, `07e67fb`; Fixes `e765050`, `bb7c35b`; Docs `52a1f2d`; contribuidores `@natanfiuza`, `@nicollasfigueredodelima`); artefato `.gitpr/reports/release/develop_natan_20261226091153_RELEASE.md`.
- Tag `v1.10.0` (objeto 95ba084) → commit `81a015c`; `v1.7.0` continua em `b2688c4` (pré-bump, `__version__` 1.6.0).
- `.gitpr/reports/pr_desc/develop_natan_20261226211036_PR_DESC.md` (rastreado, criado em `ee792aa`) recomenda "chore: bump version to 1.10.1" e tem `close #357`.

### Git

- `develop_natan` = `origin/develop_natan` = `ee792aa` (2026-12-27 11:37:29 −0300).
- `origin/main` = `fd4d5d3` (Merge PR #359 from gitpr-cli:develop_natan, 2026-12-27 11:41:02).
- `main` local = `b221643` (merge PR #347); `feat/issue-by-pr` = `19eae54`; `feat/transfer-issue` = `a68aa7d`; `feat/issue-autoclose` = `2589338`.
- `origin/fix/pin-mcp-lt2` = `091ae5a` (não mesclada): `d10f115` "fix: pin mcp<2 (mcp 2.x renamed FastMCP)" (2026-12-27 11:58:44) e `091ae5a` "fix: pin mcp<2 in Pipfile" (11:59:09).
- Commits desde 26/12 no mainline: `9132bf5`, `fb8f1cc`, `ee792aa`, `fd4d5d3` (2 merges: PR #358, #359).
- Working tree: 30 arquivos modificados, nada staged; untracked: `.gitpr/reports/review/` (pré-existente) e os artefatos `2026-12-28_review_pr_docs*`.

### Contadores (após os artefatos desta tarefa)

- `docs/claude-code/reports/develop_natan/` **137** (124 no v0.0.27 → +13); `feat` 13; `main` 1; `docs/gemini/reports/` 76; `docs/gemini/walkthrough/` 47.
- `docs/plans/` **194** (198 no v0.0.27, 17 ADRs movidos para `docs/adr/`, +13 novos); `docs/gemini/plans/` 51; `docs/survey/` **81** (68 no v0.0.27 → +13).
- Testes: 3554 cenários / 171 arquivos (68 em `tests/test_*.py`) — inalterados.

### Workflow

- `.github/workflows/pr-review.yml:19-20`: `provider: 'deepseek'`, `api-key: ${{ secrets.DEEPSEEK_API_KEY }}`; `action.yml:69-70` já mapeia `GEMINI_API_KEY`/`DEEPSEEK_API_KEY` conforme `inputs.provider`; `docs/testing-and-ci.*` ×5 agora refletem isso.

## Passos executados (edição cirúrgica, CRLF preservado)

1. Visão geral (linhas 12–14): release 1.10.0+1.10.1 publicadas (bump `9132bf5`, PR #358, tag `v1.10.1` em `fb8f1cc`); docs 54/270 → 59/295 + 5 tópicos novos + reescrita do `review-pr.*` (28/12) + correções vizinhas; versão atual publicada no PyPI.
2. Módulo 8 (173–175): `__version__` 1.10.1 commitada em `9132bf5`; estado do release → 1.10.1 publicada (mantida a nota do `v1.7.0`); SSOT alinhado no commit `9132bf5`.
3. Módulo 22 (353): 1.10.0 e 1.10.1 publicadas; bump `9132bf5`, PR #358, tag `v1.10.1` em `fb8f1cc`; mantido o aviso do sumário da 1.10.0.
4. Módulo 26 (412): reescrita de 28/12 (372 linhas; 29/106/11/9; tópicos cobertos) e correções em `risk-scoring.*`, `ARCHITECTURE.*`, `README.*`, `baseline-suppressions.*`.
5. Módulo 35 (520): `testing-and-ci.*` ×5 refletem `deepseek`/`DEEPSEEK_API_KEY` + nota do `action.yml`.
6. Notas de testes (921, 923): SSOT "no commit do bump (`9132bf5`)"; release 1.10.1 publicada.
7. Pipeline item 4 (967): `pr-review.yml` com provider `deepseek` e secret `DEEPSEEK_API_KEY`, refletido em `docs/testing-and-ci.*`.
8. Pipeline item 10 (973): estado do release → 1.10.1 publicada; mantido o aviso do sumário.
9. Pipeline item 12 (975): refs locais (`develop_natan` = origin = `ee792aa`; `origin/main` = `fd4d5d3`; `main` `b221643`; `origin/fix/pin-mcp-lt2` = `091ae5a`; working tree 30 modificados, nada staged).
10. 🌐 (939–956): tópicos novos (5 de 27/12); 59 tópicos / 295 arquivos; `linter-regras-customizadas` 4 → 5 arquivos; novos bullets de tópicos atualizados (27/12 e 28/12); totais 59 completos; relatórios 137 (+13); nota de atualização no lugar em 27/12 e 28/12; planos 194 e surveys 81 (+13).
11. Evolução (983, 1007, 1011, 1018, 1019, 1022, 1023): versão 1.10.0+1.10.1 publicadas; release engine; docs 59/295; commits 15 (13 mainline + 2 `fix/pin-mcp-lt2`), 6 merges explícitos; 7 PRs novos (#348, #350, #351, #353, #355, #358, #359) e issues #352, #354, #357; relatórios 137; planos 194, surveys 81.
12. Próximos Passos (1028–1040): substituído o bullet da 1.10.1 por "Mesclar `origin/fix/pin-mcp-lt2`" e "Revisar, commitar e abrir PR dos docs de 28/12"; ajustado o bullet de operação de release; refs sincronizadas; adicionados dois bullets riscados em "Concluídos nesta janela".
13. Artefatos: este plano, `docs/survey/20261228_update_status_report_docs_surveyfacts.md` e `docs/claude-code/reports/develop_natan/2026-12-28_update_status_report_docs.md` (LF).

## Verificação

- `python -m pytest tests/unit/test_docs_translation_parity.py tests/test_doc_links.py -q` → 17 passed.
- Relatório: CRLF preservado (0 LF isolado, sem quebra final), 58 headings, 0 ocorrências de `54 tópicos`, `270 arquivos`, `PyPI serve **1.10.0**`, `8b03bc3`; presença de `59 tópicos`, `295 arquivos`, `fb8f1cc`, `ee792aa`, `fd4d5d3`, `9132bf5`, `DEEPSEEK_API_KEY`.
- Contadores pós-artefatos: 137 / 194 / 81.
- Nenhum `git add`/`git commit`/`git push`.
