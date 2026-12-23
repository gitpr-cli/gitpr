# 🔗 Sub-issues Nativas no GitHub e Limpeza de Projects

Ao trabalhar com entregas grandes ou épicos organizados sob uma **Issue Principal**, criar issues avulsas para cada commit ou PR pode poluir o quadro Kanban do **GitHub Projects v2**.

O GitPR permite vincular a issue recém-criada diretamente como **sub-issue nativa do GitHub** e, opcionalmente, removê-la de quadros adicionados por automações do repositório.

---

## 1. Opções da CLI

| Flag | Descrição |
| :--- | :--- |
| `--parent INTEGER` | Número da Issue Principal à qual a nova issue será vinculada como sub-issue nativa. |
| `--remove-from-projects` | Remove a sub-issue criada de qualquer quadro do GitHub Projects v2 adicionado automaticamente. |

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

1. O campo **Parent Issue #** (`#parent_issue`) já vem preenchido quando `--parent` é informado, e também pode ser digitado ou editado diretamente na TUI (ex.: `14387` ou `#14387`).
2. Pressione **`F3`** para criar a issue.
3. Se a **Transferência de Issue** estiver habilitada (`TransferIssueScreen`), o GitPR realiza o vínculo de sub-issue no **repositório de destino final**, usando o número da issue transferida.
4. Quando `--remove-from-projects` está ativo, o GitPR consulta os `projectItems` da sub-issue criada e remove-os via `deleteProjectV2Item`.

---

## 4. Compatibilidade entre Forges

- **GitHub:** Utiliza a API GraphQL do GitHub (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** O vínculo de sub-issue lança `ScmNotSupportedError`. O GitPR trata com segurança — a issue criada é preservada e um aviso é exibido no resumo final.
