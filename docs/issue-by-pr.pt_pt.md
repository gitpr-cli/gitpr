# Documentação Técnica: Criar Issues a partir de Pull Requests (`gitpr -is --pr`)

O modificador `--pr` do comando `gitpr --issue` (`-is`) permite gerar uma **issue retroativa** a partir de um Pull Request existente. Em vez de ler alterações locais não submetidas em commit, o GitPR obtém os metadados, a descrição e o diff do pull request no seu fornecedor SCM, gera o rascunho da issue com IA e abre a TUI padrão de Issues para revisão, gravação local (`F2`) ou publicação (`F3`).

Documentação online: [https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_pt](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_pt)

---

## 1. Utilização

Indique o número do pull request diretamente ou omita o número para abrir o seletor interativo:

```bash
gitpr -is --pr 42
gitpr -is --pr
```

| Comando | Comportamento |
| --- | --- |
| `gitpr -is --pr 42` | Obtém o PR `#42` diretamente e gera o rascunho da issue. |
| `gitpr -is --pr` | Abre o seletor TUI interativo com os últimos 30 pull requests. |
| `gitpr -is --pr -1` | Rejeitado com erro (o número do PR tem de ser positivo). |
| `gitpr --pr 42` | Rejeitado com erro (`--pr` requer `-is` / `--issue`). |

- `--pr` é mutuamente exclusivo com `--history` (`-ht`) e `--blame` (`-b`).
- O GitPR ignora a verificação de ficheiros não preparados (`check_unstaged_files`) no modo `--pr`, pois todo o contexto provém do pull request remoto.

---

## 2. Seletor Interativo de Pull Requests (TUI)

Quando executa `gitpr -is --pr` sem indicar um número, o GitPR valida o seu token SCM e abre o `PrPickerApp` diretamente no terminal:

- Lista até **30** pull requests recentes (`state="all"`, ordenados do mais recente para o mais antigo).
- Filtro textual local por `#número`, título, branch de origem/destino ou estado.
- Filtro de lista pendente de estado: `Todos os estados`, `Aberto`, `Fundido` e `Fechado`.
- Atalhos de teclado: `Enter` seleciona o PR em destaque; `Esc` cancela sem gerar a issue.

---

## 3. Suporte por Fornecedor

| Fornecedor | Metadados e diff do PR | Criação de issue | Notas |
| --- | --- | --- | --- |
| **GitHub** | Sim | Sim | Usa `ScmProvider.list_pull_requests`, `get_pull_request` e `get_pull_request_diff`. |
| **GitLab** | Sim | Sim | Usa chamadas de API do `ScmProvider` para metadados e diff de merge requests. |
| **Bitbucket Cloud** | Sim | Sim | Usa chamadas de API do `ScmProvider` para metadados e diff de pull requests. |
| **Azure DevOps** | Degrada com segurança | Não | Operações não suportadas devolvem `ScmNotSupportedError` de forma clara. |

---

## 4. Contexto da IA e Comportamento do Issue Registry

Após selecionar um PR, o GitPR constrói o contexto `pr` e abre a TUI padrão `IssueApp` para revisão e publicação:

- O contexto `pr` inclui o número do PR, título, estado, branches de origem e destino, data, URL (quando disponível), descrição do PR e diff.
- Diffs grandes reutilizam o pipeline de particionamento Map-Reduce quando excedem o limite de tokens configurado.
- **Issue registry (`record_in_registry=False`):** as issues retroativas **não** são registadas em `.gitpr/conf/issue.yml`, para que o próximo PR não proponha fechar uma issue criada a partir de um pull request já existente.
- **Transferência entre repositórios:** se `issue.transfer_enabled` estiver ativado, o ecrã `TransferIssueScreen` permanece totalmente disponível após criar a issue com `F3`.

---

## 5. Documentação Relacionada

- [TUI de Geração de Issues (`gitpr -is`)](issue-tui-help.pt_pt.md)
- [Opções de Criação de Issues (`gitpr -is`)](gitpr-issue-option.pt_pt.md)
- [Transferência de Issues entre Repositórios](issue-transfer.pt_pt.md)
- [Fecho Automático de Issues (`--close-issue`)](issue-autoclose.pt_pt.md)
