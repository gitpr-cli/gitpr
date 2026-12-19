## Completion Report — Transferência de Issue para Outro Repositório

### What was done
- Verificado suporte a transferência entre repositórios nos 4 providers SCM aceitos pelo GitPR: **GitHub** (GraphQL `transferIssue`, somente mesmo owner/org), **GitLab** (REST `POST /projects/:id/issues/:issue_iid/move`, entre namespaces acessíveis), **Bitbucket Cloud** (sem endpoint nativo) e **Azure DevOps** (sem suporte a issues no GitPR).
- Adicionado dataclass `TransferTargetRepo` e métodos não-abstratos `closing_line_for_url`, `list_transferable_repos` e `transfer_issue` em `src/infrastructure/scm/base.py` (exportando `TransferTargetRepo` em `src/infrastructure/scm/__init__.py`).
- Implementados `list_transferable_repos`, `transfer_issue` e `closing_line_for_url` em `src/infrastructure/scm/github_provider.py` (via GraphQL `transferIssue` + helper `_graphql`) e `src/infrastructure/scm/gitlab_provider.py` (via REST `POST .../move`, ordenando mesmo namespace primeiro).
- Adicionada opção opt-in `GITPR_ISSUE_TRANSFER` (`default="false"`, categoria `"issue"`, `store=STORE_PROJECT`) em `src/config_schema.py`, suporte à chave `issue.transfer_enabled` em `src/project_config.py` (`.gitpr/conf/gitpr.config.yml`, com precedência sobre o fallback global `~/.gitpr/.env`) e helper `issue_transfer_enabled()` em `src/config.py`.
- Adaptado `src/issue_autoclose/` para suportar issues transferidas: `origin_repo` opcional em `RegisteredIssue` (omitido do YAML quando `None` para preservar compatibilidade retroativa), `origin_repo` em `register_created_issue()`, verificação no repo destino + linha de fechamento com URL completa em `resolve_close_issue.py`, e deduplicação por URL completa em `insert_close_line.py`.
- Criada modal Textual `src/ui/transfer_issue_screen.py` (`TransferIssueScreen`) com `Select` priorizando mesmo proprietário (`★`) e opção padrão **"Do not transfer (keep in this repository)"**.
- Integrada a modal em `src/ui/issue_app.py` após a criação bem-sucedida da issue (F3), com degradação segura em caso de provider não suportado ou falha na listagem/transferência.
- Criada suíte de testes unitários `tests/test_transfer_issue.py` e executada junto com `tests/issue_autoclose/` e `tests/test_config_issue_autoclose.py`: **153 passed, 86 subtests passed**.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| `src/infrastructure/scm/base.py` | feat | `TransferTargetRepo` e métodos `closing_line_for_url`, `list_transferable_repos`, `transfer_issue` |
| `src/infrastructure/scm/__init__.py` | feat | Exportação de `TransferTargetRepo` |
| `src/infrastructure/scm/github_provider.py` | feat | Suporte a listagem e transferência via GraphQL `transferIssue` |
| `src/infrastructure/scm/gitlab_provider.py` | feat | Suporte a listagem e transferência via REST `POST .../move` |
| `src/config.py` | feat | Helper `issue_transfer_enabled()` (opt-in, padrão `false`) |
| `src/config_schema.py` | feat | Campo `GITPR_ISSUE_TRANSFER` na categoria `issue` (`store=STORE_PROJECT`) |
| `src/project_config.py` | feat | Leitura/escrita de `issue.transfer_enabled` e `resolve_issue_transfer_enabled()` |
| `src/issue_autoclose/issue_registry.py` | feat | Campo opcional `origin_repo` (omitido do YAML se `None`) |
| `src/issue_autoclose/register_created_issue.py` | feat | Parâmetro opcional `origin_repo` |
| `src/issue_autoclose/resolve_close_issue.py` | feat | Aceitar issue transferida originada no repo atual e emitir URL completa |
| `src/issue_autoclose/insert_close_line.py` | feat | Deduplicação de referências de fechamento por URL completa |
| `src/ui/transfer_issue_screen.py` | feat | Modal Textual `TransferIssueScreen` com `Select` de repositórios |
| `src/ui/issue_app.py` | feat | Integração da transferência após F3 criar a issue e link "Learn more" via `get_doc_url("issue-transfer.md")` |
| `docs/issue-transfer.md`, `docs/issue-transfer.pt_br.md`, `docs/issue-transfer.pt_pt.md`, `docs/issue-transfer.es_es.md`, `docs/issue-transfer.fr_fr.md` | docs | Documentação técnica completa nos 5 idiomas suportados |
| `tests/test_transfer_issue.py` | test | 17 testes unitários cobrindo providers, config, modal e auto-close |
| `docs/survey/20261219_transfer_issue_repo_surveyfacts.md` | docs | Survey da sessão `/grill-with-docs` |
| `docs/plans/feat/transfer-issue/20261219_transfer_issue_repo_plansfacts.md` | docs | Plano de execução da sessão `/grill-with-docs` |

### Impact
- **Functionality:** Com `GITPR_ISSUE_TRANSFER=true`, `gitpr -is` abre a modal de transferência após criar a issue (GitHub/GitLab). Issues transferidas passam a ser fechadas pelo PR usando a URL completa (`close <url>` / `Closes <url>`).
- **Performance:** Zero impacto quando `GITPR_ISSUE_TRANSFER=false` (padrão).
- **Compatibility:** Totalmente retrocompatível com `.gitpr/conf/issue.yml` existente e com Bitbucket/Azure DevOps (`ScmNotSupportedError`).

### Next steps (if applicable)
- Atualizar traduções em `langs/*.json` se desejar localizar os novos textos da modal/configuração.
- Revisar e commitar as alterações no working tree.
