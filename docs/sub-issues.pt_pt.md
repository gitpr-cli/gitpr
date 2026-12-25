# 🔗 Sub-issues Nativas no GitHub e Limpeza de Projects

Ao trabalhar com entregas grandes ou épicos organizados sob uma **Issue Principal**, criar issues avulsas para cada commit ou PR pode poluir o quadro Kanban do **GitHub Projects v2**.

O GitPR permite associar a issue recém-criada diretamente como **sub-issue nativa do GitHub** e, opcionalmente, removê-la de quadros adicionados por automações do repositório.

---

## 1. Opções da CLI

| Flag | Descrição |
| :--- | :--- |
| `--parent TEXT` | Número da Issue Principal, `#número`, ou URL de issue do GitHub (incluindo uma issue de outro repositório) à qual a nova issue será associada como sub-issue nativa. |
| `--remove-from-projects` | Remove a issue criada de qualquer quadro do GitHub Projects v2 adicionado automaticamente. Corre de forma independente da associação como sub-issue. |

As duas flags são modificadores de `--issue` (`-is`) e não podem ser usadas isoladamente: indicar qualquer uma sem `--issue` aborta com erro de utilização. Execute `gitpr -h --parent 123` ou `gitpr -h --remove-from-projects` para a ajuda contextual.

---

## 2. Exemplos de Utilização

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

### Issue mãe noutro repositório
```bash
gitpr -is --parent https://github.com/owner/repo/issues/14387 --remove-from-projects
```

---

## 3. Configuração (`gitpr config`)

A pergunta de sub-issue no formulário de issue é opcional e fica armazenada por repositório:

1. Execute `gitpr config` e abra o separador **Issue**.
2. Ative **Perguntar se Cria como Sub-issue** (o último switch do separador) e guarde.
3. O GitPR grava `issue.sub_issue_enabled: true` em `.gitpr/conf/gitpr.config.yml`. Sem valor no projeto, a chave `GITPR_ISSUE_SUBISSUE` do `~/.gitpr/.env` global é usada como alternativa. Ambas ficam desativadas por predefinição.

---

## 4. Fluxo na Interface de Terminal (`IssueApp`)

Quando `--issue` (`-is`) abre a interface interativa:

1. Com o switch de configuração ativado, o formulário mostra um switch **Criar como Sub-issue?** (`#create_sub_issue`), desligado por predefinição. Ao ligá-lo, o campo **Parent Issue #** (`#parent_issue`) aparece. Com o switch desligado, o formulário mostra apenas Título e Corpo. Indicar `--parent` na CLI preenche o campo e liga o switch; a pergunta do formulário é mostrada em todas as forges e as forges sem suporte degradam com um aviso.
2. Introduza o número da issue mãe (`14387`, `#14387`) ou o URL do GitHub de uma issue noutro repositório (ex.: `https://github.com/owner/repo/issues/14387`, após uma transferência) no campo **Parent Issue #**.
3. Pressione **`F3`** para criar a issue. Quando o switch está ligado e o número ou o URL da issue mãe está ausente ou é inválido, a issue é criada sem a associação e é acrescentado um aviso à mensagem final.
4. Se a **Transferência de Issue** estiver ativada (`TransferIssueScreen`) e a issue mãe estiver no mesmo repositório (ou nenhuma tiver sido indicada), o GitPR realiza a associação de sub-issue no **repositório de destino final**, usando o número da issue transferida. Quando o URL da issue mãe aponta para outro repositório, a pergunta de transferência é **ignorada** e a issue criada permanece no repositório atual, associada à issue mãe desse repositório.
5. Quando `--remove-from-projects` está ativo, o GitPR percorre todas as páginas de `projectItems` da issue criada e remove cada item via `deleteProjectV2Item`.

---

## 5. Comportamento e Tratamento de Falhas

- **Operações independentes:** a associação de sub-issue e a limpeza de quadros de Projeto correm como etapas separadas. Se a associação falhar ou não for suportada, a issue criada mantém-se e a limpeza continua a ocorrer quando `--remove-from-projects` foi pedido.
- **Degradação segura:** toda a falha é reportada como uma linha de aviso no resumo final; a issue criada nunca é revertida.
- **A issue principal tem de existir:** a issue mãe deve existir no mesmo repositório (após uma transferência, no repositório de destino), ou no repositório indicado pelo URL completo de uma issue do GitHub. Um número ou URL inválido gera um aviso e a issue mantém-se criada.
- **Issue mãe noutro repositório:** quando é indicado um URL de issue do GitHub de outro repositório, a pergunta de transferência é ignorada — a issue criada permanece no repositório atual e é associada como sub-issue da issue mãe desse repositório, mesmo que a chamada de associação falhe.
- **URL inválido:** um URL de outra forge (GitLab, Bitbucket, Azure DevOps) ou texto não reconhecido conta como issue mãe inválida; a issue é criada sem a associação, o aviso é mostrado e a pergunta de transferência mantém o comportamento normal.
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
- **GitLab / Bitbucket / Azure DevOps:** Cada operação lança `ScmNotSupportedError`. O GitPR trata com segurança — a issue criada é preservada e um aviso é mostrado no resumo final.

---

## 7. Documentação Relacionada

- [gitpr-issue-option.pt_pt.md](gitpr-issue-option.pt_pt.md) — opções de criação de issues e motores de contexto.
- [issue-tui-help.pt_pt.md](issue-tui-help.pt_pt.md) — campos e atalhos da TUI de Issues.
- [issue-transfer.pt_pt.md](issue-transfer.pt_pt.md) — transferência de uma issue criada para outro repositório.
