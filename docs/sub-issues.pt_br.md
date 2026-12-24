# 🔗 Sub-issues Nativas no GitHub e Limpeza de Projects

Ao trabalhar com entregas grandes ou épicos organizados sob uma **Issue Principal**, criar issues avulsas para cada commit ou PR pode poluir o quadro Kanban do **GitHub Projects v2**.

O GitPR permite vincular a issue recém-criada diretamente como **sub-issue nativa do GitHub** e, opcionalmente, removê-la de quadros adicionados por automações do repositório.

---

## 1. Opções da CLI

| Flag | Descrição |
| :--- | :--- |
| `--parent INTEGER` | Número da Issue Principal à qual a nova issue será vinculada como sub-issue nativa. |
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

---

## 3. Fluxo na Interface de Terminal (`IssueApp`)

Quando `--issue` (`-is`) abre a interface interativa:

1. O campo **Parent Issue #** (`#parent_issue`) já vem preenchido quando `--parent` é informado, e também pode ser digitado ou editado diretamente na TUI (ex.: `14387` ou `#14387`). Entrada vazia ou inválida simplesmente desativa o vínculo.
2. Pressione **`F3`** para criar a issue.
3. Se a **Transferência de Issue** estiver habilitada (`TransferIssueScreen`), o GitPR realiza o vínculo de sub-issue no **repositório de destino final**, usando o número da issue transferida.
4. Quando `--remove-from-projects` está ativo, o GitPR percorre todas as páginas de `projectItems` da issue criada e remove cada item via `deleteProjectV2Item`.

---

## 4. Comportamento e Tratamento de Falhas

- **Operações independentes:** o vínculo de sub-issue e a limpeza de quadros de Projeto rodam como etapas separadas. Se o vínculo falhar ou não for suportado, a issue criada permanece e a limpeza ainda ocorre quando `--remove-from-projects` foi solicitado.
- **Degradação segura:** toda falha é reportada como uma linha de aviso no resumo final; a issue criada nunca é revertida.
- **A issue principal precisa existir:** a issue pai deve existir no mesmo repositório (após uma transferência, no repositório de destino). Um número inválido gera um aviso e a issue permanece criada.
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
- **GitLab / Bitbucket / Azure DevOps:** Cada operação lança `ScmNotSupportedError`. O GitPR trata com segurança — a issue criada é preservada e um aviso é exibido no resumo final.

---

## 6. Documentação Relacionada

- [gitpr-issue-option.pt_br.md](gitpr-issue-option.pt_br.md) — opções de criação de issues e motores de contexto.
- [issue-tui-help.pt_br.md](issue-tui-help.pt_br.md) — campos e atalhos da TUI de Issues.
- [issue-transfer.pt_br.md](issue-transfer.pt_br.md) — transferência de uma issue criada para outro repositório.
