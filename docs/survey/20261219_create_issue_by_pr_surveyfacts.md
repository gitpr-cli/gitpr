# Survey — Criar Issue a partir de um PR (`gitpr -is --pr`)

- **Branch:** `feat/issue-by-pr`
- **Data:** 2026-12-19
- **Plano de origem:** `docs/plans/feat/issue-by-pr/20261219_create_issue_by_pr.md`

## Contexto da Tarefa

O usuário solicitou a possibilidade de criar uma issue a partir de um Pull Request existente via `gitpr -is --pr {numero_pr}`. Quando o número do PR não for informado (`gitpr -is --pr`), o CLI deve abrir uma interface TUI listando os últimos PRs do repositório atual para seleção.

## Fatos Levantados do Codebase

1. **CLI (`src/main.py`)**
   - Não existia opção `--pr` no comando raiz (apenas `review-pr <number>` como subcomando).
   - O bloco `if issue:` roteia entre `history`, `blame` e `diff`, e executa `check_unstaged_files("issue", ...)` no início.
2. **SCM Providers (`src/infrastructure/scm/`)**
   - Providers existentes: `github_provider.py`, `gitlab_provider.py`, `bitbucket_provider.py`, `azure_devops_provider.py`.
   - `ScmProvider` já expõe `list_pull_requests(repo, state="all", since=None, until=None)`, `get_pull_request(repo, pr_id)` e `get_pull_request_diff(repo, pr_id)`.
   - `PullRequestResult` não possuía `title` nem `description`.
3. **Engine de Issue (`src/issue_engine.py`)**
   - `generate_issue_content(context_text, context_type="diff")` já suporta `diff`, `history` e `blame`, com cache MD5 e Map-Reduce para `diff`.
4. **TUI e Transferência de Issue (`src/ui/issue_app.py`)**
   - `IssueApp.action_create_issue()` já integra `TransferIssueScreen` condicionado a `resolve_issue_transfer_enabled()`.
   - `_finalize_created_issue()` é o único ponto responsável por gravar no **Issue registry** (`.gitpr/conf/issue.yml`), chamado tanto sem transferência quanto após a escolha/execução da transferência.
5. **Glossário (`CONTEXT.md`)**
   - Existe na raiz e define **Issue registry** como o registro local da última issue criada para que o próximo PR ofereça fechamento automático.

## Decisões das Rodadas

| Questão | Decisão |
|---------|---------|
| Q1 — Flag `--pr` e exclusividade | `--pr` opcional (`flag_value=0` abre TUI, `> 0` usa direto, `< 0` erro), exige `-is`, mutuamente exclusiva com `--history` e `--blame`. |
| Q2 — PRs listados na TUI | `state="all"` (mais recentes primeiro), limite inicial de 30 PRs, com filtro/busca local por número, título, branch ou estado. |
| Q3 — Contexto enviado à IA | `context_type="pr"` com metadados + título + descrição do PR + diff (Map-Reduce se o diff exceder o threshold). |
| Q4 — Suporte multi-forge | Via `ScmProvider` com degradação graciosa em `ScmNotSupportedError` ou `not supports_reviewable_diff`. |
| Q5 — Verificação de arquivos não staged | Pular `check_unstaged_files` no modo `--pr`. |
| Q6 — Issue Registry e Transferência | Não gravar no Issue registry (`record_in_registry=False`) no modo `--pr`, mantendo integralmente ativa a transferência de issue (`TransferIssueScreen`). |
