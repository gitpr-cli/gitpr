# Survey Facts — Transferência de Issue para Outro Repositório

- **Data**: 2026-12-19
- **Branch**: `feat/transfer-issue`
- **Task**: `transfer_issue_repo`

## Contexto da Tarefa

Implementar o plano [20261219_transfer_issue_repo.md](file:///c:/Users/nataniel/projetos/pessoal/gitpr_projeto/gitpr/docs/plans/feat/transfer-issue/20261219_transfer_issue_repo.md):
1. Opção na tela `gitpr config` para habilitar transferência de issue entre repositórios do mesmo provider.
2. Em `gitpr -is`, após publicar a issue, abrir uma TUI com `Select` para escolher o repositório destino (priorizando mesmo proprietário e depois demais acessíveis, com opção de não transferir).
3. Ao fechar a issue transferida em um PR (`issue_autoclose`), usar o endereço completo (URL) da issue no repositório destino.
4. Verificar suporte à transferência no GitLab e demais providers aceitos pelo GitPR.

## Fatos Levantados — Suporte nos Providers SCM

| Provider | Suporta Issues no GitPR? | API nativa de transferência? | Detalhes |
|---|---|---|---|
| **GitHub** | Sim | **Sim** — GraphQL `transferIssue` mutation | Requer permissão write/triage em ambos os repos; **somente mesmo owner (user ou org)**; não transfere privado → público. |
| **GitLab** | Sim | **Sim** — REST `POST /projects/:id/issues/:issue_iid/move` | Fecha a issue original e cria nova no projeto destino (`to_project_id`). Permite mover entre namespaces/grupos onde o usuário tem permissão. |
| **Bitbucket Cloud** | Sim | **Não** | REST API v2.0 não possui endpoint nativo de move/transfer. |
| **Azure DevOps** | Não (`ScmNotSupportedError`) | **Não** | GitPR não suporta issues no Azure DevOps. |

## Decisões das Rodadas (Grilling)

### Rodada 1 (Fronteira esgotada)
1. **Q1 — Providers suportados**: Apenas GitHub e GitLab (nativos). Bitbucket e Azure DevOps levantam `ScmNotSupportedError` e pulam a transferência silenciosamente.
2. **Q2 — Config na tela `gitpr config`**: `GITPR_ISSUE_TRANSFER` (`KIND_BOOL`) na categoria `issue`, com `default="false"` (opt-in).
3. **Q3 — Fluxo TUI**: `ModalScreen` dentro do `IssueApp` aberta após F3 criar a issue com sucesso; opção padrão **"Não transferir (manter neste repositório)"**, depois repos do mesmo owner/namespace e depois demais acessíveis (no GitHub, apenas mesmo owner/org devido à limitação da API).
4. **Q4 — Auto-close com URL completa**: Adicionar `origin_repo` opcional em `RegisteredIssue`. Quando transferida, gravar `repo`/`number`/`url` do destino e `origin_repo` da origem. `resolve_close_issue.py` aceita se `repo == current_repo` ou `origin_repo == current_repo` e gera a linha com a URL completa (`close <url>` / `Closes <url>`). `insert_close_line.py` passa a detectar URL completa para evitar duplicação.
5. **Q5 — Falha na transferência**: Manter a issue criada no repositório atual, registrar o `RegisteredIssue` apontando para o repo atual e exibir aviso claro.
6. **Q6 — Limite na listagem**: Até 100 repositórios elegíveis (ordenados por atualização recente, excluindo o próprio repo de origem e arquivados).
