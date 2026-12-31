# Plano — Tools MCP restantes em `extensions/vscode/src/tool_contracts.ts`

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Tarefa:** `tool_contracts_remaining_tools`
- **Origem:** `/grill-with-docs` — "Adicione as outras tools faltantes em extensions\vscode\src\tool_contracts.ts"

## Contexto

`tool_contracts.ts` cobria 4 das 18 tools MCP. Esta task adiciona os contratos das 14 restantes, alinha os consumidores existentes e captura fixtures reais onde a execução é segura.

## Decisões do grill (2026-12-30)

- **Q1 — Escopo:** tipos das 14 tools + consumidores + fixtures reais + testes de contrato.
- **Q2 — Nomes:** `<ToolPascal>Response`; mantém os 4 existentes.
- **Q3 — Fixtures:** real quando seguro; `publish_pull_request` nunca executada (só tipada); variantes de erro/no_data só se naturais.
- **Q4 — Tools de diff:** `DiffPayloadResponse` + aliases `AnalyzeDiffResponse`, `AnalyzeUnstagedDiffResponse`, `GetFullDiffResponse`.
- **Q5 — `full_review`:** `FullReviewResponse = ReviewToolResponse`.
- **Q6 — Campos livres da IA:** `string`; enums fechados do código = literal unions.
- **Q7 — Variantes:** tools de diff capturam `no_changes` (árvore limpa) e `changes_found`/`success` (alteração não commitada); demais, estado natural.
- **Q8 — `publish_pull_request`:** union erro precoce `{status:"error",message}` | payload completo (8 campos + `warnings?`).

## Mudanças executadas

1. `extensions/vscode/src/tool_contracts.ts` — 14 tools tipadas (nomes e formas conforme os handlers reais de `src/mcp_server.py`).
2. Consumidores: `src/commands/commit.ts`, `src/commands/publish_pr.ts`, `src/commands/review.ts`, `src/test/mcp_client.test.ts`.
3. Fixtures reais em `extensions/vscode/src/test/fixtures/` (20 arquivos), sanitizadas com `maskSensitiveText`.
4. `extensions/vscode/src/test/tool_contracts.test.ts` — +13 testes.
5. `extensions/vscode/README.md` — seção de contratos com as 18 tools e comandos de captura.
6. Artefatos em `docs/survey/`, `docs/plans/develop_natan/`, `docs/claude-code/plans/` e `docs/claude-code/reports/`.

## Verificação

```bash
cd extensions/vscode && npm test   # 26 passing
git status --short                 # apenas arquivos esperados
```

Nenhuma mudança no Python; nenhum commit.
