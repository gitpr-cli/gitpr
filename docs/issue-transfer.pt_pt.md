# Documentação Técnica: Transferência de Issue entre Repositórios

Quando ativada para um repositório, esta opção permite que o `gitpr -is` transfira uma issue recém-criada para outro repositório no mesmo fornecedor SCM logo após a publicação. Ao abrir posteriormente um pull request no repositório de origem, o fecho automático de issue utiliza o **URL completo** da issue transferida para a associar e fechar entre repositórios.

---

## 1. Ativar por Repositório

A funcionalidade é **opt-in** e guardada por repositório (`STORE_PROJECT`) em `.gitpr/conf/gitpr.config.yml` — vem desativada por predefinição para que os repositórios que não necessitam dela mantenham o fluxo normal do `gitpr -is` sem chamadas extra à API.

Pode ativá-la no ecrã de configuração (`gitpr config` → **Issue** → **Transfer Issue to Another Repository**), ou diretamente em `.gitpr/conf/gitpr.config.yml`:

```yaml
issue:
  transfer_enabled: true
```

**Precedência:**
1. Configuração do projeto (`.gitpr/conf/gitpr.config.yml` → `issue.transfer_enabled`)
2. Alternativa global (`~/.gitpr/.env` → `GITPR_ISSUE_TRANSFER`)
3. Predefinição: `false`

---

## 2. Suporte por Fornecedor

| Fornecedor | Issues no GitPR | API nativa de transferência | Notas |
| --- | --- | --- | --- |
| **GitHub** | Sim | **Sim** — GraphQL `transferIssue` | Requer permissão de escrita/triagem em ambos os repositórios; **apenas mesmo proprietário (utilizador ou org)**; privado → público é bloqueado pelo GitHub. |
| **GitLab** | Sim | **Sim** — REST `POST /projects/:id/issues/:issue_iid/move` | Fecha a issue original e cria uma nova no projeto de destino com notas de sistema cruzadas. Permite mover entre namespaces acessíveis. |
| **Bitbucket Cloud** | Sim | **Não** | A REST API v2.0 não tem endpoint nativo de move/transfer; o passo é ignorado graciosamente. |
| **Azure DevOps** | Não | **Não** | Issues não são suportadas no GitPR para Azure DevOps; o passo é ignorado graciosamente. |

---

## 3. Fluxo de Utilização (`gitpr -is`)

1. Execute `gitpr -is` e edite o rascunho da issue como habitualmente.
2. Prima **F3** para criar a issue no repositório atual.
3. Se `issue.transfer_enabled` for `true` e o fornecedor suportar transferência, o GitPR lista até **100** repositórios elegíveis não arquivados (excluindo o repositório de origem):
   - Os repositórios do **mesmo proprietário/namespace** surgem primeiro (marcados com `★`).
   - No **GitLab**, seguem-se os restantes repositórios acessíveis.
   - No **GitHub**, apenas repositórios do mesmo proprietário/organização são listados (regra da API).
4. É aberta uma modal com **"Do not transfer (keep in this repository)"** selecionado por predefinição.
   - Escolha um repositório de destino e clique em **Confirm** para transferir.
   - Clique em **Do not transfer** ou prima **Esc** para manter a issue no repositório atual.
5. Se a transferência falhar (permissões, rede, visibilidade, etc.), a issue criada é **preservada** no repositório atual, o registo local continua a apontar para ela e é apresentado um aviso.

---

## 4. Fecho Automático (`--close-issue`)

Quando uma issue é transferida, o GitPR grava em `.gitpr/conf/issue.yml`:
- `repo`, `number` e `url` apontando para o repositório de **destino**.
- `origin_repo` apontando para o repositório de **origem** onde a issue foi criada.

Quando executar `gitpr` (fluxo de PR) no repositório de **origem**:
- O GitPR reconhece a issue transferida via `origin_repo` e verifica o estado no repositório de destino.
- Em vez de `close #N`, adiciona a linha com o **URL completo**:
  - **GitHub:** `close https://github.com/owner/repo-destino/issues/42`
  - **GitLab:** `Closes https://gitlab.com/grupo/projeto-destino/-/issues/42`
- Se o corpo do PR já fechar esse URL completo, o GitPR não o duplica.

---

## 5. Documentação Relacionada

- [Fecho Automático de Issue (`--close-issue`)](issue-autoclose.pt_pt.md)
- [Ecrã de Configuração (`gitpr config`)](config-tui.pt_pt.md)
- [Integração SCM Multi-Forge](scm-multiforge.pt_pt.md)
