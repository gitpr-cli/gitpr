# 🔗 Sub-issues Nativas no GitHub e Limpeza de Projects

Ao trabalhar com entregas grandes ou épicos organizados sob uma **Issue Principal**, criar issues avulsas para cada commit ou PR pode poluir o quadro Kanban do **GitHub Projects v2**.

O GitPR permite associar a issue recém-criada diretamente como **sub-issue nativa do GitHub** e, opcionalmente, removê-la de quadros adicionados por automações do repositório.

---

## 1. Opções da CLI

| Flag | Descrição |
| :--- | :--- |
| `--parent INTEGER` | Número da Issue Principal à qual a nova issue será associada como sub-issue nativa. |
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

---

## 3. Fluxo na Interface de Terminal (`IssueApp`)

Quando `--issue` (`-is`) abre a interface interativa:

1. O campo **Parent Issue #** (`#parent_issue`) já vem preenchido quando `--parent` é indicado, e também pode ser escrito ou editado diretamente na TUI (ex.: `14387` ou `#14387`). Entrada vazia ou inválida desativa simplesmente a associação.
2. Pressione **`F3`** para criar a issue.
3. Se a **Transferência de Issue** estiver ativada (`TransferIssueScreen`), o GitPR realiza a associação de sub-issue no **repositório de destino final**, usando o número da issue transferida.
4. Quando `--remove-from-projects` está ativo, o GitPR percorre todas as páginas de `projectItems` da issue criada e remove cada item via `deleteProjectV2Item`.

---

## 4. Comportamento e Tratamento de Falhas

- **Operações independentes:** a associação de sub-issue e a limpeza de quadros de Projeto correm como etapas separadas. Se a associação falhar ou não for suportada, a issue criada mantém-se e a limpeza continua a ocorrer quando `--remove-from-projects` foi pedido.
- **Degradação segura:** toda a falha é reportada como uma linha de aviso no resumo final; a issue criada nunca é revertida.
- **A issue principal tem de existir:** a issue mãe deve existir no mesmo repositório (após uma transferência, no repositório de destino). Um número inválido gera um aviso e a issue mantém-se criada.
- **Permissões:** o token do GitHub precisa do escopo `repo` e, para a limpeza de quadros de Projeto, do escopo `project` (PAT clássico) ou permissões fine-grained equivalentes.

---

## 5. Compatibilidade entre Forges

| Forge | Sub-issues nativas | Remover de quadros de Projeto |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ aviso, issue preservada | ❌ aviso, issue preservada |
| Bitbucket | ❌ aviso, issue preservada | ❌ aviso, issue preservada |
| Azure DevOps | ❌ aviso, issue preservada | ❌ aviso, issue preservada |

- **GitHub:** Utiliza a API GraphQL do GitHub (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** Cada operação lança `ScmNotSupportedError`. O GitPR trata com segurança — a issue criada é preservada e um aviso é mostrado no resumo final.

---

## 6. Documentação Relacionada

- [gitpr-issue-option.pt_pt.md](gitpr-issue-option.pt_pt.md) — opções de criação de issues e motores de contexto.
- [issue-tui-help.pt_pt.md](issue-tui-help.pt_pt.md) — campos e atalhos da TUI de Issues.
- [issue-transfer.pt_pt.md](issue-transfer.pt_pt.md) — transferência de uma issue criada para outro repositório.
