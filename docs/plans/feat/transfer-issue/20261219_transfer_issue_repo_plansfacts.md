# Plano de Execução — Transferência de Issue para Outro Repositório

- **Data**: 2026-12-19
- **Branch**: `feat/transfer-issue`
- **Task**: `transfer_issue_repo`

## Objetivo

Permitir que usuários do GitPR transfiram uma issue recém-criada via `gitpr -is` para outro repositório no mesmo provider (**GitHub** e **GitLab**), controlado por configuração opt-in (`GITPR_ISSUE_TRANSFER`), com seleção em TUI modal e suporte ao auto-close no PR usando a URL completa da issue transferida.

## Etapas

1. **Contrato SCM (`src/infrastructure/scm/base.py`)**:
   - Adicionar dataclass `TransferTargetRepo`.
   - Adicionar métodos não-abstratos `list_transferable_repos`, `transfer_issue` e `closing_line_for_url` (levantando `ScmNotSupportedError` por padrão).
2. **Providers (`github_provider.py` e `gitlab_provider.py`)**:
   - GitHub: `_graphql`, `list_transferable_repos` (mesmo owner, até 100, não arquivados, excluindo origem), `transfer_issue` (GraphQL `transferIssue`), `closing_line_for_url` (`close {url}`).
   - GitLab: `list_transferable_repos` (mesmo namespace primeiro, depois demais acessíveis, até 100, não arquivados, excluindo origem), `transfer_issue` (REST `POST .../move`), `closing_line_for_url` (`Closes {url}`).
3. **Configuração (`src/config.py`, `src/config_schema.py`)**:
   - Adicionar `GITPR_ISSUE_TRANSFER` (`default="false"`) na categoria `issue` e helper `issue_transfer_enabled()`.
4. **Auto-close (`src/issue_autoclose/`)**:
   - `issue_registry.py`: adicionar campo opcional `origin_repo: str | None = None` em `RegisteredIssue`.
   - `register_created_issue.py`: aceitar `origin_repo=None`.
   - `resolve_close_issue.py`: aceitar registros com `origin_repo == current_repo`, consultar a issue no repo destino e emitir `closing_line_for_url(issue.url)`.
   - `insert_close_line.py`: detectar URL completa além de `#N`.
5. **TUI (`src/ui/transfer_issue_screen.py` e `src/ui/issue_app.py`)**:
   - Criar `TransferIssueScreen(ModalScreen)` com `Select` de repositórios (mesmo owner priorizado) e opção de não transferir.
   - Integrar em `IssueApp.action_create_issue()` após criação bem-sucedida quando `issue_transfer_enabled()` estiver ativo.
6. **Testes e validação**:
   - Testes unitários para providers (GitHub/GitLab/Bitbucket/Azure), `issue_autoclose` (registro, resolução e inserção de URL completa) e modal/fluxo.
