# Survey — Atualização do relatório de status v0.0.28 com as documentações novas (reconciliação)

- **Data:** 2026-12-28
- **Branch:** `develop_natan`
- **Task:** `update_status_report_docs`
- **Argumento original:** "Atualize o ultimo relatorio com as novas documentações geradas v0.0.28"

## 1. Contexto e premissa

O pedido aponta para `docs/reports/relatorio_estado_v0.0.28.md` (1050 linhas, CRLF, título e rodapé de 2026-12-26). A skill `status-report` diz para nunca sobrescrever um relatório existente, mas o pedido nomeia o v0.0.28 e o commit `ee792aa` (2026-12-27) já editou esse arquivo no lugar (+8/−3: bullets "Documentado em 5 idiomas" nos módulos 11, 13, 31, 32 e 35, contagem do spinner e link de ADR). A decisão do grill (Q1) foi editar o v0.0.28 no lugar; não criar v0.0.29.

O relatório ficou defasado em três frentes: (1) as documentações geradas em 27/12 (`ee792aa`) e 28/12 (working tree, tarefa `review_pr_docs`); (2) o estado de release — a 1.10.1 saiu do "staged, sem commit nem tag" para publicada no PyPI; (3) o estado do repositório e os contadores (relatórios/planos/surveys).

## 2. Decisões do grill (rodada 1, 2026-12-28)

| Rodada | Pergunta | Decisão |
|--------|----------|---------|
| Q1 | Alvo | Editar `docs/reports/relatorio_estado_v0.0.28.md` **no lugar** (seguir o pedido literal e o precedente `ee792aa`); não criar `relatorio_estado_v0.0.29.md` |
| Q2 | Escopo | **Reconciliar tudo**: 59 tópicos/295 arquivos, lista de tópicos novos/atualizados, contadores (relatórios/planos/surveys), estado local do repositório e commits/PRs desde o relatório — incluindo o release (1.10.1 publicada) |
| Q3 | Data/rodapé | Manter título `(2026-12-26)` e rodapé `Relatório gerado em: 2026-12-26`; sem linha "Atualizado em" |
| Q4 | Workflow DeepSeek | Mencionar `.github/workflows/pr-review.yml` (`provider: 'deepseek'`, `DEEPSEEK_API_KEY`) no Pipeline item 4 e no bullet do módulo 35, citando `docs/testing-and-ci.*` ×5 |

## 3. Relatório (26/12) × realidade (28/12) — discrepâncias

| # | Local no relatório | O que o relatório dizia | O que a verificação mostrou (fonte) |
|---|--------------------|-------------------------|-------------------------------------|
| 1 | L12, L14, L174, L353, L923, L970 | 1.10.1 preparada localmente, bump **staged**, sem commit nem tag; PyPI serve **1.10.0** | **1.10.1 publicada no PyPI** (`pypi.org/pypi/gitpr-cli/json` → `info.version` 1.10.1); bump `9132bf5`, merge PR #358 `fb8f1cc`, tag `v1.10.1` → `fb8f1cc`; `CHANGELOG.md` com `## [1.10.1] - 2026-12-26` |
| 2 | L13, L940, L949, L1008 | 54 tópicos canônicos (270 arquivos) | **59 tópicos / 295 arquivos**, 0 parciais; 5 tópicos novos em 27/12 (`animated-spinner` 80 linhas, `sast-bridges` 76, `secret-scanning` 84, `smart-cache` 89, `testing-and-ci` 65) |
| 3 | L947 | `linter-regras-customizadas` com 4 traduções | 5 arquivos (5 idiomas); tabela do ruleset de segredos e notas de cobertura atualizadas em 27/12 |
| 4 | L942–948 | lista de tópicos atualizados sem os de 27/12 e 28/12 | + `README.*`/`ARCHITECTURE.*`/`check-ci.*`/`version-markers.*` (27/12) e `review-pr.*` (reescrita 28/12), `risk-scoring.*`, `baseline-suppressions.*`, `testing-and-ci.*`, `README` ×4 (correções 28/12) |
| 5 | L412 | "Documentação completa nos 5 idiomas" (sem detalhes) | Reescrita em 28/12: 372 linhas/idioma; paridade 29 headings / 106 linhas de tabela / 11 bullets / 9 blocos de código (`_scan` de `tests/unit/test_docs_translation_parity.py`) |
| 6 | L964 (agora 967) | `pr-review.yml` sem menção a provider | `provider: 'deepseek'`, `api-key: ${{ secrets.DEEPSEEK_API_KEY }}` (`pr-review.yml:19-20`); `action.yml:69-70` mapeia ambos; `docs/testing-and-ci.*` ×5 atualizados |
| 7 | L172 (172–175) | working tree staged com bump | Working tree com 30 arquivos modificados (docs de 28/12 + workflow), **nada staged**, 4 arquivos untracked |
| 8 | L972 (agora 975) | `develop_natan` = `c0cce58`; `origin/main` = `8b03bc3` (PR #355) | `develop_natan` = `origin/develop_natan` = `ee792aa`; `origin/main` = `fd4d5d3` (PR #359); `origin/fix/pin-mcp-lt2` = `091ae5a` (não mesclada, 2 commits) |
| 9 | L953 | relatórios `develop_natan` 133 (+9) | **137** (+13 vs v0.0.27 = 124) |
| 10 | L955 | planos 190, surveys 78 (+10) | **194** planos (+13 novos; 17 ADRs movidos), **81** surveys (+13) |
| 11 | L954 | "este é o 28º relatório" (sem nota de atualização) | v0.0.28 atualizado no lugar em 27/12 (`ee792aa`) e 28/12 (esta tarefa); v0.0.27 intacto |
| 12 | L980, L1004 | 1.10.1 preparada localmente | 1.10.0 e 1.10.1 publicadas no PyPI; tag `v1.10.1` em `fb8f1cc` |
| 13 | L1015 | 11 commits, 4 merges explícitos | **15 commits** (+4 mainline: `9132bf5`, `fb8f1cc`, `ee792aa`, `fd4d5d3`; +2 em `origin/fix/pin-mcp-lt2`: `d10f115`, `091ae5a`), **6 merges explícitos** (PRs #348, #350, #351 + merge de `main` + #358 e #359) + 2 merges em `origin/main` (#353, #355) |
| 14 | L1016 | 5 PRs novos (#348, #350, #351, #353, #355); issues #352, #354 | **7 PRs novos** (#348, #350, #351, #353, #355, #358, #359); issues #352, #354, #357 |
| 15 | L1019, L1020 | 133 relatórios; 190 planos, 78 surveys | 137 relatórios; 194 planos; 81 surveys |
| 16 | L1025 | próximo passo: revisar/commitar/publicar 1.10.1 | Concluído (`9132bf5`, PR #358, tag `v1.10.1`, PyPI) → movido para "Concluídos" com bullet riscado; novo próximo passo: mesclar `origin/fix/pin-mcp-lt2` e revisar/commitar docs de 28/12 |
| 17 | L1035, L1036 | "bump staged, tag ainda inexistente"; refs antigas | 1.10.1 fechou o ciclo (bump, PR, tag, PyPI), docs de módulos vieram depois (`ee792aa`); refs: `main` `b221643`, `origin/main` `fd4d5d3`, `develop_natan` = origin = `ee792aa` |

## 4. Fatos verificados (detalhe)

- Relatório: 1050 linhas antes / 1056 depois (3 bullets novos de tópicos atualizados + 2 bullets em Concluídos + 1 bullet extra em Próximos Passos), 1055 CRLF, 0 LF isolado, sem quebra final, 58 headings, 217 linhas `|`, 174417 bytes.
- Contagens recursivas (pós-artefatos): `docs/claude-code/reports/develop_natan` 137, `feat` 13, `main` 1, `docs/gemini/reports` 76, `docs/gemini/walkthrough` 47, `docs/plans` 194, `docs/gemini/plans` 51, `docs/survey` 81.
- Refs/tags confirmados com `git rev-parse`/`git log`: `v1.10.1` → `fb8f1cc` (2026-12-26 21:11:31 −0300), `v1.10.0` → `81a015c`, `v1.7.0` → `b2688c4` (2026-11-10, pré-bump); `origin/fix/pin-mcp-lt2` → `091ae5a`; `fd4d5d3` (2026-12-27 11:41:02), `ee792aa` (11:37:29), `9132bf5` (12-26 21:10:51).
- `git diff --cached --name-only` → 0 arquivos (nada staged).
- Testes de paridade/links: 17 passed.
- Sem mudança em `src/`, `templates/`, `langs/`, testes; nenhum `git add`/`git commit`/`git push`.

## 5. Achados fora de escopo

- `main` local segue em `b221643` (PR #347), atrás de `origin/main` (`fd4d5d3`) — registrado como próximo passo, não alterado.
- `origin/fix/pin-mcp-lt2` (`d10f115`, `091ae5a`: pin `mcp<2`) não está em `origin/main` — registrado como próximo passo; branch não tocada.
- Tag `v1.7.0` continua desalinhado em `b2688c4` — pendência herdada mantida no relatório.
- `.gitpr/reports/review/` (untracked, pré-existente) e `.gitpr/reports/pr_desc/develop_natan_20261226211036_PR_DESC.md` (rastreado) não foram tocados.
- A skill `status-report` não foi usada para gerar v0.0.29 (decisão Q1); a data de corte continua 2026-12-26 (rodapé inalterado).
