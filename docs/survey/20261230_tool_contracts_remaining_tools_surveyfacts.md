# Survey — Tools MCP restantes em `extensions/vscode/src/tool_contracts.ts`

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Task:** `tool_contracts_remaining_tools`
- **Argumento original:** "Adicione as outras tools faltantes em extensions\vscode\src\tool_contracts.ts"

## 1. Contexto

`extensions/vscode/src/tool_contracts.ts` cobria só 4 das 18 tools MCP (`review_code`, `generate_pr_description`, `generate_issue`, `run_check`). A extensão e a futura Webview precisam dos contratos TypeScript das outras 14 tools. Todos os handlers do servidor MCP retornam `json.dumps(...)` — nenhuma tool devolve texto puro.

## 2. Fatos levantados (`src/mcp_server.py` e módulos auxiliares)

- `get_git_context()` → `{"branch", "repository"}` (sem `status`; fallbacks `"unknown"` / `"unknown/repo"`).
- `analyze_diff()`, `analyze_unstaged_diff()`, `get_full_diff()` → `{"status":"changes_found","diff"}` | `{"status":"no_changes","message"}`. `get_full_diff` roda `git fetch`.
- `list_unstaged_files()` → todas as chaves sempre presentes: `status` (`changes_found`/`no_changes`), `new`, `modified`, `deleted`, `files:[{path,type}]` (`type`: `new`/`modified`/`deleted`), `total`, `message` (`""` quando há alterações).
- `generate_commit_message(provider, diff_text)` → `success` (`commit_message`, já com trailer de co-autoria), `no_changes`, `error`.
- `full_review(provider, mentor)` → mesmo formato de `review_code` (`review` / `message`).
- `run_linter()` → `no_changes` | `success` com `error_count`, `warning_count`, `errors:string[]`, `warnings:string[]`, `passed` (`error_count === 0`).
- `analyze_blame(file_path, start_line, end_line)` → `success` com `entries: [{hash, info:{author,date,message}, status, reason, raw_date}]` (`status` é classificação da IA, normalmente `ORIGIN`/`REFACTORING`, texto livre; `raw_date` = `info.date`), `no_data`, `error` (`File not found: ...`).
- `list_fix_candidates(finding_id)` → `success` com `finding_count` e `candidates: FixCandidatePayload[]` (`finding_id`, `patch_id`, `file_path`, `line_start`, `line_end`, `severity`, `category`, `message`, `safety`, `safety_reason`, `confidence`, `suggested_test`, `diff` — `diff` vazio quando experimental); `no_data`; `error` (qualquer `FixError`, inclui review em cache ausente / falha de IA). `safety` ∈ `safe`/`review_required`/`experimental` (`PatchSafety` em `src/fix/patch_provenance.py`).
- `review_remote_pr(pr_number, provider)` → `success` com `pr_number:int`, `pr_url`, `head_branch:string|null`, `base_branch:string|null`, `origin` (`DiffOrigin.REMOTE_PR` = `"remote_pr"`), `linter:{errors,warnings}` (strings, possivelmente anotadas com `[status] ` pelo baseline gate), `warnings`, `review`; ou `error` só com `status`+`message` (pr_number inválido, alvo SCM não resolvido, `ReviewPrError`, falha de rede).
- `get_baseline_status()` → `success` com `path, exists, usable, enabled, checksum` (`absent`/`ok`/`divergent`), `settings:{require_checksum_match, allow_local_overrides, configured_path|null}`, `manifest|null` (`schema_version, fingerprint_version, gitpr_version, policy_name, policy_version, created_at, updated_at, entries`), `counts` (chaves de `BaselineStatus`: `new, existing, resolved, ignored, accepted_debt`), `total`, `rules:[{rule_id,count}]`, `decisions:{suppressed, accepted_debt, by_origin, by_scope}`, `debt:{total, undated, overdue:[{fingerprint,rule_id,file_path,line_start,owner|null,due_date|null,reason,origin}]}`, `problems`, `warnings`, `counts_note`; ou `error`. Local, read-only.
- `get_usage_metrics(repo, since, until)` → `success` com `window:{repo,since,until}`, `summary` (`total_events`, `backfilled_events`, `pending_legacy_files`, `disk_usage`, `path`, `db_path`, `exists`), `cost` (`currency`, `models:[{model,provider,tokens,prompt_tokens,completion_tokens,cost:number|null}]`, `total:number|null`, `unpriced`), `token_trend` (`days:[{day,tokens,executions}]`, `total_tokens`, `peak_tokens`, `average_tokens`, `sparkline`), `quality` (`linter:{runs,passed,warnings,pass_rate|null}`, `map_reduce:{answered,chunked,rate|null}`), `latency` (`count`, `average_ms|null`, `median_ms|null`, `p95_ms|null`, `buckets:[{label,min_ms,max_ms|null,count,rate}]`), `modules:[{module,executions,tokens,duration_ms}]`, `modules_unmapped:{executions,tokens}`, `providers`/`models` (`[{provider|model,executions,tokens,duration_ms}]`), `source_note`; ou `error`. Lê `~/.gitpr/metrics/telemetry.db`.
- `publish_pull_request(title, body, base, draft)` → erro precoce `{status:"error", message}` (alvo SCM não resolvido, `BaseBranchError`) | payload completo `{status:"success"|"already_exists"|"needs_push"|"auth_required"|"error", url, number, provider, source_branch, target_branch, http_status, message}` com `warnings:string[]` só quando `resolved_base.warnings` não é vazio. Muta o forge (cria PR) — nunca executar em captura.
- Interfaces locais desatualizadas na extensão: `CommitToolResponse` (`src/commands/commit.ts`), `GitContextResponse` e `PublishPrResponse` (`src/commands/publish_pr.ts`, esta sem `http_status`/`warnings`), tipo inline em `src/test/mcp_client.test.ts`.

## 3. Decisões do grill

| Rodada | Pergunta | Decisão |
|--------|----------|---------|
| Q1 | Escopo da entrega | Tipos das 14 tools + consumidores existentes atualizados + fixtures reais + testes de contrato |
| Q2 | Nomes dos tipos | `<ToolPascal>Response`; mantém os 4 nomes existentes |
| Q3 | Fixtures | Real quando seguro; tools de IA/rede só sem efeito colateral; `publish_pull_request` nunca executada (só tipada); variantes de erro/no_data só se naturais |
| Q4 | Tools de diff | Tipo base `DiffPayloadResponse` + aliases `AnalyzeDiffResponse`, `AnalyzeUnstagedDiffResponse`, `GetFullDiffResponse` |
| Q5 | `full_review` | `FullReviewResponse = ReviewToolResponse` |
| Q6 | Campos livres da IA | `string` (`BlameEntry.status`, fix `severity/category/confidence/suggested_test`, `origin`); enums fechados do código = literal unions (`safety`, `checksum`, `BaselineStatus`) |
| Q7 | Variantes | Tools de diff capturam `no_changes` (árvore limpa) e `changes_found`/`success` (alteração não commitada); demais, estado natural |
| Q8 | `publish_pull_request` | Union: erro precoce `{status:"error", message}` | payload completo com 8 campos + `warnings?` |

## 4. Implementação realizada

- `extensions/vscode/src/tool_contracts.ts`: adicionados `GetGitContextResponse`, `DiffPayloadResponse` (+ aliases), `ListUnstagedFilesResponse` (`UnstagedFileType`, `UnstagedFileEntry`), `GenerateCommitMessageResponse`, `FullReviewResponse`, `RunLinterResponse`, `BlameEntryInfo`/`BlameEntry`/`AnalyzeBlameResponse`, `FixSafety`/`FixCandidatePayload`/`ListFixCandidatesResponse`, `LinterOutput`/`ReviewDiffOrigin`/`ReviewRemotePrResponse`, tipos do baseline (`BaselineStatusKey`, `BaselineChecksumState`, `BaselineSettings`, `BaselineManifest`, `BaselineCounts`, `BaselineRuleCount`, `BaselineDecisions`, `BaselineDebtLine`, `BaselineDebt`, `GetBaselineStatusResponse`), tipos das métricas (`UsageWindow`, `UsageSummary`, `UsageCostModel`, `UsageCost`, `TokenTrendDay`, `TokenTrend`, `UsageLinterQuality`, `UsageMapReduceQuality`, `UsageQuality`, `UsageLatencyBucket`, `UsageLatency`, `UsageModuleRow`, `UsageUnmapped`, `UsageProviderRow`, `UsageModelRow`, `GetUsageMetricsResponse`), `PublishPullRequestPayload`/`PublishPullRequestResponse`.
- Consumidores: `src/commands/commit.ts`, `src/commands/publish_pr.ts` (reexporta `PublishPrResponse = PublishPullRequestResponse`), `src/commands/review.ts` (usa `FullReviewResponse` quando `full`), `src/test/mcp_client.test.ts`.
- Fixtures reais em `extensions/vscode/src/test/fixtures/` (20 arquivos novos), capturadas com `python -m src.mcp_server --tool ...` e sanitizadas via `maskSensitiveText` (compilado em `out/masking.js`).
  - `no_changes` das 7 tools de diff/IA capturados num repositório git temporário limpo (a working tree real não estava limpa — contém as mudanças da task).
  - `changes_found`/`success` das mesmas 7 capturados na working tree real com as alterações não commitadas da task (sem tocar em arquivos rastreados).
  - Estado natural: `get_git_context`, `get_baseline_status.success`, `get_usage_metrics.success`, `analyze_blame.success` (`src/mcp_server.py` linhas 364–376), `list_fix_candidates.success`, `review_remote_pr.error` (`pr_number: "abc"`).
  - `publish_pull_request`: nenhuma execução, nenhuma fixture; coberto por literais tipados no teste.
- `extensions/vscode/src/test/tool_contracts.test.ts`: +13 testes (26 passing no total).
- `extensions/vscode/README.md`: seção de contratos atualizada com as 18 tools e comandos de captura.

## 5. Verificação

- `cd extensions/vscode && npm test` → 26 passing.
- `git status --short` → apenas arquivos esperados; nenhum arquivo rastreado temporário alterado.

## 6. Achados fora de escopo

- `get_usage_metrics` devolve paths absolutos da máquina (`C:\Users\nataniel\.gitpr\metrics` e o caminho do repo no baseline) — não são segredos; mantidos como na resposta real.
- `list_fix_candidates` só devolve `success` quando há review em cache com findings; a variante `no_data`/`error` existiu na tipagem, sem fixture.
- `get_baseline_status` na raiz atual devolve `exists:false`, `manifest:null`, `checksum:"absent"`.
- Nenhum `git add`/`commit`/`push`.
