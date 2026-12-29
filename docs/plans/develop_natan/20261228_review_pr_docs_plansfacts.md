# Plano — Reescrita da documentação do `gitpr review-pr` (5 idiomas) + correções vizinhas

- **Data:** 2026-12-28
- **Branch:** `develop_natan`
- **Tarefa:** `review_pr_docs`
- **Origem:** `/grill-with-docs` — "Verifique o subcomando review-pr, pois ele existe mas não tem nenhuma documentação, apos a o levantamento prepare a sua documentação e salve em docs/ nos idiomas suportados"

## Contexto

O levantamento mostrou que `docs/review-pr.{md,pt_br,pt_pt,es_es,fr_fr}.md` **já existe** (229 linhas cada, rastreado desde `a8a7770` 2026-09-17; traduções em `8cdd1fc` 2026-10-31, linkado em README ×5, ARCHITECTURE ×5 §22 e relatório v0.0.28 §26), mas está **desatualizado** — foi escrito antes de baseline (2026-10-10), policy packs (2026-10-10), risk scoring (2026-10-08), credenciais SCM por forge (2026-11-07) e thresholds map-reduce por provider (2026-11-12). Objetivo: reescrever os 5 arquivos em lugar com o comportamento verificado no código/testes, adicionar cross-links e corrigir docs vizinhos que afirmam coisas falsas sobre `review-pr`. Nenhuma mudança de código/templates.

## Decisões do grill (rodadas 1–3)

- **R1 — ação:** reescrever `docs/review-pr.{md,pt_br,pt_pt,es_es,fr_fr}.md` em lugar (não criar slug novo), mantendo estrutura e paridade estrutural nos 5 idiomas.
- **R2-Q1 — estrutura:** manter H1 + intro + esqueleto de seções, reescrever a prosa seção a seção, inserir novas seções onde couber e adicionar `Related Documentation` final.
- **R2-Q2 — cross-links:** adicionar `## N. Related Documentation` final com links relativos para os docs traduzidos: `baseline-suppressions`, `policy-packs`, `risk-scoring`, `scm-multiforge`, `map-reduce-diff`, `code-review-ia`, `fix-command`, `mcp-integration`, `smart-excludes`; substitui a `> Note:` final externa.
- **R2-Q3 — docs vizinhos:** corrigir 3 docs ×5 idiomas: `risk-scoring.*` (flag inexistente `--review-pr`, linhas 13 e 87), `ARCHITECTURE.*` linha 32 (lista Azure DevOps como suportado no review-pr — falso), `baseline-suppressions.*` linha 70 (texto ambíguo/incorreto). Extensão da mesma classe: README ×4 (en, pt_br, pt_pt, es_es; fr não cita forges) linha 148/149 lista Azure DevOps no bullet do review-pr.
- **R2-Q4 — comportamento do comentário:** documentar o comportamento atual com nota explícita do gap (comentário não leva seção de risco, linha `🧾 Baseline:`, warnings nem `🧭 Policy:`; leva alertas anotados `[status]` + review + rodapé). Sem mudança de código.
- **R3-Q1 — árvore local:** documentar o comportamento real: não há checkout/fetch e o diff vem da API, porém o motor compartilhado (`generate_pr_content` com `action_type="review"`) chama `get_changed_docs_list()` → `git diff --name-only HEAD --` local, imprime `📄 N documentation file(s) excluded from diff (Smart Excludes).` + `📚 Learn more: ...smart-excludes` e injeta os nomes dos `.md` locais na instrução do sistema; o contexto de risco da IA usa `include_history=False`.
- **Verdade:** código e testes vencem; sem código/templates; nenhum `git add/commit/push`; não tocar `.gitpr/reports/pr_desc/...` nem `.gitpr/reports/review/` (untracked pré-existentes).

## Retomada após interrupção (sessão 2 — `/grill-with-docs "Verifique a tarefa anterior"`)

A tarefa anterior foi interrompida depois de escrever o novo `docs/review-pr.md` (gravado em LF) e os arquivos de plano/survey. Na retomada, o estado foi verificado e decidido:

- **R1 — escopo:** retomar e concluir a partir de onde parou (manter o EN já escrito; não recomeçar do zero).
- **R2 — `.github/workflows/pr-review.yml`:** incluir na tarefa a mudança já presente na árvore de trabalho (`provider: 'gemini'` → `'deepseek'`, `api-key: ${{ secrets.GEMINI_API_KEY }}` → `DEEPSEEK_API_KEY`); `action.yml:69-70` já suporta ambos os providers. Registrar no relatório de conclusão.
- **R2b — docs `testing-and-ci`:** atualizar os 5 idiomas (`docs/testing-and-ci.{md,pt_br,pt_pt,es_es,fr_fr}.md`, linhas 43 e 47): `gemini` → `deepseek` e `GEMINI_API_KEY` → `DEEPSEEK_API_KEY`, mantendo estrutura/paridade. Os exemplos genéricos de `docs/check-ci.*` e `docs/providers-ia.*` permanecem válidos (não descrevem o workflow).
- **R3 — line endings:** restaurar CRLF em `docs/review-pr.md` e gravar as 4 traduções em CRLF (padrão dos irmãos; o git avisava "LF will be replaced by CRLF"). Novos arquivos de plano/survey/relatório seguem LF.

**Estado final (concluído):** 5 `docs/review-pr.*` reescritos em CRLF com assinatura estrutural idêntica (29 headings, 106 linhas `|`, 11 bullets, 18 linhas de cerca = 9 blocos); docs vizinhos corrigidos (risk-scoring ×5, ARCHITECTURE ×5, baseline-suppressions ×5, README ×4, testing-and-ci ×5); testes de paridade, links, i18n e versão verdes; `git diff --check` limpo; nenhum `git add/commit/push`.

## Fatos verificados (base do texto)

### Comando CLI (`src/main.py:6051-6267`, `12201+`, `525-573`, `681-693`)

- `@cli.command("review-pr")`, epilog `get_doc_url("review-pr.md")`, `-h/--help`; argumento `pr_number` int metavar `<number>`; `--provider <name>` (help: "Forces the AI provider for this run (gemini, deepseek or ollama)."); `--post-comment` flag ("Publishes the review as a comment on the pull request. Without it the forge is never written to.").
- Ordem: `_resolve_policy_or_die()` → `PolicyError` = `❌ {error}` stderr + Exit 1; se política ativa imprime `🧭 Policy: {name}@{version}` azul → `_resolve_scm_context()` (sem origin: `❌ Remote repository not identified to create the pull request via API.` vermelho; warnings de `get_scm_settings` em amarelo; `ValueError`/`ScmProviderError`: `⚠️ {e}` vermelho e Exit 1) → `active_provider = ai_provider or get_ai_provider()` → `review_remote_pr(...)`; `ReviewPrError`/`BaselineError`/`ScmProviderError` = `❌ {exc}` stderr + Exit 1.
- Sucesso: warnings `⚠️  {warning}` amarelo; `safe_branch_name = (head_branch or f"pr-{pr_number}").replace("/","-").replace("\\","-")`; `resolve_output_path("OUTPUT_FILE_NAME_REVIEW", "{branch}_{datetime}_PR_REVIEW.txt", ...)` (nome simples → `<cwd>/.gitpr/reports/review/` via `_OUTPUT_FOLDER_MAP` em `src/core.py:698-707`); `_print_baseline_line(compared)` → `🧾 Baseline: ...` azul dim; risco: se `risk_scoring_in_review_enabled()` (env `GITPR_RISK_INCLUDE_IN_REVIEW`, default true): `execute_calculate_risk(result.diff_source, findings=new_findings(compared) if compared else None)` (default `include_history=True`), `attach_informational_evidence(r_risk, compared)` se compared, `risk_section = format_risk_review_section(r_risk)` com prefixo `**{status_line(compared)}**\n\n`; exceção → `risk_section=None` silencioso; `render_review_result(..., risk_assessment_text=risk_section)` imprime veredito (`⚠️ Attention! Found {count} alerts in the Linter rules.` amarelo / `✅ Local Linter passed with no rule violations!` verde), compõe, grava e imprime `\n✅ Code Review successfully generated: '{output_filename}'`.

### Use case (`src/review/remote_pr.py`)

- `load_baseline(required=True)` antes da rede (BaselineError se `.gitpr/baseline.json` existe e não aplica ou overrides malformados; warning de checksum divergente quando guarda desligada: `{path} does not match its own checksum and was applied anyway because GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH is off.`; `gate.warnings` entram em `warnings`).
- Capability gate `supports_reviewable_diff` (False em Azure, `azure_devops_provider.py:96`) → mensagem atual de §6.2; `get_pull_request` (404/401-403/outras: `Could not read pull request #{n}: {error}`); estados abertos `("open","opened","active")` (Bitbucket OPEN case-folded; sem state = passa); `get_pull_request_diff` erro: `Could not fetch the diff of pull request #{n}: {error}`; `normalize_newlines`; vazio; `is_reviewable_diff`; smart excludes (`filter_excluded_sections`, sempre aplica `collapse_binary_hunks`) com warning `{count} file(s) skipped...`; vazio após filtro.
- `DiffSource(origin=REMOTE_PR, identifier=f"pr-{n}", pr_number, repo_ref, base_branch=pr.target_branch, head_branch=pr.source_branch)`; `cache_scope` = `::diff-source::pr-{n}` (`src/review/diff_source.py:64`); `generate_pr_content("review","review", diff_text, ai_provider, cache_scope=..., store_diff=True)`: chave MD5 = `prompt + cache_scope + policy.cache_scope()` (`::policy::<name>@<version>::<checksum>` quando pack ativo), `advanced` model, skill `.gitpr.review.md` + policy `skill_context_for("review")` (`core.py:1022-1094`, imprime `🧠 File ... (Skill) found and loaded!` quando arquivo existe), contexto de risco da IA com `include_history=False` (`core.py:1343-1360`), docs locais (`core.py:1392-1435`), cache hit `⚡ Response retrieved from local cache.` (`core.py:1438-1451`), chunking com `get_map_reduce_thresholds(provider)` e, se >1 chunk, `📦 Huge diff detected! Processing in {count} batches (Map-Reduce)...` + linha `📚`; diff gravado no cache (`store_diff=True`), arquivado sob repo + branch atual.
- Pós-IA: review vazio → erro; `parse_diff_and_lint(diff_text, skip_external=True, findings_out=linted)` (só YAML, bridges externos fora); `compared = classify_findings_for_gate(linted, gate) if gate.is_active and linted else []`; se compared: `annotate_alerts(linter_results, alert_status_index(compared))` prefixando `[{status.value}] ` (status: `new`, `existing`, `resolved`, `ignored`, `accepted_debt`; linha desconhecida fica intacta); `_chunk_count` usa `get_map_reduce_thresholds()` sem provider (genéricos) e exceção → 1; warning `Large diff: processed in {count} batches (map-reduce).`; se `post_comment`: `build_comment_body(review, linter_results, ai_provider)` = `compose_review_content(review, linter_results)` (sem risk) + `\n\n---\n\n` + rodapé localizado `*Automated review by GitPR {__version__} — AI provider: {Provider}. AI-generated content: verify before acting on it.*` + `\n` (versão atual 1.10.1; provider capitalizado); `add_comment`; `comment_posted=True`; warning `Review published as a comment on pull request #{n}.`. Falha do `add_comment` propaga `ScmProviderError` → CLI Exit 1 **sem gravar `.txt`** (render só ocorre depois do retorno de `review_remote_pr`).
- `ReviewRemotePrResult(pr_number, pr_url, review, diff_source, linter_results, warnings, comment_posted, compared)`.
- `build_comment_body`: comentário NÃO tem seção de risco, `🧾 Baseline:`, warnings, `🧭 Policy:`, SHA. Alerts no comentário carregam `[status]` (teste `tests/integration/test_baseline_effect_on_review_linter_risk.py`).

### Baseline/policy/risk (`src/application/use_cases/baseline_gate.py:96-350`, `calculate_risk.py:27+`, `src/domain/risk/risk_explanation.py:28-61`, `src/domain/policy/policy_types.py:181-196`)

- `status_line`: `Baseline: {n} new, {n} existing, ...` ordem new, existing, resolved, ignored, accepted_debt (só não-zero), localizado via `__()`.
- `new_findings` = itens `is_blocking`; `attach_informational_evidence` acrescenta evidência zero-point dos não-bloqueantes por arquivo.
- Seção `## ⚡ Risk Assessment` (nível, score `x/100 (vN)`, top fatores, arquivos críticos, aviso sem testes, signal notices); no `.txt` fica antes dos alertas; só arquivo, nunca comentário.
- Settings: baseline `GITPR_BASELINE_ENABLED` (true), `GITPR_BASELINE_PATH`, `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` (true), `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` (true); policy `GITPR_POLICY_ENABLED` (true), `GITPR_POLICY_CONTEXT_MAX_CHARACTERS`; risk `GITPR_RISK_INCLUDE_IN_REVIEW` (true); map-reduce `GITPR_MAP_REDUCE_MAX_TOKENS[_<PROVIDER>]` (90000), `GITPR_MAP_REDUCE_MAX_PART_TOKENS[_<PROVIDER>]` (50000).

### Forges/SCM (`src/infrastructure/scm/*_provider.py`, `src/scm_settings.py`)

- GitHub: `GET /repos/{owner}/{repo}/pulls/{n}` com `Accept: application/vnd.github.v3.diff` (corrige `/files` + `application/vnd.github.diff` do doc).
- GitLab: `GET merge_requests/{id}/changes`, headers sintetizados, `overflow: true` → `GitLab truncated the diff of merge request !{pr_id} (it exceeds the API size limit). Review it locally instead.`
- Bitbucket: `GET pullrequests/{pr_id}/diff` com `Accept: text/plain`.
- Azure: recusado por `supports_reviewable_diff=False`.
- Credenciais (§10): ordem `scm.provider` em `.gitpr/conf/gitpr.config.yml` → detecção pelo remote (`gitlab`, `bitbucket`, `dev.azure.com`/`visualstudio.com`, `github`; outro host cai em `github` com warning em toda execução até `gitpr --init` gravar override; sem remote tem erro próprio); slots `GITHUB_TOKEN_ENCRYPTED`, `GITLAB_TOKEN_ENCRYPTED`, `BITBUCKET_TOKEN_ENCRYPTED`, `AZURE_DEVOPS_TOKEN_ENCRYPTED` (+ `*_BASE_URL`); `GITPR_SCM_TOKEN` cru global tentado primeiro; extras `GITPR_SCM_ORGANIZATION`, `GITPR_SCM_PROJECT`, `GITPR_SCM_USERNAME`; legados `GITPR_SCM_PROVIDER`/`GITPR_SCM_TOKEN_ENCRYPTED`/`GITPR_SCM_BASE_URL` migrados uma vez para o slot da forge que nomeiam (não sobrescreve slot existente, remove linhas antigas, degrada para env do processo se `.env` não escrever); nenhum leitor usa legado. Azure fail-fast exige org/project; Bitbucket exige username.

### MCP (`src/mcp_server.py:1053-1180`, 14ª tool `review_remote_pr`)

- `review_remote_pr(pr_number: str, provider: str = "")`, read-only (`readOnlyHint=True`), sem `post_comment`; `'{pr_number}' is not a pull request number.`; `_resolve_scm_target` erros: `Remote repository not identified. Run 'gitpr --init' to configure the SCM forge.` e `No {provider} token is configured for this repository. Run 'gitpr --init' here to add one.`; não chama `_resolve_policy_or_die` (sem anúncio/resolução de policy no MCP), mas o baseline gate roda dentro do use case (`BaselineError` → JSON `{"status":"error","message":...}` + traceback stderr); `ReviewPrError` → JSON de erro; outro `Exception` → traceback stderr + JSON de erro; sucesso: `{"status","pr_number","pr_url","head_branch","base_branch","origin","linter","warnings","review"}`; sem `.txt`, sem risk section, sem linhas de terminal; `linter` traz alertas anotados.

## Estrutura proposta dos 5 `docs/review-pr.*` (mesma em todos os idiomas)

1. `## 1. Overview` / `### 1.1 Command Reference — gitpr review-pr` (tabelas de opções e características corrigidas; "Local tree" real e exit codes completos).
2. `## 2. What a Remote Review Is` (2.1 diff da API; 2.2 normalização incl. `collapse_binary_hunks`; 2.3 smart excludes em Python; 2.4 cache scope `::diff-source::pr-N` + policy scope; 2.5 diff gravado para `gitpr fix`).
3. `## 3. Which Forges Can Be Reviewed` (+ 3.1 GitLab headers; GitHub endpoint corrigido; Bitbucket; Azure recusado).
4. `## 4. Policy and Baseline` — NOVA (4.1 policy resolvida no CLI; 4.2 baseline gate antes da rede; 4.3 alertas anotados `[status]` e linha `🧾 Baseline:`).
5. `## 5. Risk Assessment` — NOVA (5.1 seção no `.txt`; 5.2 contexto no prompt da IA com `include_history=False`; 5.3 fora do comentário).
6. `## 6. The Report, Warnings and Failures` (6.1 relatório + o que é/não é impresso; 6.2 tabela de rejeições completa; 6.3 warnings corrigidos; 6.4 falha não grava nada, sem retry; falha do comentário = sem `.txt`).
7. `## 7. Publishing — --post-comment` (sempre novo comentário; corpo = alertas anotados + review + rodapé; rodapé versão 1.10.1; nota do gap; sem SHA; falhas).
8. `## 8. Skill Template — .gitpr.review.md` (skill compartilhada + policy context; fallback `.gitpr.md`; sem skill específica remota).
9. `## 9. MCP Integration` (tool 14, read-only, JSON de sucesso/erro, erros do `_resolve_scm_target`, baseline gate aplica, policy não resolvida no MCP, sem arquivo/risk/linhas).
10. `## 10. Environment Variables` (credenciais por forge + `scm.provider` + `GITPR_SCM_TOKEN` + extras + migração de legados; `OUTPUT_FILE_NAME_REVIEW`, `DEFAULT_AI_PROVIDER`, `GITPR_SKIP_SMART_EXCLUDES`; baseline; policy; risk; map-reduce).
11. `## 11. Related Documentation` (9 bullets de links relativos para docs traduzidos).

## Arquivos a editar

1. `docs/review-pr.{md,pt_br.md,pt_pt.md,es_es.md,fr_fr.md}` — reescrita completa (CRLF preservado; assinatura estrutural idêntica entre os 5).
2. `docs/risk-scoring.{md,pt_br.md,pt_pt.md,es_es.md,fr_fr.md}` — linhas 13 e 87: `--review-pr` → `review-pr`.
3. `docs/ARCHITECTURE.{md,pt_br.md,pt_pt.md,es_es.md,fr_fr.md}` — linha 32: remover `, Azure DevOps` do bullet do review-pr.
4. `docs/baseline-suppressions.{md,pt_br.md,pt_pt.md,es_es.md,fr_fr.md}` — linha 70: texto corrigido da linha `gitpr review-pr`.
5. `README.{md,pt_br.md,pt_pt.md,es_es.md}` — linha 148/149: remover `, Azure DevOps` do bullet do review-pr (fr não cita forges).
6. `docs/testing-and-ci.{md,pt_br.md,pt_pt.md,es_es.md,fr_fr.md}` — linhas 43 e 47: `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY` (alinhado ao workflow incluído na tarefa).
7. `.github/workflows/pr-review.yml` — mudança já presente na árvore de trabalho (`provider: 'deepseek'`, `api-key` ← `DEEPSEEK_API_KEY`), validada contra `action.yml:69-70` e incluída na entrega.

## Arquivos a criar

- `docs/plans/develop_natan/20261228_review_pr_docs_plansfacts.md` (este arquivo).
- `docs/survey/20261228_review_pr_docs_surveyfacts.md`.
- `docs/claude-code/reports/develop_natan/2026-12-28_review_pr_docs.md`.

## Verificação

- `PYTHONIOENCODING=utf-8 python -m pytest tests/unit/test_docs_translation_parity.py tests/test_doc_links.py -q` → **17 passed**.
- `PYTHONIOENCODING=utf-8 python -m pytest tests/test_i18n.py tests/unit/test_version_consistency.py -q` → **32 passed**.
- `git diff --check` → limpo (exit 0); `git status` → somente os arquivos esperados (30 modificados + plansfacts/survey untracked + `.gitpr/reports/review/` pré-existente); nada staged.
- `docs/review-pr.*`: sem `--review-pr`, `vnd.github.diff` ou "can never read differently"; "published inside the comment" só na frase negada ("They are **not** published inside the comment"); `GITPR_SCM_PROVIDER` só nas duas menções de migração (§10 bullet + tabela).
- Line endings: `review-pr` ×5 CRLF; `risk-scoring` ×5 CRLF; `baseline-suppressions` ×5 CRLF; `README` ×5 CRLF; `ARCHITECTURE` ×5 LF; `testing-and-ci` ×5 LF.
- Nenhum `git add/commit/push`; links relativos dos docs traduzidos apontam para arquivos traduzidos (coberto por `tests/test_doc_links.py`).

## Fora de escopo / notas

- Sem mudanças em `src/`, `templates/`, `langs/` ou testes.
- `docs/adr/0006-review-pr-subcommand.md` e `docs/adr/0011-*.md` são registro histórico — não alterar.
- `src/config_schema.py:881` menciona `--review-pr` (texto de ajuda do schema) — registrar no survey como próximo passo; não alterar código.
- `.gitpr/reports/pr_desc/develop_natan_20261226211036_PR_DESC.md` e `.gitpr/reports/review/` (untracked) não tocados.
