# Survey — JSON real das tools MCP → contratos TS + fixtures para a Webview

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Task:** `webview_tool_output_fixtures`
- **Argumento original:** "Como eu vejo o JSON real retornado por gitpr-mcp --tool review_code, generate_issue, generate_pr_description e run_check, para tipar as mensagens da Webview que vou implementar ?"

## 1. Contexto

O usuário vai implementar uma Webview na extensão `extensions/vscode/` e quer tipar as mensagens a partir do JSON real das quatro tools MCP. A pergunta central era como obter esse JSON; os fatos levantados antes de qualquer desenho:

- O JSON real sai de `python -m src.mcp_server --tool <nome> --tool-args '<json>'` (código da working tree; o `gitpr-mcp` do PATH é a release antiga do PyPI). Saídas são cacheadas/determinísticas (temperature 0, cache MD5 em `~/.gitpr/cache/prompts/`).
- `run_check(fail_on="", base="", no_ia=True)` é local (default `no_ia: true`, sem chave de API). Envelope com `version`, `gitpr_version`, `status` (`success`/`failure`/`error`), `exit_code`, `incomplete`, `fail_on`, `output_format`, `summary`, `risk`, `warnings`, `findings[...]` (`fingerprint`, `rule_id`, `category`, `file_path`, `line_start`, `line_end`, `severity`, `source`, `message`, `suggestion`, `baseline_status`, `risk_score`, `provenance`); ou o envelope de exceção de 4 chaves `{"status":"error","exit_code":2,"message","findings":[]}` quando o pipeline lança (`src/mcp_server.py` handler `run_check`).
- `review_code(provider, diff_text, mentor)` → `{"status":"success","review":"<Markdown>"}` | `{"status":"no_changes","message"}` | `{"status":"error","message"}`.
- `generate_pr_description(provider, explain)` → `{"status":"success","commit_message","pr_description"}` | `no_changes` | `error`; roda `git fetch origin` e compara o hash do merge-base com a working tree (não só HEAD), então um diff não commitado basta.
- `generate_issue(context_type="diff")` → `{"status":"success","title","body"}` | `no_changes` | `error`; quirk: falha da IA com chave presente devolve `status:"success"` com placeholders localizados (tipado fielmente; não corrigido).
- Não havia fixture JSON no repo. A extensão tinha interfaces parciais/desatualizadas: `ReviewToolResponse` em `src/commands/review.ts`, `GeneratePrResponse` em `src/commands/publish_pr.ts`, `CheckFindingPayload`/`CheckEnvelopeResponse` em `src/draft_and_diagnostics.ts` (faltavam `risk_score`, `provenance`, `summary`, `risk`, `warnings`…), nenhum tipo para `generate_issue`; não existe Webview ainda.
- Extensão: `tsconfig` compila `src/` → `out/`; `npm test` = `npm run compile && mocha ./out/test/**/*.test.js`; `src/masking.ts` expõe `maskSensitiveText`.

## 2. Decisões do grill

| Rodada | Pergunta | Decisão |
|--------|----------|---------|
| Q1 | Entrega | Tipos TS + fixtures reais (sanitizados) + teste + comandos de captura documentados |
| Q2 | Local dos tipos | Um módulo único `src/tool_contracts.ts`; `review.ts`, `publish_pr.ts`, `check.ts` e `draft_and_diagnostics.ts` importam de lá (interfaces locais removidas) |
| Q3 | Captura | Rodar tudo real na execução (run_check local; 3 de IA com chaves e um diff temporário não commitado), sanitizando segredos |
| Q4 | Escopo | Só payloads das 4 tools; sem envelope `postMessage` host↔Webview por enquanto |
| Q5 | Variantes | Sucesso das 4 + `no_changes` alcançáveis de `review_code` e `generate_issue` (+ `generate_pr_description`); failure/error do `run_check` se saírem naturalmente |
| Q6 | Organização | Um JSON por captura em `src/test/fixtures/`, nome `<tool>.<variante>.json` |
| Q7 | Sanitização | Resposta real completa, só segredos mascarados via `maskSensitiveText` |
| Q8 | Modelagem TS | Unions discriminadas por `status` |
| Q9 | Teste | `tool_contracts.test.ts`: lê cada fixture, atribui ao tipo, confere status/campos-chave e passa `run_check.success.findings` por `normalizeCheckFindings` |
| Q10 | Reprodutibilidade | Só documentar os comandos no `extensions/vscode/README.md` (snapshot manual, sem script npm) |

## 3. Implementação realizada

- `extensions/vscode/src/tool_contracts.ts` (novo): `ReviewToolResponse`, `GeneratePrResponse`, `GenerateIssueResponse`, `CheckFindingPayload`, `CheckSummary`, `CheckRisk`, `CheckEnvelopeFields`, `CheckExceptionEnvelope`, `CheckEnvelopeResponse` (union discriminada: envelope completo `success`/`failure`, envelope completo `error`, e exceção de 4 chaves).
- Consumidores: `src/commands/review.ts` (narrowing por `status`), `src/commands/publish_pr.ts` (import), `src/draft_and_diagnostics.ts` (reexporta os tipos), `src/commands/check.ts` (trata `"message" in result` no branch de erro); `src/test/mcp_client.test.ts` atualizado com os campos novos de `CheckFindingPayload`.
- Fixtures reais em `extensions/vscode/src/test/fixtures/`: `run_check.success.json`, `run_check.failure.json`, `review_code.success.json`, `review_code.no_changes.json`, `generate_issue.success.json`, `generate_issue.no_changes.json`, `generate_pr_description.success.json`, `generate_pr_description.no_changes.json` — capturadas com `python -m src.mcp_server --tool ...` (árvore limpa para `no_changes`; alteração temporária em `scripts/pre-commit-template.sh` com um par `DB_PASSWORD=...` e depois `AWS_ACCESS_KEY_ID=...` para sucesso/failure, restaurada em seguida), sanitizadas via `maskSensitiveText` compilado.
- `extensions/vscode/src/test/tool_contracts.test.ts`: 6 testes de contrato + normalização.
- `extensions/vscode/README.md`: seção "Tool Output Contracts & Fixtures" com os comandos de captura.

## 4. Verificação

- `cd extensions/vscode && npm test` → 13 passing (5 antigos + 6 novos + 2 de contrato MCP já existentes).
- `git status --short` após a captura → apenas `.gitpr/reports/pr_desc/develop_natan_20261230111724_PR_DESC.md` (pré-existente, não gerado por esta task) e os arquivos novos/alterados da task; o diff temporário foi restaurado.

## 5. Achados fora de escopo

- `generate_pr_description` no branch atual (`develop_natan` sem commits à frente do base, working tree limpo) devolve `no_changes`; o sucesso só aparece com alteração local.
- O quirk de `generate_issue` (sucesso com placeholders em falha de IA) foi apenas tipado.
- `run_check` com `base` inválido devolveu `status: "success"` vazio (sem erro), então o envelope de exceção de 4 chaves ficou só tipado, sem fixture.
- Nada foi commitado (`git add`/`commit`/`push` não executados — regra do CLAUDE.md).
