# Plano — JSON real das tools `review_code`, `generate_issue`, `generate_pr_description`, `run_check` → contratos TS + fixtures para a Webview

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Tarefa:** `webview_tool_output_fixtures`
- **Origem:** `/grill-with-docs`

## Contexto

O usuário vai implementar uma Webview na extensão `extensions/vscode/` e precisa ver e tipar o JSON real das quatro tools MCP. O JSON real sai de `python -m src.mcp_server --tool <nome> --tool-args '<json>'` (código da working tree). `run_check` é local (sem chave); as outras três precisam de chave e diff (árvore limpa → `no_changes`). A extensão tinha interfaces parciais e nenhum tipo para `generate_issue`.

### Decisões fechadas (grill)

| # | Decisão |
|---|---------|
| Q1 | Entrega: tipos TS + fixtures reais sanitizadas + teste + comandos documentados. |
| Q2 | Módulo único `src/tool_contracts.ts`; consumidores importam de lá. |
| Q3 | Captura real das 4 tools na execução (diff temporário restaurado ao final). |
| Q4 | Escopo: só payloads das 4 tools, sem envelope `postMessage`. |
| Q5 | Variantes: sucesso das 4 + `no_changes` alcançáveis + failure/error do `run_check` se natural. |
| Q6 | Um JSON por captura em `src/test/fixtures/<tool>.<variante>.json`. |
| Q7 | Real completo, só segredos mascarados via `maskSensitiveText`. |
| Q8 | Unions discriminadas por `status`. |
| Q9 | Teste mocha com checagem de tipo/campos + `normalizeCheckFindings` no fixture real. |
| Q10 | Só documentar comandos no `extensions/vscode/README.md`. |

## Mudanças

1. `extensions/vscode/src/tool_contracts.ts`: `ReviewToolResponse`, `GeneratePrResponse`, `GenerateIssueResponse`, `CheckFindingPayload`, `CheckSummary`, `CheckRisk`, `CheckEnvelopeFields`, `CheckExceptionEnvelope`, `CheckEnvelopeResponse`.
2. Consumidores: `review.ts` (narrowing por status), `publish_pr.ts`, `draft_and_diagnostics.ts` (reexporta tipos), `check.ts` (`"message" in result`), `mcp_client.test.ts` (payloads completos).
3. Fixtures reais em `extensions/vscode/src/test/fixtures/` (8 arquivos), capturados e sanitizados.
4. `extensions/vscode/src/test/tool_contracts.test.ts` (6 testes).
5. `extensions/vscode/README.md`: seção de contratos e captura.
6. Artefatos em `docs/survey/`, `docs/plans/develop_natan/`, `docs/claude-code/plans/` e `docs/claude-code/reports/`.

## Verificação

```bash
cd extensions/vscode && npm test   # tsc + mocha: 13 passing
git status --short                 # apenas arquivos esperados; temporário removido
```
