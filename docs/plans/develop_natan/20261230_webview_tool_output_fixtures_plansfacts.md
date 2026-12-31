# Plano — JSON real das tools → contratos TS + fixtures para a Webview

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Tarefa:** `webview_tool_output_fixtures`
- **Origem:** `/grill-with-docs` — "Como eu vejo o JSON real retornado por gitpr-mcp --tool review_code, generate_issue, generate_pr_description e run_check, para tipar as mensagens da Webview que vou implementar ?"

## Contexto

O JSON real sai de `python -m src.mcp_server --tool <nome> --tool-args '<json>'`. A extensão `extensions/vscode/` tem interfaces parciais/desatualizadas para essas respostas e nenhuma Webview ainda. A entrega é tipar os payloads das quatro tools a partir de capturas reais, para a Webview consumir tipos confiáveis.

## Decisões do grill (2026-12-30)

- **Q1 — Entrega:** tipos TS + fixtures reais (sanitizados) + teste + comandos de captura documentados.
- **Q2 — Local:** um módulo único `extensions/vscode/src/tool_contracts.ts`; consumidores existentes passam a importar de lá.
- **Q3 — Captura:** rodar tudo real (run_check local; 3 de IA com chaves e diff temporário não commitado), sanitizando segredos.
- **Q4 — Escopo:** só payloads das 4 tools; sem envelope `postMessage` host↔Webview.
- **Q5 — Variantes:** sucesso das 4 + `no_changes` alcançáveis + failure/error do `run_check` se ocorrerem naturalmente.
- **Q6 — Organização:** um JSON por captura em `extensions/vscode/src/test/fixtures/`, nome `<tool>.<variante>.json`.
- **Q7 — Sanitização:** resposta real completa, só segredos mascarados via `maskSensitiveText`.
- **Q8 — Modelagem:** unions discriminadas por `status`.
- **Q9 — Teste:** `tool_contracts.test.ts` com checagem de tipo/status/campos e `normalizeCheckFindings` sobre o fixture real de `run_check`.
- **Q10 — Reprodutibilidade:** só documentar comandos no `extensions/vscode/README.md` (snapshot manual).

## Mudanças executadas

1. `extensions/vscode/src/tool_contracts.ts` — `ReviewToolResponse`, `GeneratePrResponse`, `GenerateIssueResponse` (unions discriminadas), `CheckFindingPayload`, `CheckSummary`, `CheckRisk`, `CheckEnvelopeFields`, `CheckExceptionEnvelope`, `CheckEnvelopeResponse`.
2. Consumidores atualizados (`review.ts`, `publish_pr.ts`, `draft_and_diagnostics.ts`, `check.ts`, `src/test/mcp_client.test.ts`).
3. Fixtures reais em `extensions/vscode/src/test/fixtures/` (8 arquivos: success/failure/no_changes das 4 tools), capturados com `python -m src.mcp_server --tool ...` e sanitizados com `maskSensitiveText`.
4. `extensions/vscode/src/test/tool_contracts.test.ts` — 6 testes.
5. `extensions/vscode/README.md` — seção "Tool Output Contracts & Fixtures".
6. Artefatos: este `plansfacts`, o `surveyfacts`, o plano em `docs/claude-code/plans/` e o relatório de conclusão em `docs/claude-code/reports/`.

## Verificação

```bash
# captura (raiz do repo)
python -m src.mcp_server --tool run_check --tool-args '{"no_ia": true}'
python -m src.mcp_server --tool review_code --tool-args '{"mentor": false}'
python -m src.mcp_server --tool generate_issue --tool-args '{"context_type": "diff"}'
python -m src.mcp_server --tool generate_pr_description --tool-args '{"explain": false}'

# extensão
cd extensions/vscode && npm test   # tsc + mocha
```

Resultado: 13 passing; diff temporário restaurado; nenhum commit.
