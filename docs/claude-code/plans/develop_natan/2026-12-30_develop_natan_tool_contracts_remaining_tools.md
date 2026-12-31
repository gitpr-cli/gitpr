# Plano — Tipar as tools MCP restantes em `extensions/vscode/src/tool_contracts.ts`

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Tarefa:** `tool_contracts_remaining_tools`
- **Origem:** `/grill-with-docs`

## Contexto

`extensions/vscode/src/tool_contracts.ts` cobre só 4 tools (`review_code`, `generate_pr_description`, `generate_issue`, `run_check`). A extensão e a Webview precisam dos contratos das outras 14 tools. Todas retornam JSON (`json.dumps`). Interfaces locais desatualizadas: `CommitToolResponse` em `commit.ts`, `GitContextResponse`/`PublishPrResponse` em `publish_pr.ts`, tipo inline em `mcp_client.test.ts`.

### Decisões fechadas (grill)

| # | Decisão |
|---|---------|
| Q1 | Entrega: tipos das 14 tools + consumidores + fixtures reais + testes. |
| Q2 | Nomes: `<ToolPascal>Response`; mantém os 4 existentes. |
| Q3 | Fixtures: real quando seguro; `publish_pull_request` nunca executada; variantes de erro/no_data só se naturais. |
| Q4 | Tools de diff: `DiffPayloadResponse` + aliases `AnalyzeDiffResponse`, `AnalyzeUnstagedDiffResponse`, `GetFullDiffResponse`. |
| Q5 | `FullReviewResponse = ReviewToolResponse`. |
| Q6 | Campos livres da IA = `string`; enums fechados do código = literal unions. |
| Q7 | Variantes: `no_changes` (árvore limpa) e `changes_found`/`success` (alteração não commitada) nas tools de diff; demais, estado natural. |
| Q8 | `PublishPullRequestResponse`: erro precoce `{status:"error",message}` \| payload completo (8 campos + `warnings?`). |

## Mudanças

1. `tool_contracts.ts`: `GetGitContextResponse`, `DiffPayloadResponse` (+3 aliases), `ListUnstagedFilesResponse`, `GenerateCommitMessageResponse`, `FullReviewResponse`, `RunLinterResponse`, `BlameEntry`/`AnalyzeBlameResponse`, `FixSafety`/`FixCandidatePayload`/`ListFixCandidatesResponse`, `LinterOutput`/`ReviewRemotePrResponse`, tipos do baseline + `GetBaselineStatusResponse`, tipos das métricas + `GetUsageMetricsResponse`, `PublishPullRequestPayload`/`PublishPullRequestResponse`.
2. Consumidores: `commit.ts`, `publish_pr.ts` (mantém `export type PublishPrResponse`), `review.ts`, `mcp_client.test.ts`.
3. Fixtures reais em `src/test/fixtures/` (20 arquivos; `publish_pull_request` sem fixture).
4. `src/test/tool_contracts.test.ts`: +13 testes.
5. `extensions/vscode/README.md`: seção de contratos completa.
6. Artefatos em `docs/survey/`, `docs/plans/develop_natan/`, `docs/claude-code/plans/` e `docs/claude-code/reports/`.

## Verificação

```bash
cd extensions/vscode && npm test   # tsc + mocha: 26 passing
git status --short                 # apenas arquivos esperados
```
