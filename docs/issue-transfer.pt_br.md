# Documentação Técnica: Transferência de Issue entre Repositórios

Quando habilitada para um repositório, a opção permite que o `gitpr -is` transfira uma issue recém-criada para outro repositório no mesmo provider SCM logo após a publicação. Ao abrir posteriormente um pull request no repositório de origem, o fechamento automático de issue usa a **URL completa** da issue transferida para vinculá-la e fechá-la entre repositórios.

---

## 1. Habilitando por Repositório

O recurso é **opt-in** e armazenado por repositório (`STORE_PROJECT`) em `.gitpr/conf/gitpr.config.yml` — vem desativado por padrão para que repositórios que não precisam dele mantenham o fluxo normal do `gitpr -is` sem chamadas extras de API.

Você pode habilitar pela tela de configuração (`gitpr config` → **Issue** → **Transfer Issue to Another Repository**), ou diretamente em `.gitpr/conf/gitpr.config.yml`:

```yaml
issue:
  transfer_enabled: true
```

**Precedência:**
1. Configuração do projeto (`.gitpr/conf/gitpr.config.yml` → `issue.transfer_enabled`)
2. Fallback global (`~/.gitpr/.env` → `GITPR_ISSUE_TRANSFER`)
3. Padrão: `false`

---

## 2. Suporte por Provider

| Provider | Issues no GitPR | API nativa de transferência | Observações |
| --- | --- | --- | --- |
| **GitHub** | Sim | **Sim** — GraphQL `transferIssue` | Requer permissão de escrita/triage nos dois repositórios; **somente mesmo owner (usuário ou org)**; privado → público é bloqueado pelo GitHub. |
| **GitLab** | Sim | **Sim** — REST `POST /projects/:id/issues/:issue_iid/move` | Fecha a issue original e cria uma nova no projeto destino com notas de sistema cruzadas. Permite mover entre namespaces acessíveis. |
| **Bitbucket Cloud** | Sim | **Não** | A REST API v2.0 não possui endpoint nativo de move/transfer; a etapa é ignorada graciosamente. |
| **Azure DevOps** | Não | **Não** | Issues não são suportadas no GitPR para Azure DevOps; a etapa é ignorada graciosamente. |

---

## 3. Fluxo de Uso (`gitpr -is`)

1. Execute `gitpr -is` e edite o rascunho da issue normalmente.
2. Pressione **F3** para criar a issue no repositório atual.
3. Se `issue.transfer_enabled` for `true` e o provider suportar transferência, o GitPR lista até **100** repositórios elegíveis não arquivados (excluindo o repositório de origem):
   - Repositórios do **mesmo proprietário/namespace** aparecem primeiro (marcados com `★`).
   - No **GitLab**, os demais repositórios acessíveis vêm em seguida.
   - No **GitHub**, apenas repositórios do mesmo owner/organização são exibidos (regra da API).
4. Uma modal é aberta com **"Do not transfer (keep in this repository)"** selecionado por padrão.
   - Escolha um repositório destino e clique em **Confirm** para transferir.
   - Clique em **Do not transfer** ou pressione **Esc** para manter a issue no repositório atual.
5. Se a transferência falhar (permissões, rede, visibilidade, etc.), a issue criada é **preservada** no repositório atual, o registro local continua apontando para ela e um aviso é exibido.

---

## 4. Fechamento Automático (`--close-issue`)

Quando uma issue é transferida, o GitPR grava em `.gitpr/conf/issue.yml`:
- `repo`, `number` e `url` apontando para o repositório de **destino**.
- `origin_repo` apontando para o repositório de **origem** onde a issue foi criada.

Quando você rodar `gitpr` (fluxo de PR) no repositório de **origem**:
- O GitPR reconhece a issue transferida via `origin_repo` e verifica o status no repositório destino.
- Em vez de `close #N`, adiciona a linha com a **URL completa**:
  - **GitHub:** `close https://github.com/owner/repo-destino/issues/42`
  - **GitLab:** `Closes https://gitlab.com/grupo/projeto-destino/-/issues/42`
- Se o corpo do PR já fechar essa URL completa, o GitPR não a duplica.

---

## 5. Documentação Relacionada

- [Fechamento Automático de Issue (`--close-issue`)](issue-autoclose.pt_br.md)
- [Tela de Configuração (`gitpr config`)](config-tui.pt_br.md)
- [Integração SCM Multi-Forge](scm-multiforge.pt_br.md)
