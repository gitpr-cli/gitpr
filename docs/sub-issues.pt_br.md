# 🔗 Sub-issues Nativas no GitHub e Limpeza de Projects

Ao trabalhar com entregas grandes ou épicos organizados sob uma **Issue Principal**, criar issues avulsas para cada commit ou PR pode poluir o quadro Kanban do **GitHub Projects v2**.

O GitPR permite vincular a issue recém-criada diretamente como **sub-issue nativa do GitHub** e, opcionalmente, removê-la de quadros adicionados por automações do repositório.

---

## 1. Opções da CLI

| Flag | Descrição |
| :--- | :--- |
| `--parent TEXT` | Número da Issue Principal, `#número`, ou URL de issue do GitHub (incluindo uma issue de outro repositório) à qual a nova issue será vinculada como sub-issue nativa. |
| `--remove-from-projects` | Remove a issue criada de qualquer quadro do GitHub Projects v2 adicionado automaticamente. Roda de forma independente do vínculo como sub-issue. |

As duas flags são modificadores de `--issue` (`-is`) e não podem ser usadas sozinhas: informar qualquer uma sem `--issue` aborta com erro de uso. Execute `gitpr -h --parent 123` ou `gitpr -h --remove-from-projects` para o help contextual.

---

## 2. Exemplos de Uso

### A partir das alterações atuais (`git diff`)
```bash
gitpr -is --parent 14387 --remove-from-projects
```

### A partir de um Pull Request existente
```bash
gitpr -is --pr 2288 --parent 14387 --remove-from-projects
```

### A partir de todo o histórico da branch
```bash
gitpr -is -ht --parent 14387 --remove-from-projects
```

### Issue principal em outro repositório
```bash
gitpr -is --parent https://github.com/owner/repo/issues/14387 --remove-from-projects
```

---

## 3. Configuração (`gitpr config`)

A pergunta de sub-issue no formulário de issue é opcional e fica armazenada por repositório:

1. Execute `gitpr config` e abra a aba **Issue**.
2. Ative **Perguntar se Cria como Sub-issue** (o último switch da aba) e salve.
3. O GitPR grava `issue.sub_issue_enabled: true` em `.gitpr/conf/gitpr.config.yml`. Sem valor no projeto, a chave `GITPR_ISSUE_SUBISSUE` do `~/.gitpr/.env` global é usada como alternativa. Ambas ficam desativadas por padrão.

---

## 4. Fluxo na Interface de Terminal (`IssueApp`)

Quando `--issue` (`-is`) abre a interface interativa:

1. Com o switch de configuração ativado, o formulário exibe um switch **Criar como Sub-issue?** (`#create_sub_issue`), desligado por padrão. Ao ligá-lo, o campo **Parent Issue #** (`#parent_issue`) aparece. Com o switch desligado, o formulário exibe apenas Título e Corpo. Informar `--parent` na CLI preenche o campo e liga o switch; a pergunta do formulário aparece em todas as forges e as forges sem suporte degradam com um aviso.
2. Digite o número da issue pai (`14387`, `#14387`) ou a URL do GitHub de uma issue em outro repositório (ex.: `https://github.com/owner/repo/issues/14387`, após uma transferência) no campo **Parent Issue #**.
3. Pressione **`F3`** para criar a issue. Quando o switch está ligado e o número ou a URL da issue pai está ausente ou é inválido, a issue é criada sem o vínculo e um aviso é adicionado à mensagem final.
4. Se a **Transferência de Issue** estiver habilitada (`TransferIssueScreen`) e a issue pai estiver no mesmo repositório (ou nenhuma tiver sido informada), o GitPR realiza o vínculo de sub-issue no **repositório de destino final**, usando o número da issue transferida. Quando a URL da issue pai aponta para outro repositório, a pergunta de transferência é **ignorada** e a issue criada permanece no repositório atual, vinculada à issue pai do outro repositório.
5. Quando `--remove-from-projects` está ativo, o GitPR percorre todas as páginas de `projectItems` da issue criada e remove cada item via `deleteProjectV2Item`.

---

## 5. Comportamento e Tratamento de Falhas

- **Operações independentes:** o vínculo de sub-issue e a limpeza de quadros de Projeto rodam como etapas separadas. Se o vínculo falhar ou não for suportado, a issue criada permanece e a limpeza ainda ocorre quando `--remove-from-projects` foi solicitado.
- **Degradação segura:** toda falha é reportada como uma linha de aviso no resumo final; a issue criada nunca é revertida.
- **A issue principal precisa existir:** a issue pai deve existir no mesmo repositório (após uma transferência, no repositório de destino), ou no repositório indicado pela URL completa de uma issue do GitHub. Um número ou URL inválido gera um aviso e a issue permanece criada.
- **Issue pai em outro repositório:** quando uma URL de issue do GitHub de outro repositório é informada, a pergunta de transferência é ignorada — a issue criada permanece no repositório atual e é vinculada como sub-issue da issue pai daquele repositório, mesmo que a chamada de vínculo falhe.
- **URL inválida:** uma URL de outra forge (GitLab, Bitbucket, Azure DevOps) ou texto não reconhecido conta como issue pai inválida; a issue é criada sem o vínculo, o aviso é exibido e a pergunta de transferência mantém o comportamento normal.
- **Permissões:** o token do GitHub precisa do escopo `repo` e, para a limpeza de quadros de Projeto, do escopo `project` (PAT clássico) ou permissões fine-grained equivalentes.

---

## 6. Compatibilidade entre Forges

| Forge | Sub-issues nativas | Remover de quadros de Projeto |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ aviso, issue preservada | ❌ aviso, issue preservada |
| Bitbucket | ❌ aviso, issue preservada | ❌ aviso, issue preservada |
| Azure DevOps | ❌ aviso, issue preservada | ❌ aviso, issue preservada |

- **GitHub:** Utiliza a API GraphQL do GitHub (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** Cada operação lança `ScmNotSupportedError`. O GitPR trata com segurança — a issue criada é preservada e um aviso é exibido no resumo final.

---

## 7. Documentação Relacionada

- [gitpr-issue-option.pt_br.md](gitpr-issue-option.pt_br.md) — opções de criação de issues e motores de contexto.
- [issue-tui-help.pt_br.md](issue-tui-help.pt_br.md) — campos e atalhos da TUI de Issues.
- [issue-transfer.pt_br.md](issue-transfer.pt_br.md) — transferência de uma issue criada para outro repositório.
