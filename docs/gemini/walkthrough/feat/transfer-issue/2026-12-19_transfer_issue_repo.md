# Walkthrough — Transferência de Issue para Outro Repositório

## Resumo das alterações
- **Providers SCM**:
  - `GitHubProvider`: listagem de repositórios não arquivados do mesmo owner com permissão de escrita/triage, transferência via GraphQL `transferIssue` (`createLabelsIfMissing: true`) e `closing_line_for_url` (`close <url>`).
  - `GitLabProvider`: listagem de projetos acessíveis não arquivados (mesmo namespace primeiro), transferência via REST `POST /projects/:id/issues/:issue_iid/move` e `closing_line_for_url` (`Closes <url>`).
  - `BitbucketProvider` e `AzureDevOpsProvider`: levantam `ScmNotSupportedError` (Bitbucket não possui endpoint nativo; Azure DevOps não suporta issues no GitPR).
- **Configuração**: Adicionado `GITPR_ISSUE_TRANSFER` (`default="false"`, opt-in) na categoria `issue` de `src/config_schema.py` e helper `issue_transfer_enabled()` em `src/config.py`.
- **Auto-close**: Adicionado `origin_repo` opcional em `RegisteredIssue`, ajustado `resolve_close_issue.py` para verificar no repositório destino e emitir a URL completa quando transferida, e atualizado `insert_close_line.py` para evitar duplicação de URL.
- **TUI**: Criada `TransferIssueScreen` em `src/ui/transfer_issue_screen.py` e integrada em `IssueApp` após F3 criar a issue.

## Validação
- `python -m pytest tests/test_transfer_issue.py tests/issue_autoclose/ tests/test_config_issue_autoclose.py -v`: **153 passed, 86 subtests passed in 14.49s**.
