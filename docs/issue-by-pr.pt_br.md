# Documentação Técnica: Criar Issues a partir de Pull Requests (`gitpr -is --pr`)

O modificador `--pr` do comando `gitpr --issue` (`-is`) permite gerar uma **issue retroativa** a partir de um Pull Request existente. Em vez de ler alterações locais não comitadas, o GitPR busca os metadados, a descrição e o diff do pull request no seu provedor SCM, gera o rascunho da issue com IA e abre a TUI padrão de Issues para você revisar, salvar localmente (`F2`) ou publicar (`F3`).

Documentação online: [https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_br](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_br)

---

## 1. Uso

Informe o número do pull request diretamente ou omita o número para abrir o seletor interativo:

```bash
gitpr -is --pr 42
gitpr -is --pr
```

| Comando | Comportamento |
| --- | --- |
| `gitpr -is --pr 42` | Busca o PR `#42` diretamente e gera o rascunho da issue. |
| `gitpr -is --pr` | Abre o seletor TUI interativo com os últimos 30 pull requests. |
| `gitpr -is --pr -1` | Rejeitado com erro (o número do PR deve ser positivo). |
| `gitpr --pr 42` | Rejeitado com erro (`--pr` exige `-is` / `--issue`). |

- `--pr` é mutuamente exclusivo com `--history` (`-ht`) e `--blame` (`-b`).
- O GitPR pula a verificação de arquivos não staged (`check_unstaged_files`) no modo `--pr`, pois todo o contexto vem do pull request remoto.

---

## 2. Seletor Interativo de Pull Requests (TUI)

Quando você executa `gitpr -is --pr` sem informar um número, o GitPR valida seu token SCM e abre o `PrPickerApp` diretamente no terminal:

- Lista até **30** pull requests recentes (`state="all"`, ordenados dos mais novos para os mais antigos).
- Filtro textual local por `#número`, título, branch de origem/destino ou estado.
- Filtro dropdown de estado: `Todos os estados`, `Aberto`, `Mesclado` e `Fechado`.
- Atalhos de teclado: `Enter` seleciona o PR destacado; `Esc` cancela sem gerar a issue.

---

## 3. Suporte por Provedor

| Provedor | Metadados e diff do PR | Criação de issue | Observações |
| --- | --- | --- | --- |
| **GitHub** | Sim | Sim | Usa `ScmProvider.list_pull_requests`, `get_pull_request` e `get_pull_request_diff`. |
| **GitLab** | Sim | Sim | Usa chamadas de API do `ScmProvider` para metadados e diff de merge requests. |
| **Bitbucket Cloud** | Sim | Sim | Usa chamadas de API do `ScmProvider` para metadados e diff de pull requests. |
| **Azure DevOps** | Degrada com segurança | Não | Operações não suportadas reportam `ScmNotSupportedError` de forma amigável. |

---

## 4. Contexto da IA e Comportamento do Issue Registry

Após selecionar um PR, o GitPR monta o contexto `pr` e abre a TUI padrão `IssueApp` para revisão e publicação:

- O contexto `pr` inclui número do PR, título, estado, branches de origem e destino, data, URL (quando disponível), descrição do PR e diff.
- Diffs grandes reutilizam o pipeline de particionamento Map-Reduce quando ultrapassam o limite de tokens configurado.
- **Issue registry (`record_in_registry=False`):** issues retroativas **não** são gravadas em `.gitpr/conf/issue.yml`, evitando que o próximo PR ofereça fechar uma issue criada a partir de um pull request já existente.
- **Transferência entre repositórios:** se `issue.transfer_enabled` estiver habilitado, a tela `TransferIssueScreen` permanece totalmente ativa logo após criar a issue com `F3`.

---

## 5. Documentação Relacionada

- [TUI de Geração de Issues (`gitpr -is`)](issue-tui-help.pt_br.md)
- [Opções de Criação de Issues (`gitpr -is`)](gitpr-issue-option.pt_br.md)
- [Transferência de Issues entre Repositórios](issue-transfer.pt_br.md)
- [Fechamento Automático de Issues (`--close-issue`)](issue-autoclose.pt_br.md)
