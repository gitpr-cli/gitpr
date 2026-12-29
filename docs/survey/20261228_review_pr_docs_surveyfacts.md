# Survey — Reescrita da documentação do `gitpr review-pr` (5 idiomas) + correções vizinhas

- **Data:** 2026-12-28
- **Branch:** `develop_natan`
- **Task:** `review_pr_docs`
- **Argumento original:** "Verifique o subcomando review-pr, pois ele existe mas não tem nenhuma documentação, apos a o levantamento prepare a sua documentação e salve em docs/ nos idiomas suportados"

## 1. Contexto e premissa

A premissa de que `review-pr` não tem documentação está **invertida**. `docs/review-pr.{md,pt_br,pt_pt,es_es,fr_fr}.md` existem (229 linhas cada; inglês rastreado desde `a8a7770`, 2026-09-17; traduções em `8cdd1fc`, 2026-10-31) e estão linkados em `README` ×5, `docs/ARCHITECTURE` ×5 (§22) e `docs/reports/relatorio_estado_v0.0.28.md` (§26). O problema real é que os cinco arquivos estão **desatualizados**: foram escritos antes de baseline (2026-10-10), policy packs (2026-10-10), risk scoring (2026-10-08), credenciais SCM por forge (2026-11-07) e thresholds map-reduce por provider (2026-11-12).

## 2. Decisões das 3 rodadas de grill

| Rodada | Pergunta | Decisão |
|--------|----------|---------|
| R1 | Ação | Reescrever `docs/review-pr.{md,pt_br,pt_pt,es_es,fr_fr}.md` em lugar (não criar slug novo), preservando estrutura e paridade de 5 idiomas |
| R2-Q1 | Estrutura | Reescrever na estrutura atual: manter H1 + intro + esqueleto 1–8, reescrever seção a seção, inserir novas seções onde couber, adicionar `Related Documentation` final |
| R2-Q2 | Cross-links | Adicionar `## N. Related Documentation` final com 9 links relativos (baseline-suppressions, policy-packs, risk-scoring, scm-multiforge, map-reduce-diff, code-review-ia, fix-command, mcp-integration, smart-excludes) substituindo a `> Note:` final |
| R2-Q3 | Docs vizinhos | Corrigir `risk-scoring` (linhas 13 e 87, flag inexistente `--review-pr` → `review-pr`), `ARCHITECTURE` (linha 32, Azure DevOps listado como suportado), `baseline-suppressions` (linha 70, célula ambígua/incorreta) — ×5 idiomas; extensão aprovada: `README` ×4 (linha 148/149, remover `, Azure DevOps` do bullet do review-pr; fr não cita forges) |
| R2-Q4 | Comportamento do comentário | Documentar o gap em nota (sem mudança de código): comentário leva só alertas anotados `[status]` + review + rodapé; não leva seção de risco, `🧾 Baseline:`, warnings nem `🧭 Policy:` |
| R3-Q1 | Árvore local | Documentar o comportamento real: sem checkout/fetch e o diff vem da API, mas o motor compartilhado `generate_pr_content("review", …)` chama `get_changed_docs_list()` → `git diff --name-only HEAD --` local, imprime `📄 N documentation file(s) excluded from diff (Smart Excludes).` + `📚 Learn more: ...smart-excludes` e injeta os `.md` locais na instrução do sistema; o contexto de risco da IA usa `include_history=False` |
| Verdade | — | Código e testes vencem; sem mudança em código/templates/testes; nenhum `git add/commit/push` |

### Retomada após interrupção (sessão 2 — "Verifique a tarefa anterior")

| Rodada | Pergunta | Decisão |
|--------|----------|---------|
| R1 (sessão 2) | Escopo | Retomar e concluir a tarefa anterior a partir de onde parou (manter o EN já escrito; não recomeçar) |
| R2 (sessão 2) | `.github/workflows/pr-review.yml` | Incluir na tarefa a mudança já presente na árvore de trabalho (`provider: 'gemini'` → `'deepseek'`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY`); `action.yml:69-70` já suporta ambos os providers — mudança válida |
| R2b (sessão 2) | Docs `testing-and-ci` | Atualizar os 5 idiomas (`docs/testing-and-ci.{md,pt_br,pt_pt,es_es,fr_fr}.md`, linhas 43 e 47): `gemini` → `deepseek`, `GEMINI_API_KEY` → `DEEPSEEK_API_KEY`; exemplos genéricos de `docs/check-ci.*` e `docs/providers-ia.*` não mudam |
| R3 (sessão 2) | Line endings | Restaurar CRLF em `docs/review-pr.md` e gravar as 4 traduções em CRLF (padrão dos irmãos; git avisava "LF will be replaced by CRLF") |

## 3. Discrepâncias — doc atual × código/testes

| # | Local no doc antigo | O que o doc diz | O que o código/testes dizem (fonte) |
|---|---------------------|-----------------|--------------------------------------|
| 1 | `docs/review-pr.md:32` (Forge) | "GitHub, GitLab, Bitbucket, Azure DevOps" | Azure recusado: `supports_reviewable_diff = False` (`src/infrastructure/scm/azure_devops_provider.py:96`; gate em `src/review/remote_pr.py`) |
| 2 | `docs/review-pr.md:36` (Local tree) | "Never read, never checked for unstaged files, never modified" | Sem checkout/fetch e diff da API, **mas** `generate_pr_content("review", …)` chama `get_changed_docs_list()` → `git diff --name-only HEAD --` local (`src/core.py:650-694`, chamada em `src/core.py:1392-1435`), imprime `📄 N documentation file(s) excluded from diff (Smart Excludes).` e injeta os nomes dos `.md` locais na instrução do sistema; contexto de risco da IA usa `include_history=False` (`src/core.py:1343-1360`) |
| 3 | `docs/review-pr.md:37` (Exit code 1) | Lista incompleta | Exit 1 também para `PolicyError`, `BaselineError`, `ScmProviderError`, remote não resolvido e falha de `add_comment` (`src/main.py:6051-6267`, `12201+`) |
| 4 | `docs/review-pr.md` §2.2 normalização | Tabela sem `collapse_binary_hunks` | `filter_excluded_sections` sempre aplica `collapse_binary_hunks` (`src/review/diff_normalizer.py`) |
| 5 | `docs/review-pr.md` §2.4 cache scope | Só `::diff-source::pr-123` | A chave inclui também `policy.cache_scope()` = `::policy::<name>@<version>::<checksum>` quando pack ativo (`src/core.py:1291-1464`, `src/domain/policy/policy_types.py:181-196`) |
| 6 | `docs/review-pr.md:100` (GitHub) | `GET /repos/{owner}/{repo}/pulls/{n}/files` com `Accept: application/vnd.github.diff` | `GET /repos/{owner}/{repo}/pulls/{n}` com `Accept: application/vnd.github.v3.diff` (`src/infrastructure/scm/github_provider.py`) |
| 7 | `docs/review-pr.md` §4 (sem baseline/policy) | Nada sobre policy/baseline | `_resolve_policy_or_die()` antes de tudo (`src/main.py:525-573`); `load_baseline(required=True)` antes da rede (`src/application/use_cases/baseline_gate.py:96-350`); alertas anotados `[new]`/`[existing]`/…; `🧾 Baseline:` no relatório (`src/main.py:681-693`) |
| 8 | `docs/review-pr.md` §4 (sem risco) | Nada sobre risk assessment | Seção `## ⚡ Risk Assessment` no `.txt` (`src/main.py:6051-6267`, `src/domain/risk/risk_explanation.py:28-61`); `GITPR_RISK_INCLUDE_IN_REVIEW` default true |
| 9 | `docs/review-pr.md:132` | "Nothing else is printed" | Também imprime `🧭 Policy:`, `🧾 Baseline:`, `⚠️  {warning}`, `📄 N documentation file(s)...`, `📚 Learn more:`, `📦 Huge diff detected!...`, `⚡ Response retrieved from local cache.`, `🧠 File … found and loaded!`, veredito do linter e `✅ Code Review successfully generated` |
| 10 | `docs/review-pr.md` §4.2 tabela de rejeições | 8 mensagens | Faltam: `PolicyError`, baseline inutilizável, `Could not read pull request #{n}: {error}`, `Could not fetch the diff of pull request #{n}: {error}`, truncated do GitLab, `Every file ... matches the smart excludes`, `The AI returned no review`, `Could not post...` (via ScmProviderError) |
| 11 | `docs/review-pr.md:153` | Warnings "published inside the comment" | Warnings só no terminal (`click.secho(f"⚠️  {warning}", fg="yellow")` em `src/main.py`); comentário não tem warnings (`build_comment_body` em `src/review/remote_pr.py`) |
| 12 | `docs/review-pr.md` §5 rodapé | Versão de exemplo `1.1.0` | Rodapé usa `__version__` atual = `1.10.1` (`src/updater.py`) |
| 13 | `docs/review-pr.md:190` | "file and comment can never read differently" | Falso: comentário não tem risk section, `🧾 Baseline:`, warnings nem `🧭 Policy:`; só alertas anotados + review + rodapé (`src/review/remote_pr.py` `build_comment_body`; teste `tests/integration/test_baseline_effect_on_review_linter_risk.py`) |
| 14 | `docs/review-pr.md:194` | Falha do comentário mantém o review gerado | `add_comment` propaga antes do retorno de `review_remote_pr`; a CLI sai com 1 **sem gravar `.txt`** (render só ocorre depois; `tests/review/test_remote_pr.py` `test_a_forge_error_while_posting_propagates`) |
| 15 | `docs/review-pr.md` §8 (env vars) | 3 variáveis legadas `GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN_ENCRYPTED`, `GITPR_SCM_BASE_URL` como ativas | Aposentadas e migradas uma vez (`src/scm_settings.py` `migrate_legacy_scm_config`); slots por forge `GITHUB_/GITLAB_/BITBUCKET_/AZURE_DEVOPS_TOKEN_ENCRYPTED`, `*_BASE_URL`, `GITPR_SCM_TOKEN` global, extras `GITPR_SCM_ORGANIZATION`/`GITPR_SCM_PROJECT`/`GITPR_SCM_USERNAME`, `scm.provider` no `.gitpr/conf/gitpr.config.yml` |
| 16 | `docs/review-pr.md` §7 (MCP) | Sem detalhe de erros/gate | `review_remote_pr` 14ª tool read-only; erros `_resolve_scm_target`; baseline gate roda dentro do use case; policy não é resolvida no MCP (`src/mcp_server.py:1053-1180`) |
| 17 | `docs/review-pr.md` §6 skill | Só `.gitpr.review.md` | `get_skill_context("review")` tenta `.gitpr.<type>.md`, depois `.gitpr.md`, e anexa `policy.skill_context_for("review")` (`src/core.py:1022-1094`) |
| 18 | `docs/risk-scoring.md:13,87` | `--review-pr` | Subcomando é `gitpr review-pr` (não existe flag `--review-pr`) |
| 19 | `docs/ARCHITECTURE.md:32` | `(GitHub, GitLab, Bitbucket, Azure DevOps)` no review-pr | Azure é recusado (ver #1) |
| 20 | `docs/baseline-suppressions.md:70` | Célula imprecisa sobre anotação no review-pr | Policy e baseline são resolvidos; alertas anotados no relatório **e** no comentário; só findings novos pontuam risco; não-bloqueantes como evidência zero-point; baseline inutilizável = exit 1 |

## 4. Fatos verificados (detalhe)

Ver `docs/plans/develop_natan/20261228_review_pr_docs_plansfacts.md` § "Fatos verificados" — resumo:

- CLI `src/main.py:6051-6267` (comando, opções, ordem de resolução, mensagens, gravação do `.txt`, risco), `src/main.py:12201+` (`_resolve_scm_context`), `src/main.py:525-573` (`_resolve_policy_or_die`), `src/main.py:681-693` (`_print_baseline_line`).
- Use case `src/review/remote_pr.py` (pipeline completo, mensagens de erro/warning, `build_comment_body`, `ReviewPrError`, `_OPEN_STATES`, `_chunk_count`).
- Render `src/review/render.py` (`compose_review_content`, `render_review_result`).
- Baseline gate `src/application/use_cases/baseline_gate.py:96-350`; status `src/domain/baseline/baseline_types.py:23-35`.
- Policy `src/domain/policy/policy_types.py:181-196`; risco `src/application/use_cases/calculate_risk.py:27-48`, `src/domain/risk/risk_explanation.py:28-61`.
- Motor `src/core.py:650-694`, `698-707`, `1022-1094`, `1291-1464`, `1470-1560`; `src/config.py:267-297`.
- SCM `src/scm_settings.py`, `src/infrastructure/scm/{github,gitlab,bitbucket,azure_devops}_provider.py`, `base.py:211`.
- MCP `src/mcp_server.py:1053-1195`.
- Testes `tests/review/test_remote_pr.py`, `tests/review/test_review_pr_cli.py`, `tests/integration/test_baseline_effect_on_review_linter_risk.py`, `tests/integration/test_baseline_exit_code_contract.py`, `tests/unit/test_docs_translation_parity.py`, `tests/test_doc_links.py`.

## 5. Achados fora de escopo

- `src/config_schema.py:881` (texto de ajuda do schema) ainda cita `--review-pr` — não alterado (sem mudança de código nesta task); registrar como próximo passo.
- `docs/adr/0006-review-pr-subcommand.md` e `docs/adr/0011-risk-scoring-domain-structure.md` mantêm `--review-pr` por serem registro histórico — não alterados.
- `docs/plans/` históricos mantêm referências antigas — não alterados.
- `.gitpr/reports/pr_desc/develop_natan_20261226211036_PR_DESC.md` e `.gitpr/reports/review/` (untracked, contém fix-pin-mcp-lt2_*_PR_REVIEW.md) — intactos.
- Quebra de linha: `docs/review-pr*.md`, `docs/risk-scoring*.md`, `docs/baseline-suppressions*.md` são CRLF; `docs/ARCHITECTURE*.md` são LF — preservados. `docs/testing-and-ci*.md` são LF e `README*.md` são CRLF — preservados nas edições. Na retomada, `docs/review-pr.md` (escrito em LF na sessão anterior) foi convertido a CRLF junto com as 4 traduções novas.
- `.github/workflows/pr-review.yml` já estava modificado na árvore de trabalho (fora do trabalho anterior): `provider: 'gemini'` → `'deepseek'`, `api-key: ${{ secrets.GEMINI_API_KEY }}` → `${{ secrets.DEEPSEEK_API_KEY }}`. Incluído na tarefa por decisão da sessão 2; `action.yml:69-70` já mapeia `GEMINI_API_KEY`/`DEEPSEEK_API_KEY` conforme `inputs.provider`. `docs/testing-and-ci.*` (×5) atualizado para refletir o workflow.
