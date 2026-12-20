# Plano de Execução — Criar Issue a partir de um PR (`gitpr -is --pr`)

- **Branch:** `feat/issue-by-pr`
- **Data:** 2026-12-19
- **Origem:** [20261219_create_issue_by_pr.md](file:///c:/Users/nataniel/projetos/pessoal/gitpr_projeto/gitpr/docs/plans/feat/issue-by-pr/20261219_create_issue_by_pr.md)
- **Status:** Entendimento compartilhado confirmado — pronto para implementação

## Escopo e Decisões Confirmadas

1. **CLI (`-is` / `--issue` + `--pr`)**
   - Adicionar opção `--pr` no comando raiz em `src/main.py` com `type=int, is_flag=False, flag_value=0, default=None`.
   - `gitpr -is --pr 42`: usa diretamente o PR `#42`.
   - `gitpr -is --pr` (valor sentinela `0`): abre a TUI de seleção dos últimos PRs do repositório atual.
   - `--pr < 0`: rejeitado com erro explícito.
   - `--pr` sem `-is`/`--issue`: erro amigável indicando que `--pr` exige `-is`/`--issue`.
   - `--pr` combinado com `--history` ou `--blame`: erro explícito de flags mutuamente exclusivas.
   - Atualizar `HELP_MAP` com a entrada `"pr"` e descrição contextual.

2. **Extensão do Contrato SCM (`PullRequestResult`)**
   - Em `src/infrastructure/scm/base.py`, adicionar campos opcionais com default vazio em `PullRequestResult`:
     - `title: str = ""`
     - `description: str = ""`
   - Preencher `title` e `description` nos retornos de `list_pull_requests` / `get_pull_request` dos providers suportados (`github_provider.py`, `gitlab_provider.py`, `bitbucket_provider.py`, e manter compatibilidade em `azure_devops_provider.py`).
   - Degradação graciosa em `ScmNotSupportedError` ou `not provider.supports_reviewable_diff`.

3. **TUI Seletora de PRs (`src/ui/pr_picker_app.py`)**
   - Nova tela/app Textual que lista os PRs mais recentes do repositório (`state="all"`, limite inicial de **30** PRs, mais recentes primeiro).
   - Filtro/busca local por número, título, branch ou estado (`all` / `open` / `merged` / `closed`).
   - Selecionar um PR retorna seu número para o fluxo de geração de issue; `Esc` cancela.
   - Segue os padrões visuais Textual do repositório (`$surface`, `$accent`, footer com bindings, strings via `__()`).

4. **Fluxo de Contexto e Geração por IA (`src/issue_engine.py` + `src/main.py`)**
   - Pular `check_unstaged_files("issue", ...)` quando `--pr` for informado.
   - Resolver SCM provider/repo e validar token **antes** de listar ou buscar o PR (reaproveitando `validate_or_request_scm_token`).
   - Buscar metadados do PR (`get_pull_request`) e diff (`get_pull_request_diff`).
   - Montar o contexto `context_type="pr"` com: número, título, estado, branches (`source_branch -> target_branch`), datas, descrição/body do PR e diff.
   - Em `generate_issue_content(..., context_type="pr")`, usar prompt específico para documentar retroativamente o PR, reaproveitando **Map-Reduce** quando o diff exceder o threshold.

5. **Reaproveitamento do `IssueApp` + Transferência de Issue**
   - Adicionar parâmetro `record_in_registry: bool = True` em `IssueApp.__init__`.
   - No modo `--pr`, instanciar `IssueApp(..., record_in_registry=False)` para **não** gravar em `.gitpr/conf/issue.yml` (evitando que o próximo PR ofereça fechar uma issue criada retroativamente).
   - Manter **integralmente ativa** a funcionalidade recém-criada de transferência de issue (`TransferIssueScreen` acionada via `resolve_issue_transfer_enabled()`): mesmo sem gravar no Issue registry, o usuário pode transferir a issue criada a partir de um PR para outro repositório.

6. **Internacionalização e Testes**
   - Todas as mensagens visíveis ao usuário usando `__()`.
   - Adicionar testes unitários em `tests/` cobrindo:
     - Parsing/validação CLI (`--pr` sem `-is`, `--pr` com `--history`/`--blame`, `--pr` negativo, `--pr 42`, `--pr` sem número).
     - `PullRequestResult` com `title` e `description` nos providers.
     - `generate_issue_content` com `context_type="pr"` (incluindo cache e Map-Reduce).
     - `PrPickerApp` (exibição, filtro, seleção, cancelamento).
     - `IssueApp` com `record_in_registry=False` **com e sem** transferência de issue.
