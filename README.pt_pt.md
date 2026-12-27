# **GitPR CLI 🚀** — Português (Portugal)

<p align="center">
  <img src="https://raw.githubusercontent.com/natanfiuza/gitpr/main/docs/logo.png" alt="GitPR Logo" width="150">
</p>

<p align="center">
  <a href="https://gitpr.natanfiuza.dev.br/"><img src="https://img.shields.io/badge/GitPR-quality--checked-blue" alt="GitPR"></a>
</p>

O GitPR CLI é uma ferramenta de automação via linha de comandos que utiliza inteligência artificial do **Google Gemini**, **DeepSeek** e **Ollama** para analisar as suas alterações de código (git diff) ou ficheiros inteiros. A ferramenta gera automaticamente mensagens de commit no padrão *Conventional Commits*, descrições detalhadas de Pull Request e revisões profundas de código com foco na redução da dívida técnica.

🌐 **Site:** [gitpr.natanfiuza.dev.br](https://gitpr.natanfiuza.dev.br/) · 📂 **Repositório:** [https://github.com/gitpr-cli/gitpr.git](https://github.com/gitpr-cli/gitpr.git)

----

## ⚡ **Início Rápido**

### **1. Instalação via PyPI**

Instale o GitPR CLI utilizando o `pip`:

```bash
pip install gitpr-cli
```

### **2. Ver a Funcionar (Sem Configuração)**

O GitPR traz uma visita guiada sobre um diff de exemplo. Não precisa de chave de API, de repositório Git nem de ligação:

```bash
gitpr demo
```

> **Visita Guiada:** Seis ecrãs a percorrer um exemplo real — o diff, a mensagem de commit, a revisão de código e a descrição do pull request — com as respostas gravadas uma vez e reproduzidas. Use `--no-tui` para texto simples e `--scenario security-issue` para o outro exemplo.  
> 📖 **Documentação completa:** [https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_pt](https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_pt)

### **3. Inicializar num Novo Repositório**

Para inicializar o GitPR na pasta de um novo repositório, execute:

```bash
gitpr --install
```

> **Configuração Guiada:** Configuração guiada que descarrega templates de skill, instala Git Hooks, configura MCP para os seus editores e verifica a chave de API do seu provedor de IA.  
> 📖 **Documentação completa:** [https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=pt_pt](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=pt_pt)

## **🛠️ Tecnologias e Bibliotecas Utilizadas**

Este projeto foi desenvolvido em Python e utiliza as seguintes bibliotecas principais:

* [**Click**](https://click.palletsprojects.com/): Para criar uma interface de linha de comandos (CLI) robusta e amigável.
* [**Google GenAI**](https://pypi.org/project/google-genai/): SDK oficial para integração direta com a API do Gemini.
* [**OpenAI**](https://pypi.org/project/openai/): Biblioteca utilizada devido à sua total compatibilidade com a poderosa API da **DeepSeek**.
* [**Python-dotenv**](https://pypi.org/project/python-dotenv/): Para a gestão segura de variáveis de ambiente.
* [**Pytest**](https://docs.pytest.org/): Para executar testes unitários de forma simples, colorida e legível na consola.
* [**Cryptography**](https://cryptography.io/): Para garantir que a sua `GEMINI_API_KEY` seja armazenada de forma encriptada e segura em disco.
* [**PyYAML**](https://pyyaml.org/): Usado para ler e processar as regras personalizadas de análise estática do ficheiro `.gitpr.linter.yml`.
* [**Textual**](https://textual.textualize.io/): Biblioteca poderosa para criação de Interfaces Gráficas de Terminal (TUI), usada no painel interativo de geração e edição de issues.
* [**Requests**](https://pypi.org/project/requests/): Biblioteca elegante e robusta para requisições HTTP, usada para comunicação com a API REST do GitHub.
* [**MCP**](https://pypi.org/project/mcp/): SDK oficial Python para o Model Context Protocol, permitindo que o GitPR se integre diretamente com editores e IDEs com tecnologia de IA.

----

## 🧪 Executando Testes

Para garantir que a lógica de captura do Git e a integração com a IA estão a funcionar corretamente, utilizamos testes unitários.

1. Instale as dependências de teste (se ainda não o fez):
   ```bash
   pipenv install --dev pytest
   ```

2. Execute os testes com o comando:
   ```bash
   pipenv run pytest -v
   ```
O Pytest detetará automaticamente os ficheiros dentro da pasta `tests/` e exibirá um relatório detalhado da execução.

----
## **⚙️ Instalação e Configuração**

### **Instalando pelo PyPI (Recomendado)**

1. Instale o pacote com o pip:
   ```bash
   pip install gitpr-cli
   ```
2. Na primeira execução, o assistente irá guiá-lo:
   ```bash
   $ gitpr
   ```
```bash
🚀 Intelligent PR Automation with AI

🔧 First run detected! Let's configure GitPR CLI.

🔑 Enter your GEMINI_API_KEY:

📄 Default output filename pattern [{branch}_{datetime}_PR_DESC.md]:
```
*Nota: A sua configuração será guardada com segurança no ficheiro `~/.gitpr/.env`.*

*Nota (atualizações): O GitPR é distribuído exclusivamente pelo PyPI. A cada execução verifica se foi publicada uma versão mais recente e, quando existe, **bloqueia a execução** e pede para executar `pip install --upgrade gitpr-cli`. Veja [gitpr.natanfiuza.dev.br/docs/auto-update](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=pt_pt).*

> **🔒 Nota de Segurança:** O GitPR CLI usa encriptação simétrica (Fernet). A sua chave de API é armazenada como um hash no ficheiro `.env`, e a chave mestra para desencriptação é gerada automaticamente em `~/.gitpr/secret.key`. **Nunca partilhe o seu ficheiro secret.key.**

### A Partir do Código Fonte

1. Clone o repositório: `git clone https://github.com/gitpr-cli/gitpr.git`

2. Entre na pasta: `cd gitpr`

3. Instale em modo editável:
```bash
pip install -e .
```
4. Execute: `gitpr`

> Prefere um ambiente isolado? Instale as dependências com `pipenv install google-genai openai python-dotenv click cryptography` e execute `pipenv run python src/main.py`.
>
> **Nota sobre o portão de atualização:** uma instalação do código-fonte reporta a versão que está no seu checkout, por isso uma árvore atrás da release publicada é travada no arranque. Veja [Instalar o GitPR a partir do código-fonte](docs/tutorial/install-from-source.pt_pt.md).

## **💻 Como Usar**

O GitPR possui um comportamento padrão poderoso e várias opções avançadas para auxiliá-lo no seu dia a dia como programador.

### **Comportamento Padrão (Pull Request)**
Simplesmente execute o comando puro no seu terminal:
```bash
gitpr
```
A ferramenta irá sincronizar com o remoto (`git fetch`), comparar as suas alterações com o ramo principal remoto (ex.: `origin/main`) e gerar um ficheiro Markdown (ex.: `feature-login_20260421110134_PR_DESC.md`) na raiz do seu projeto com a sugestão completa para o seu Pull Request.

### **Opções e Comandos Avançados**
Pode passar as seguintes *flags* para ações específicas:

* `gitpr demo`: **Visita guiada** sobre um diff de exemplo que acompanha a ferramenta — a mensagem de commit, a revisão de código e a descrição do pull request, produzidas pelo pipeline real sobre um exemplo gravado. Não precisa de chave de API, de repositório Git nem de ligação, o que faz dela a primeira coisa a correr numa máquina nova. Use `--scenario <name>` para outro exemplo, `--lang <code>` para outro idioma, `--no-tui` para texto simples. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_pt)
* `gitpr badge`: **Selo de adoção para o seu README.** Imprime o snippet Markdown — `--readme` imprime apenas a linha, `--style` escolhe o estilo do shields.io (`flat`, `flat-square`, `for-the-badge`). Nada é escrito no seu README. Os pull requests publicados trazem um selo próprio, com as contagens do linter do diff; `GITPR_BADGE=false` desliga-o. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/badge?lang=pt_pt)
* `gitpr config`: **Ecrã interativo de configuração.** Abre uma TUI master-detail para visualizar, editar, pesquisar e validar todas as configurações guardadas em `~/.gitpr/.env` (com encriptação de segredos e validação em tempo real). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=pt_pt)
* `gitpr release`: **Gerador de Changelog e Release Notes.** Analisa os commits desde a versão anterior, categoriza-os de acordo com Conventional Commits, sugere um bump semântico de versão, gera um resumo executivo com IA e opcionalmente publica a release na sua forge. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=pt_pt)
* `gitpr fix [<finding_id>]`: **Aplicação de correções de revisão e rollback.** Transforma os apontamentos da última revisão de código (`gitpr -r`) em patches unificados seguros e auditáveis. Inclui classificação de segurança (`safe`, `review_required`, `experimental`), aplicação em lote com `--all-safe`, confirmação com `--force` e rollback com `--rollback <patch-id>`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=pt_pt)
* `gitpr split`: **Divisor de commits atómicos.** Lê alterações não commitadas na árvore de trabalho, agrupa hunks por intenção usando IA e propõe commits atómicos ordenados sem alterar o conteúdo dos seus ficheiros (`--dry-run`, `--apply`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=pt_pt)
* `gitpr tests generate`: **Geração de suíte de testes com IA.** Analisa o seu diff, um ficheiro alvo (`--file`) ou um apontamento de revisão (`--finding`) e gera suítes de testes completas e executáveis (suporta pytest, jest, vitest, phpunit, pest). Use `--apply` para gravar em disco. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/tests-generate?lang=pt_pt)
* `gitpr mentor [<finding_id>]`: **Explicações Pedagógicas (Modo Mentor Júnior).** Desdobra os apontamentos da revisão de código com contexto educativo ("porque é que isto importa", analogia do mundo real, perguntas guiadas e conclusão principal) para apoiar a aprendizagem e a mentoria de programadores. Funciona de forma autónoma sobre os últimos apontamentos ou com `--finding <id>`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=pt_pt)
* `gitpr explain`: **Gerador do Guia do Revisor.** Gera um resumo conciso a explicar o que mudou, porque mudou, onde os revisores devem focar e riscos potenciais de regressão. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=pt_pt)
* `gitpr review-pr <pr_number>`: **Revisão de Pull Request Remoto.** Obtém e revê um pull request aberto diretamente na forge (GitHub, GitLab, Bitbucket, Azure DevOps) sem necessidade de checkout local do ramo. Use `--post-comment` para publicar a revisão como comentário no PR. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=pt_pt)
* `gitpr risk`: **Pontuação de Risco Local para Diffs.** Calcula uma pontuação de risco determinística e explicável (0.0 a 100.0) e distintivo (`LOW 🟢`, `MEDIUM 🟡`, `HIGH 🟠`, `CRITICAL 🔴`) através de sinais locais do repositório (caminhos críticos, testes em falta, migrações, histórico de bugs e constatações estáticas). Use `--file <ficheiro>`, `--format json`, `--base <ref>` ou `--no-history`. Automaticamente incluído em revisões de código (`GITPR_RISK_INCLUDE_IN_REVIEW=true`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=pt_pt)
* `gitpr policy`: **Política de qualidade partilhada pelo repositório.** Adota um **Policy Pack** YAML versionável — skills de revisão, regras de linter, overrides de severidade, caminhos críticos, pesos de risco e convenções de PR/commit — e regista a escolha em `.gitpr/policy.lock.yml`, para que a revisão, o linter e a pontuação de risco passem a correr sob a mesma política, com um checksum por pack. `list`, `validate`, `show`, `use`, `init`, `install`, `off`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=pt_pt)
* `gitpr baseline`: **Baseline e supressões auditáveis para adoção em legado.** Regista em `.gitpr/baseline.json` os apontamentos que o repositório já tem, por isso cada execução classifica cada apontamento como `new`, `existing`, `resolved`, `ignored` ou `accepted_debt` — e **só `new` bloqueia**. Toda supressão carrega um motivo, e a dívida aceite carrega um responsável e um prazo opcional. `create`, `show`, `validate`, `update`, `suppress`, `unsuppress`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=pt_pt)
* `gitpr check`: **Comando unificado de verificação para CI.** Consolida linter estático, deteção de segredos, bridges SAST externos (Semgrep, Gitleaks, Bandit), revisão de código por IA opcional, pontuação de risco e baseline num único comando de pipeline. Gera artefactos em **SARIF 2.1.0**, **JSON** ou **JUnit XML** com códigos de saída determinísticos (`0`, `1`, `2`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/check-ci?lang=pt_pt)
* `gitpr metrics`: **Registo local de utilização e painel de métricas.** Regista uma linha por comando executado num registo SQLite local e lê-o de volta: `export` (CSV/JSON), `bundle`, `merge`, `dashboard` (TUI com gráficos ASCII), `migrate`, `prune`, `purge`. Os custos usam uma tabela USD integrada, substituível por modelo via `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=pt_pt)
* `-c` ou `--commit`: Executa um `git diff` local e exibe **apenas a mensagem de commit sugerida**.
* `-r` ou `--review`: Realiza um **Code Review** detalhado das alterações locais.
* `-f` ou `--fullreview`: Realiza um **Code Review Completo** analisando todas as alterações desde o ramo remoto.
* `-i <ficheiro>` ou `--input <ficheiro>`: **Auditoria Completa de Ficheiro.** Deve ser usado juntamente com `-r` ou `-f`; ignora o histórico git e faz um Code Review do ficheiro inteiro. Excelente para atuar como consultor em refatoração de código legado.
* `--provider <gemini|deepseek|ollama>`: Força o uso de uma IA específica apenas para esta execução, ignorando a predefinição guardada no `.env`.
* `--lang <código>`: Força o idioma da interface para esta execução (ex.: `en_us`, `pt_pt`). Sobrescreve o `GITPR_LANG` do `.env` sem persistir a alteração.
* `-ch` ou `--chat`: Abre o **Chat Interativo de Pair Programming** — um terminal TUI onde a IA vê o seu diff atual e mantém uma conversa contextual. Possui memória por ramo, comandos slash (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patching (F5), atualização de diff (F2) e exportação de sessão (F6).
* `-l` ou `--linter`: Executa **apenas o linter estático local** (sem chamadas de IA). Ideal para uso em pipelines de CI/CD para bloquear código fora de conformidade.
* `--status`: Lista alterações de ficheiros não commitados categorizadas como **novos**, **modificados** e **eliminados** — rápido, sem IA, sem rede. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=pt_pt)
* `--no-unstaged-check`: Ignora a verificação de ficheiros unstaged antes do processamento de IA para uma única execução. Equivalente a `GITPR_SKIP_UNSTAGED_CHECK=true` para uma execução. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=pt_pt)
* `--no-suggest-reviewers`: Desativa o cálculo de sugestão automática de revisores no publicador de PR (predefinição ATIVADO). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=pt_pt)
* `--explain`: Inclui a secção Guia do Revisor ("Explain my PR") na descrição do Pull Request. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=pt_pt)
* `--init`: **Assistente interativo de forges SCM.** Deteta a forge do repositório (GitHub, GitLab, Bitbucket Cloud, Azure DevOps), configura o fornecedor e guarda o token de acesso de forma encriptada. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=pt_pt)
* `--linter-setup`: **Assistente interativo de linters externos.** Orienta a instalação e configuração de linters externos (ESLint, PHPCS, Stylelint) como bridge via Checkstyle XML. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=pt_pt)
* `--mcp`: Inicia o GitPR como um **servidor MCP** (Model Context Protocol) no transporte stdio. Permite integração com VS Code, Cursor, Claude Desktop e outros editores compatíveis com MCP — expondo todas as capacidades de IA do GitPR como ferramentas diretamente dentro do seu IDE. Também disponível como comando standalone `gitpr-mcp`.
* `--plugins`: Lista todos os **plugins instalados globalmente** — pacotes de linter personalizados de `~/.gitpr/plugins/linter/` e templates de prompt MCP de `~/.gitpr/plugins/prompts/`. Estes plugins aplicam-se a todos os seus projetos sem duplicação. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/plugins-system?lang=pt_pt)
* `--install`: **Assistente de Configuração Interativo.** Executa uma configuração guiada em 4 etapas: descarrega skill templates, instala Git Hooks, configura MCP para editores detetados e verifica/solicita a sua chave de API do fornecedor de IA. Cada etapa pede confirmação antes de prosseguir.
* `-ih` ou `--installhooks`: Instala automaticamente **Git Hooks locais** (`pre-commit` e `prepare-commit-msg`) no seu repositório.
* `-s` ou `--skill`: Cria os ficheiros de template de contexto da IA (`.gitpr.commit.md`, `.gitpr.pr.md`, `.gitpr.review.md`, `.gitpr.filereview.md`, `.gitpr.issue.md`, `.gitpr.blame.md`) e o Linter (`.gitpr.linter.yml`) em `.gitpr/skill/`.
* `-is` ou `--issue`: Gera automaticamente um rascunho de uma **Issue padronizada** e abre uma interface interativa (TUI) para edição ou envio direto via API REST. Esta funcionalidade possui **4 motores de contexto** dependendo da combinação de comandos:
  * **Issue de Código Novo (`gitpr -is`):** Lê o `git diff` atual. **Porquê usar:** Ideal para documentar rapidamente a tarefa que acabou de programar, antes de fazer commit.
  * **Issue de Épico/Release (`gitpr -is -ht`):** Lê o histórico completo do ramo atual (Git Log + Cache de PR). **Porquê usar:** Ideal para gerar documentação consolidada de uma release inteira ou de uma *feature* grande que levou vários dias/commits para ser concluída.
  * **Issue de Dívida Técnica/Arqueológica (`gitpr -is -b ficheiro:linhas`):** Lê a linha do tempo de uma regra de negócio específica. **Porquê usar:** Ideal para documentar dívida técnica, explicando como um bloco de código legado evoluiu e porque precisa de ser refatorado.
  * **Issue Retroativa de Pull Request (`gitpr -is --pr [número]`):** Lê um pull request existente (metadados, descrição e diff), com seletor interativo quando o número é omitido. **Porquê usar:** Ideal para documentar retroativamente um pull request que já está aberto ou integrado. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_pt)
* `-is --parent <N|URL>` / `--remove-from-projects`: **Sub-issues nativas do GitHub e limpeza de quadros de projetos.** Modificadores de `--issue` (não podem ser usados sozinhos): `--parent` (número da issue, `#N`, ou URL de issue do GitHub — incluindo uma issue de outro repositório, caso em que a pergunta de transferência é ignorada) associa a issue criada como sub-issue nativa do GitHub via GraphQL `addSubIssue`; `--remove-from-projects` remove-a de todos os quadros GitHub Projects v2 onde foi adicionada automaticamente. Ambas as etapas correm de forma independente e degradam graciosamente nas restantes forges. Ative a pergunta no formulário com o switch **Perguntar se Cria como Sub-issue** em `gitpr config` → **Issue** (`issue.sub_issue_enabled` em `.gitpr/conf/gitpr.config.yml`, fallback global `GITPR_ISSUE_SUBISSUE`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=pt_pt)
* **Transferência de Issue entre Repositórios:** Depois de criar uma issue com `gitpr -is`, oferece opcionalmente transferi-la para outro repositório da mesma forge (GitHub e GitLab). Opt-in por repositório via `issue.transfer_enabled` em `.gitpr/conf/gitpr.config.yml` (ou `gitpr config` → **Issue**), com `GITPR_ISSUE_TRANSFER` como fallback global. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=pt_pt)
* `--close-issue` / `--no-close-issue`: Controlam o **fecho automático da issue**. Depois de o `gitpr -is` criar uma issue no GitHub, a próxima execução de `gitpr` oferece adicionar `close #N` à descrição do Pull Request — o registo fica em `.gitpr/conf/github.yml`, que o GitPR adiciona ao `.gitignore` automaticamente. `--close-issue` aceita sem perguntar, `--no-close-issue` salta a verificação na execução e `GITPR_ISSUE_AUTOCLOSE=false` desliga a funcionalidade. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=pt_pt)
* **Publicador de PR (predefinido):** Executar `gitpr` gera a descrição do PR com IA, guarda o ficheiro `.md` em `.gitpr/reports/pr_desc/` e abre uma interface interativa no terminal (TUI) para rever, editar e publicar o Pull Request diretamente no GitHub, GitLab, Bitbucket ou Azure DevOps via REST API. Antes da geração, verifica se existem ficheiros não preparados (*unstaged*), calcula revisores sugeridos e oferece um modal para os gerir. Use `--no-publish` para guardar apenas o ficheiro do PR localmente sem abrir o publicador, ou `--no-edit` para fazer commit automático das alterações pendentes (com validação de lint), fazer *push* automático e publicar imediatamente — tratando da atualização de PRs existentes, de *auto-merge* opcional e de feedback claro de erro quando ocorrem conflitos de merge. Use `--base <branch>` para alterar o ramo de destino. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=pt_pt)
* `-h` ou `--help`: Mostra a ajuda geral com todas as opções. Use juntamente com outra flag para **ajuda contextual** (ex.: `gitpr -h --issue`, `gitpr -h --linter`) com um link direto para a documentação detalhada de cada funcionalidade.
* `-u` ou `--update`: Verifica no PyPI a versão mais recente do GitPR e mostra como atualizá-la (Auto-Updater).

> **⚙️ Nota Técnica (--hook):** O GitPR possui uma flag oculta `--hook <ficheiro>` que é acionada exclusivamente pelo sistema de Git Hooks em segundo plano. Permite que a IA injete a mensagem sugerida diretamente no ficheiro temporário do Git, sem poluir o seu terminal.
>
> **⚙️ Nota Técnica (--pre-save):** O GitPR possui uma flag oculta de debug `--pre-save` que pode ser combinada com qualquer comando de IA (ex.: `gitpr -c --pre-save`). Antes de cada chamada à IA, guarda o payload completo que será enviado ao modelo (system instruction + prompt + contadores de caracteres) num ficheiro `_{acao}-{datahora}.json` na pasta atual, e depois prossegue normalmente. Útil para inspecionar prompts muito grandes. Obs.: quando a resposta vem da cache local, nenhuma chamada é feita e nenhum ficheiro é gerado.

### 📦 Diffs Gigantes (Map-Reduce)

Quando o diff é demasiado grande para uma única chamada de IA (acima de ~90 mil tokens estimados), o GitPR divide-o automaticamente em lotes por ficheiro, pede à IA um resumo técnico de cada parte (Map) e unifica tudo na mensagem de commit, review ou descrição de PR final (Reduce). Sem flags — ativa sob demanda e mostra o progresso na consola.

📚 Documentação completa: [gitpr.natanfiuza.dev.br/docs/map-reduce-diff](https://gitpr.natanfiuza.dev.br/docs/map-reduce-diff?lang=pt_pt)

## 🛡️ Linter Local (Análise Estática e Segurança)

O GitPR CLI permite que defina regras rigorosas que serão validadas instantaneamente durante o `--review` ou `--fullreview`, sem depender de IA. Isto é ideal para impedir que erros comuns (como `console.log` ou IPs de teste) cheguem ao repositório.

### Como configurar o `.gitpr.linter.yml`:
Ao executar `gitpr --skill`, um template será gerado. Pode configurar regras usando Expressões Regulares (Regex):

```yaml
rules:
  - name: "check-localhost"
    extensions: ["js", "php"] # Extensões a serem validadas
    regex: 'http(s)?://(localhost|127\.0\.0\.1)' # O que procurar
    message: "🚨 Localhost usage detected in file {file_name}"
    ignore_comments: true # Ignora se a linha estiver comentada
    ignore_paths: # Pastas ou ficheiros ignorados (aceita *)
      - "vendor/*"
      - "node_modules/*"
```

O Linter analisa apenas as **linhas adicionadas** no seu `git diff`, garantindo uma execução focada e extremamente rápida. Se houver violações, estas aparecerão destacadas no topo do seu ficheiro de review.

### Linters Externos e Bridges SAST (Bridge via Checkstyle)

Se o seu projeto já usa ferramentas como ESLint, PHP_CodeSniffer, Stylelint, Semgrep, Gitleaks ou Bandit, o GitPR pode atuar como bridge — executando-as em segundo plano e filtrando erros **apenas das linhas que alterou** no seu diff atual. Qualquer linter ou scanner SAST que emita relatórios no formato `checkstyle` é suportado. Além disso, o GitPR inclui regras embutidas de verificação de segredos (secret scanning) para detetar chaves de API, tokens e credenciais antes que saiam da sua máquina.

Em vez de configurar o YAML manualmente, use o assistente interativo:

```bash
gitpr --linter-setup
```

O assistente apresenta presets pré-configurados (PHPCS, ESLint, Stylelint — controlados remotamente via `templates/gitpr.linter-presets.json`), orienta o comando de instalação nativa (ex.: `npm install --save-dev eslint`) e injeta o bloco `external_linters` correto no seu `.gitpr.linter.yml`.

Cada execução — manual via `--linter` ou automática antes dos commits — consolida as Regras Regex, Regras de Segurança Embutidas e Linters Externos num único relatório Markdown guardado em `.gitpr/reports/linter/` (personalizável via `OUTPUT_FILE_NAME_LINTER`). O relatório é gerado apenas quando há violações — execuções limpas não criam ficheiros.

## ⚡ Pontuação de Risco Local (gitpr risk)

O GitPR calcula uma pontuação de risco local, determinística e explicável (de `0.0` a `100.0`) para ficheiros modificados individualmente e para o pull request como um todo. Não requer acesso à rede, consome zero tokens de IA e avalia sinais do repositório e do Git offline:

* **Caminhos Críticos e Segurança (`+25`):** Autenticação, faturação, credenciais e módulos operacionais sensíveis.
* **Base de Dados e Infraestrutura (`+20`):** Migrações, definições de esquema, fluxos CI/CD, Docker e configurações Kubernetes.
* **Testes em Falta (`+15`):** Código de produção executável alterado sem atualizações de testes correspondentes no diff.
* **Sinais de Histórico (`+10` a `+20`):** Ficheiros associados a correções recentes de bugs, reversões ou elevada rotação de commits.
* **Constatações:** Constatações bloqueadoras (`+25`) ou críticas (`+15`) reportadas por linters estáticos ou scanner de segredos.
* **Presença de Testes (`-10`):** Crédito atenuante quando ficheiros de teste são adicionados ou alterados em conjunto com o código.

### Níveis de Risco e Distintivos

| Nível | Intervalo de Pontuação | Distintivo | Significado |
|---|---|---|---|
| **LOW** | 0.0 – 24.0 | `LOW 🟢` | Alterações de rotina com baixa probabilidade de regressão |
| **MEDIUM** | 25.0 – 49.0 | `MEDIUM 🟡` | Alterações moderadas exigindo vigilância normal de revisão |
| **HIGH** | 50.0 – 79.0 | `HIGH 🟠` | Alterações significativas tocando áreas críticas ou sem testes |
| **CRITICAL** | 80.0 – 100.0 | `CRITICAL 🔴` | Elevada exposição a regressões, bloqueadores ou impactos arquiteturais sensíveis |

### Fórmula de Agregação (50 / 30 / 20)

A pontuação agregada do PR combina:
* **50%**: Pontuação máxima de ficheiro individual
* **30%**: Média ponderada das pontuações dos ficheiros por linhas alteradas
* **20%**: Pontuação de evidências críticas agregadas

### Integração com Revisões

Quando ativado (`GITPR_RISK_INCLUDE_IN_REVIEW=true` em `~/.gitpr/.env`), o GitPR anexa automaticamente uma secção `## ⚡ Avaliação de Risco` aos relatórios de revisão gerados (`-r`, `-f`, `gitpr review-pr`) e direciona o foco do prompt de revisão por IA para áreas críticas.

```bash
gitpr risk                        # Calcula o risco do diff atual
gitpr risk --file src/auth.py     # Decompõe o risco de um ficheiro específico
gitpr risk --format json          # Saída JSON para pipelines de CI/CD
gitpr risk --base main            # Avalia em relação a uma referência git explícita
```

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/risk-scoring](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=pt_pt)

## 🧾 Adoção em legado: baseline e supressões auditáveis (gitpr baseline)

Adotar o GitPR num repositório que já carrega centenas de apontamentos é o momento em que a ferramenta é menos útil: o portão falha em problemas que ninguém nesta alteração introduziu, e as alternativas são desligá-lo ou gastar um sprint a corrigir código que ninguém está a mexer. Um **baseline** é o registo do que o repositório já tem, commitado no Git, para que cada execução classifique o que encontra em vez de partir do zero.

```bash
gitpr baseline create                    # Regista os apontamentos do diff atual
gitpr baseline show                      # Os apontamentos, as decisões e as contagens
gitpr baseline validate                  # Todo defeito do ficheiro — exit 1 em qualquer um
gitpr baseline update                    # Regista o diff de hoje de novo, mantendo as decisões
gitpr baseline suppress <id> --reason "…"    # Uma decisão sobre um apontamento
gitpr baseline unsuppress <id>           # Desfaz uma decisão
```

Uma supressão não é um filtro silencioso: carrega um **motivo**, um autor e uma data, e a dívida aceite carrega um **responsável** e um **prazo** opcional. `--scope finding|line|file|rule` amplia uma decisão para além de um apontamento, e tudo o que é mais amplo do que um apontamento vive em `.gitpr/baseline.overrides.yml`, onde é revisto junto com o código. Um checksum sobre o registo apanha uma edição feita fora do GitPR — o `gitpr baseline validate` nomeia a divergência em vez de aplicar o ficheiro. Um **Policy Pack** pode carregar um bloco `baseline:` próprio, aplicado em memória e atribuído ao pack.

Quatro variáveis em `~/.gitpr/.env`, também editáveis pelo `gitpr config` na secção **Baseline**:

| Chave | Predefinição | Efeito |
|---|---|---|
| `GITPR_BASELINE_ENABLED` | `true` | `false` → nenhuma execução lê o baseline: o comportamento de todas as versões anteriores, byte a byte |
| `GITPR_BASELINE_PATH` | *(vazio)* | `.gitpr/baseline.json`; um caminho relativo é resolvido a partir da raiz do repositório |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` | Um checksum divergente torna o registo inutilizável: os fluxos que bloqueiam recusam e saem com código diferente de zero |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` | `false` → `.gitpr/baseline.overrides.yml` não é lido |

Só um apontamento de nível `error` com status `new` sai com código diferente de zero, e só apontamentos `new` pontuam no risco — todo o resto chega ao relatório de risco como evidência de zero pontos com o seu status. O baseline nunca é enviado à IA, e nenhuma entrada guarda código ou segredo: o ficheiro é commitado, por isso só um digest da linha ofensora é mantido.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/baseline-suppressions](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=pt_pt)

## 🤝 Assinatura de Coautoria

Todas as mensagens de commit geradas pelo GitPR incluem automaticamente o trailer de coautoria:

```text
Co-Authored-By: Gitpr-cli <gitpr@natanfiuza.dev.br>
```

O trailer é anexado programaticamente (nunca pela IA) em todos os fluxos: sugestão na consola (`gitpr -c`), hook `prepare-commit-msg`, auto-commit (`--no-edit`), TUI de publicação de PR e a ferramenta MCP `generate_commit_message`. É idempotente — nunca é duplicado quando a mensagem já o contém — e permanece oculto do ecrã de edição da TUI, sendo injetado apenas na execução do commit.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/commit-message-ia](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=pt_pt)

## 🏷️ Selo de Pull Request

Todo o pull request que o GitPR publica traz um selo no rodapé do corpo, com o que o linter local contou naquele diff:

```text
GitPR | 0 errors · 2 warnings
```

É montado a partir de uma medição real, nunca de uma alegação: vermelho quando há um achado bloqueante, amarelo para aviso, verde quando as regras não encontraram nada — e **nenhum selo quando não há regras de linter configuradas**, porque um selo verde sobre um diff que ninguém verificou diria algo que o GitPR não pode sustentar. Vem ligado por predefinição; `GITPR_BADGE=false` desliga-o, e `gitpr --skill` é o que lhe dá regras para contar.

Para o seu próprio README existe um selo estático. O `gitpr badge --readme` imprime a linha e não escreve nada — colá-la é decisão sua:

[![GitPR](https://img.shields.io/badge/GitPR-quality--checked-blue)](https://gitpr.natanfiuza.dev.br/)

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/badge](https://gitpr.natanfiuza.dev.br/docs/badge?lang=pt_pt)

## 🔗 Fecho Automático da Issue (--close-issue)

`gitpr -is` cria uma issue, e o Pull Request é onde ela é fechada. Esta funcionalidade leva o número de um ponto ao outro: quando `F3` cria a issue no GitHub, o GitPR regista-a em `.gitpr/conf/github.yml` (adicionado ao `.gitignore` automaticamente) — uma issue de cada vez, a última vence.

Na execução seguinte do `gitpr`, antes de gerar a descrição, o GitPR verifica a issue registada no GitHub. Enquanto estiver aberta, oferece adicionar `close #N` ao corpo do Pull Request; a linha torna-se um parágrafo próprio no fim e nunca é duplicada. O merge do Pull Request fecha então a issue automaticamente.

| Flag / configuração | Efeito |
|---|---|
| `--close-issue` | Adiciona a linha sem perguntar (a issue continua a ser verificada) |
| `--no-close-issue` | Salta a verificação nesta execução — nenhum registo é lido e nenhuma chamada ao forge é feita |
| `GITPR_ISSUE_AUTOCLOSE=false` | Desliga a funcionalidade em todas as execuções; `--close-issue` não a reativa |
| `GITPR_ISSUE_AUTOCLOSE_TIMEOUT` | Segundos de espera pelo forge ao verificar a issue (predefinição `5`) |

Apenas GitHub; os outros forges saltam a funcionalidade em silêncio. Uma execução sem terminal não pergunta — use `--close-issue` para participar. O registo sobrevive a uma publicação que falhou ou foi cancelada e só é limpo depois de o corpo chegar ao forge; uma issue fechada, eliminada ou um número de pull request esquecem-se sozinhos, e um registo de outro repositório é ignorado e mantido.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/issue-autoclose](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=pt_pt)

## 🧠 Arquitetura Multi-Modelo (IA Agnóstica)

O GitPR não está preso a uma única Inteligência Artificial. Durante a configuração inicial, o utilizador pode escolher o seu motor padrão. Atualmente oferecemos suporte a:
* **Google Gemini** (Padrão: `gemini-pro-latest`)
* **DeepSeek** (Padrão: `deepseek-v4-pro`)
* **Ollama** (Local) — execute modelos localmente sem internet, totalmente compatível com o formato da API OpenAI

Pode alternar dinamicamente os modelos configurando as variáveis `GEMINI_API_MODEL_PRIMARY` ou `DEEPSEEK_API_MODEL_PRIMARY` no seu ficheiro `~/.gitpr/.env`, ou alternar em tempo real usando a flag `--provider`.

## 🎯 Sistema de "Skills" Personalizáveis (Prompt Engineering)

Em vez de esconder instruções de IA no código fonte, o GitPR usa ficheiros Markdown locais que atuam como *System Instructions*. Ao executar `gitpr -s`, os seguintes ficheiros são gerados em `.gitpr/skill/` para personalizar a "persona" da IA de acordo com as regras de negócio da sua empresa:

* `.gitpr.commit.md`: Regras para gerar mensagens de commit curtas.
* `.gitpr.pr.md`: Estrutura de tópicos obrigatória para a descrição do Pull Request.
* `.gitpr.review.md`: Define o foco arquitetural (ex.: SOLID, Clean Code) para análise do diff.
* `.gitpr.filereview.md`: Define regras rigorosas de coesão e acoplamento para auditoria completa de ficheiro (usado com `--input`).
* `.gitpr.issue.md`: Define a estrutura e o nível de detalhe necessários para gerar Issues padronizadas (usado com `--issue`).
* `.gitpr.blame.md`: Define o foco da análise arqueológica para rastreamento de código legado (usado com `--blame`).

## 🌐 Internacionalização (i18n)

O GitPR deteta automaticamente o idioma do seu sistema e exibe as mensagens no seu idioma nativo. O sistema i18n é inspirado no **helper `__()` do Laravel**:

* **Deteção automática:** Na primeira execução, o GitPR deteta o idioma do SO e guarda em `~/.gitpr/.env` (`GITPR_LANG`).
* **Ficheiros de tradução:** Os pacotes de idioma são descarregados automaticamente do repositório oficial para `~/.gitpr/langs/`.
* **5 idiomas:** Inglês, Português (Brasil), Português (Portugal), Espanhol e Francês. Os pacotes são versionados (`__lang_version__`) e atualizam-se automaticamente (OTA) quando é publicada uma nova versão de traduções.
* **Fallback em inglês:** Se uma tradução estiver em falta, o texto em inglês é exibido diretamente.
* **API do programador:** Use `from src.i18n import __` e envolva todas as strings de interface com `__("O seu texto aqui")`.
* **Placeholders:** Suporta parâmetros nomeados — `__("A descarregar {file}...", file="template.md")`.

Para forçar um idioma específico, defina `GITPR_LANG=pt_pt` ou `GITPR_LANG=en` no `~/.gitpr/.env`.

> 📖 **Guia completo do programador:** [gitpr.natanfiuza.dev.br/docs/i18n_explanation](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=pt_pt) — arquitetura, padrões de uso, precauções com import circular e como adicionar novos idiomas.

## 🔄 Versionamento e Sincronização Automática de Scripts de Hooks

O GitPR inclui um sistema automático de versionamento para scripts de Git hooks (`pre-commit`, `prepare-commit-msg`, `pre-push`, `post-checkout`, `post-merge`). Sempre que executa `gitpr`, o sistema verifica silenciosamente se os seus hooks instalados correspondem à versão mais recente e atualiza-os automaticamente se necessário — tudo respeitando a sua preferência de idioma.

**Como funciona:**
1. Lê `SCRIPTS_VERSION` e `SCRIPTS_INSTALLED_LANG` do `~/.gitpr/.env`
2. Compara com a versão mais recente (`__scripts_version__`) enviada com a sua release do GitPR, e com o idioma que pediu (`SCRIPTS_LANG`, vazio = seguir o idioma da interface)
3. Se as versões ou o idioma diferirem → descarrega e atualiza os hooks automaticamente
4. Se tudo corresponder → ignora completamente (leitura única do `.env`, zero I/O de rede)

**Exemplo:**
```bash
# Primeira execução — sem hooks instalados ainda
$ gitpr --installhooks
📥 A descarregar pre-commit...
📥 A descarregar prepare-commit-msg...
✅ Scripts sincronizados com sucesso!

# Execuções seguintes — verificações silenciosas
$ gitpr  # (sem saída = hooks estão atualizados)
```

O sistema suporta **5 idiomas**: Inglês (padrão), Português (Brasil), Português (Portugal), Francês e Espanhol. Os scripts são thin shims — a lógica real reside no CLI, pelo que mesmo hooks ligeiramente desatualizados continuam a funcionar corretamente.

📚 [Documentação Completa](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=pt_pt)

## 🔌 Integração MCP (Model Context Protocol)

O GitPR pode ser executado como um **servidor MCP**, expondo as suas capacidades com IA como ferramentas que o assistente de IA do seu editor pode invocar diretamente — sem precisar de terminal. Isto permite um fluxo de trabalho totalmente integrado onde pode gerar mensagens de commit, rever código, executar linters, rastrear origens de código e criar issues sem sair do seu IDE.

### Editores Compatíveis

| Editor | Ficheiro de Configuração |
| ------ | ------------------------ |
| **VS Code** | `.vscode/mcp.json` |
| **Cursor** | `.cursor/mcp.json` |
| **Claude Code** | `.mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Zed** | `settings.json` |

### Configuração Rápida

Use o instalador integrado para configurar o seu editor automaticamente:

```bash
gitpr-mcp --install vscode    # Cria .vscode/mcp.json
gitpr-mcp --install cursor      # Cria .cursor/mcp.json
gitpr-mcp --install claude-code # Cria .mcp.json
gitpr-mcp --install claude      # Atualiza config do Claude Desktop
gitpr-mcp --install zed         # Atualiza config do Zed
gitpr-mcp --install auto      # Auto-detectar e instalar para todos
```

O instalador cria o diretório de config se necessário, funde com qualquer
config existente (nunca sobrescreve outros servidores) e é seguro executar
múltiplas vezes.

> Configuração manual também é suportada — veja [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=pt_pt)
> para o formato JSON de cada editor.

Uma vez configurado, use linguagem natural no chat de IA do seu editor:

   * *"Revise as minhas alterações atuais"* → chama `review_code`
   * *"Gere uma mensagem de commit"* → chama `generate_commit_message`
   * *"Crie uma descrição de PR"* → chama `generate_pr_description`
   * *"Execute o linter no meu diff"* → chama `run_linter`

### Ferramentas MCP Disponíveis

| Ferramenta | Descrição |
| ---------- | --------- |
| `get_git_context` | Ramo atual, nome do repositório e URL do remote |
| `analyze_diff` | Diff git das alterações não commitadas |
| `get_full_diff` | Diff completo contra origin/main |
| `generate_commit_message` | Mensagem Conventional Commits gerada por IA |
| `review_code` | Code review com IA das alterações locais |
| `full_review` | Code review com IA de todas as alterações desde origin/main |
| `generate_pr_description` | Descrição completa de PR (título + corpo) |
| `run_linter` | Linter estático baseado no `.gitpr.linter.yml` |
| `analyze_blame` | Git blame + classificação por IA |
| `generate_issue` | Issue estruturada a partir de diff, histórico ou blame |
| `list_unstaged_files` | Alterações não commitadas categorizadas (novos/modificados/eliminados) |
| `analyze_unstaged_diff` | Diff apenas unstaged (working tree vs index) |
| `list_fix_candidates` | Candidatos de correção da última revisão: patch, classificação, id (somente leitura) |
| `review_remote_pr` | Revisão por IA de um pull request já aberto na forge, obtido pelo número (somente leitura) |
| `run_check` | Portão de qualidade estruturado para CI/Editor devolvendo apontamentos normalizados e estado |
| `publish_pull_request` | Publica ou atualiza um Pull Request na forge remota a partir de título e corpo |
| `get_baseline_status` | Resumo da baseline técnica: contagens por estado, principais regras, dívida suprimida e aceite com responsáveis e prazos, dívida em atraso e estado do checksum (somente leitura) |
| `get_usage_metrics` | Registo local de utilização numa janela: execuções, custo por modelo, módulos tocados, fornecedores e taxas de qualidade (somente leitura) |

### Invocação Direta via CLI

Todas as ferramentas MCP do GitPR podem ser invocadas diretamente do terminal sem iniciar o servidor stdio:

```bash
# Listar todas as ferramentas disponíveis com as suas assinaturas
gitpr-mcp --tool

# Invocar uma ferramenta específica
gitpr-mcp --tool get_git_context
gitpr-mcp --tool review_code
gitpr-mcp --tool generate_commit_message --tool-args '{"diff_text":"..."}'
gitpr-mcp --tool analyze_blame --tool-args '{"file_path":"src/main.py","start_line":"270","end_line":"284"}'
```

Ideal para scripts, pipelines de CI/CD e consultas pontuais onde não precisa de um servidor MCP persistente. A saída JSON vai para stdout; todas as mensagens de diagnóstico vão para stderr — seguro para pipe.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=pt_pt) — disponível em 5 idiomas (EN, PT-BR, PT-PT, ES, FR).

> 🧩 **Extensão Oficial para VS Code e Cursor** — Prefere comandos nativos no editor, botões na barra do Source Control e diagnósticos inline no separador `Problems`? Instale a extensão thin-client em [`extensions/vscode/`](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=pt_pt), alimentada pelo `gitpr-mcp`.

> 💬 **MCP Prompts** — O GitPR também expõe 7 modelos de mensagem predefinidos (prompts) para fluxos comuns como "Rever PR", "Gerar Mensagem de Commit" e "Criar Issue a partir do Diff". Consulte o [guia de MCP Prompts](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=pt_pt) para a lista completa.

## 🎯 Smart Excludes (Otimização de Tokens)

O GitPR remove automaticamente ficheiros que não são código do seu `git diff` antes de os enviar para a IA — reduzindo o consumo de tokens e os custos da API sem necessidade de configuração.

**Duas camadas de exclusões:**
- **Lockfiles e ficheiros gerados:** `package-lock.json`, `*.min.js`, `*.map`, `*.pyc`, `*.svg` e mais de 30 outros padrões definidos no [`gitpr.smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.smart-excludes.json)
- **Documentação em prosa:** `*.md`, `*.txt`, `*.rst`, `*.adoc`, `*.tex` e mais de 20 outras extensões definidas no [`gitpr.docs-smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.docs-smart-excludes.json)

**Rastreamento de documentação:** Mesmo que o conteúdo da documentação seja excluído do diff, o GitPR ainda informa à IA _quais_ ficheiros de documentação foram alterados, injetando os seus caminhos como metadados nas instruções do sistema. A IA tem contexto completo sobre as atualizações de documentação sem consumir tokens com o seu conteúdo.

**Benefícios:**
- ✅ Até **98% de redução de tokens** em branches com muita documentação
- ✅ **Respostas mais rápidas da IA** — menos texto para processar por chamada
- ✅ **Análise de maior qualidade** — IA foca nas alterações de código, não em markup
- ✅ **Configuração zero** — funciona automaticamente em cada execução, gerido remotamente

**Configuração local do projeto:** Cada projeto pode definir exclusões extra em `.gitpr/conf/gitpr.smart-excludes.json`. O ficheiro é criado automaticamente na primeira execução e fundido com a lista global em tempo de execução:

```json
{
  "_comment": "Exclusões específicas do projeto.",
  "excludes": [
    "dist/",
    "*.pyc",
    "build/",
    "node_modules/"
  ]
}
```

Adicione artefactos de build de frameworks específicos, pastas geradas ou qualquer padrão que se aplique apenas a este projeto. O ficheiro pode ser versionado — a sua equipa recebe as mesmas exclusões.

> 📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/smart-excludes](https://gitpr.natanfiuza.dev.br/docs/smart-excludes?lang=pt_pt) — disponível em 5 idiomas (EN, PT-BR, PT-PT, FR, ES).

## 📁 Estrutura de Diretórios de Saída

Por predefinição, o GitPR guarda todos os ficheiros gerados no diretório `.gitpr/reports/`, organizados por tipo de artefacto:

| Artefacto | Localização Predefinida |
|---|---|
| Descrição de PR | `.gitpr/reports/pr_desc/` |
| Code Review | `.gitpr/reports/review/` |
| Review Completo | `.gitpr/reports/full_review/` |
| Review de Ficheiro | `.gitpr/reports/file_review/` |
| Relatório de Blame | `.gitpr/reports/blame/` |
| Rascunho de Issue | `.gitpr/reports/issue/` |
| Relatório do Linter | `.gitpr/reports/linter/` |

Os diretórios são criados automaticamente na primeira utilização. **Retrocompatível:** se o seu `.env` já contém caminhos personalizados com separadores de diretório (ex.: `OUTPUT_FILE_NAME=/home/user/prs/my_pr.md`), estes são respeitados tal como estão — o GitPR apenas redireciona nomes de ficheiro simples para `.gitpr/reports/`.

## 📚 Documentação Técnica e Guias Avançados

Para manter este README conciso, detalhamos as implementações mais avançadas focadas em **DevOps** e **Integração Contínua** em documentos separados.

Se deseja implementar o GitPR como uma barreira de qualidade automatizada na sua equipa, confira os guias abaixo.

> 🌐 Cada guia está disponível em **5 idiomas** — adicione `.pt_br`, `.pt_pt`, `.fr_fr` ou `.es_es` antes da extensão `.md` para versões traduzidas (ex.: `docs/understanding_chat_functionality.pt_pt.md`). Inglês é o padrão sem sufixo.

### Chat e Recursos Interativos

* [**🧠 Chat Interativo (Pair Programming)**](https://gitpr.natanfiuza.dev.br/docs/understanding_chat_functionality?lang=pt_pt) — Como usar o chat com IA com memória, comandos slash, auto-patch e exportação de sessão.

### DevOps & CI/CD

* [**Git Hooks Locais (Shift-Left)**](https://gitpr.natanfiuza.dev.br/docs/git-hooks-locais?lang=pt_pt) — Como usar `gitpr --installhooks` para criar barreiras de qualidade na máquina do programador e usar IA para gerar mensagens de commit automaticamente.
* [**Versionamento e Sincronização de Scripts de Hooks**](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=pt_pt) — Como o sistema de versionamento automático e sincronização com suporte a i18n mantém os seus Git hooks sempre atualizados.
* [**Linter Estático Personalizável**](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=pt_pt) — Como criar regras de validação no `.gitpr.linter.yml`, integrar linters externos (ESLint, PHPCS, Stylelint) e gerar relatórios Markdown para CI/CD e hooks de pre-commit.
* [**Guia Prático de Expressões Regulares**](https://gitpr.natanfiuza.dev.br/docs/guia-regex-gitpr?lang=pt_pt) — Como escrever regras regex eficientes no `.gitpr.linter.yml` evitando *catastrophic backtracking*.
* [**Integração CI/CD (GitHub Actions)**](https://gitpr.natanfiuza.dev.br/docs/github-ci-linter?lang=pt_pt) — Como executar o GitPR no pipeline para bloquear "Merge" de PRs com violações.
* [**Varrimento de Segredos Embutido**](https://gitpr.natanfiuza.dev.br/docs/secret-scanning?lang=pt_pt) — As sete regras regex embutidas que acompanham o linter (chaves AWS, GitHub, Slack e Google, chaves privadas, URLs de base de dados e credenciais genéricas), como o ruleset é disposto em camadas e como desativá-lo com `GITPR_LINTER_SECURITY`.
* [**Bridges SAST (Semgrep, Gitleaks, Bandit)**](https://gitpr.natanfiuza.dev.br/docs/sast-bridges?lang=pt_pt) — Como as bridges opt-in correm ferramentas externas de segurança nos ficheiros alterados, normalizam os achados e fundem segredos confirmados com o ruleset regex.
* [**Testes e CI**](https://gitpr.natanfiuza.dev.br/docs/testing-and-ci?lang=pt_pt) — Como correr a suite pytest, os pins de ambiente e as guardas de rede do `tests/conftest.py`, e o que cada workflow do GitHub Actions verifica.

### Funcionalidades Principais

* [**Visita Guiada (gitpr demo)**](https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_pt) — Como o subcomando `gitpr demo` percorre a mensagem de commit, a revisão de código e a descrição do pull request sobre um exemplo gravado, sem chave de API, sem repositório e sem rede.
* [**Selo de Pull Request**](https://gitpr.natanfiuza.dev.br/docs/badge?lang=pt_pt) — O que diz o selo que o GitPR anexa aos pull requests publicados, onde é anexado, quando fica de fora e como imprimir o estático para o seu próprio README.
* [**Spinner Animado**](https://gitpr.natanfiuza.dev.br/docs/animated-spinner?lang=pt_pt) — Como o spinner em braille e as suas palavras de raciocínio são carregados, exibidos durante as chamadas de IA e mantidos em sincronia por OTA.
* [**Smart Cache (MD5)**](https://gitpr.natanfiuza.dev.br/docs/smart-cache?lang=pt_pt) — Como as respostas da IA são guardadas localmente por prompt, origem do diff e escopo de policy para que reexecuções não gastem tokens duas vezes.
* [**Pull Request (Modo Padrão)**](https://gitpr.natanfiuza.dev.br/docs/pr-descricao-padrao?lang=pt_pt) — Fluxo completo para gerar descrições de PR sem flags.
* [**Publicador de Pull Request (TUI)**](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=pt_pt) — Como rever e publicar Pull Requests diretamente no GitHub pelo terminal.
* [**Code Review com IA**](https://gitpr.natanfiuza.dev.br/docs/code-review-ia?lang=pt_pt) — Guia dos modos de review (`--review`, `--fullreview`), auditoria de ficheiros (`--input`) e revisão de pull request remoto (`gitpr review-pr`).
* [**Revisão de Pull Request Remoto (gitpr review-pr)**](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=pt_pt) — Como o subcomando `gitpr review-pr` revê um pull request já aberto na forge, obtendo o seu diff pela API sem fazer checkout da sua branch.
* [**Mensagens de Commit com IA**](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=pt_pt) — Como gerar mensagens no padrão Conventional Commits e integrar com Git Hooks.
* [**Geração de Issues e Interface TUI**](https://gitpr.natanfiuza.dev.br/docs/issue-tui-help?lang=pt_pt) — Como usar a interface gráfica de terminal (TUI) e os 3 motores de contexto para gerir Issues estruturadas.
* [**Opções de Geração de Issues (gitpr -is)**](https://gitpr.natanfiuza.dev.br/docs/gitpr-issue-option?lang=pt_pt) — Como o motor de contexto triplo (`gitpr -is`, `-is -ht`, `-is -b`) gera issues padronizadas no formato O Que/Porquê/Onde/Como.
* [**Fecho Automático da Issue (--close-issue)**](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=pt_pt) — Como a issue criada por `gitpr -is` é registada em `.gitpr/conf/github.yml`, a ordem dos gates que decide quando o próximo Pull Request oferece `close #N`, por que o registo sobrevive a uma publicação que falha e como a linha é impedida de ser duplicada.
* [**Issues a partir de Pull Requests (gitpr -is --pr)**](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_pt) — Como gerar issues retroativas a partir de um pull request existente indicando o número ou através do seletor TUI interativo sem gravar no registo local de fecho automático.
* [**Sub-issues Nativas do GitHub (gitpr -is --parent)**](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=pt_pt) — Como associar as issues criadas como sub-issues nativas do GitHub e removê-las de quadros do GitHub Projects v2.
* [**Transferência de Issue entre Repositórios**](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=pt_pt) — Como o `gitpr -is` oferece transferir uma issue recém-criada para outro repositório da mesma forge, como o recurso é ativado por repositório, quais fornecedores suportam a transferência nativa e como o fecho automático acompanha a issue transferida.
* [**Arqueólogo de Código (Git Blame)**](https://gitpr.natanfiuza.dev.br/docs/blame-arqueologo?lang=pt_pt) — Como rastrear a origem de regras de negócio com `git blame` e IA.
* [**Sistema de Skills e Templates**](https://gitpr.natanfiuza.dev.br/docs/skill-template?lang=pt_pt) — Como personalizar o comportamento da IA com ficheiros `.gitpr.*.md`.
* [**Notas de Versão e Changelog (gitpr release)**](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=pt_pt) — Como o subcomando `gitpr release` gera o changelog / as notas de versão de um repositório, sugere a próxima versão semântica e publica releases na forge.
* [**Comando Fix (gitpr fix)**](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=pt_pt) — Como o subcomando `gitpr fix` transforma os apontamentos da última revisão em patches que lê antes de tocarem a sua árvore, classifica cada um por segurança e desfaz um patch aplicado a pedido.
* [**Modo Mentor Júnior (gitpr mentor)**](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=pt_pt) — Explicações pedagógicas aditivas e opcionais (`--mentor` ou `gitpr mentor`) com analogias e conceitos-chave de engenharia.
* [**Comando Split (gitpr split)**](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=pt_pt) — Como o subcomando `gitpr split` lê uma árvore de trabalho com várias preocupações, agrupa os hunks por intenção com IA e transforma-os em commits atómicos ordenados, sem nunca escrever nos seus ficheiros.
* [**Pontuação de Risco Local (gitpr risk)**](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=pt_pt) — Como o comando `gitpr risk` avalia riscos de regressão, decompõe sinais (fórmula 50/30/20) e realça áreas de alto risco em revisões de código offline.
* [**Policy Packs (gitpr policy)**](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=pt_pt) — Como um repositório adota um Policy Pack versionável que transporta skills, regras de linter, overrides de severidade, caminhos críticos e pesos de risco em conjunto, a escada de precedência que combina os packs, o lockfile que a equipa commita e as três falhas que abortam em vez de degradar em silêncio.
* [**Baseline e Supressões Auditáveis (gitpr baseline)**](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=pt_pt) — Como um repositório legado regista os apontamentos que já tem, como cada execução os classifica como `new`, `existing`, `resolved`, `ignored` ou `accepted_debt`, porque é que só `new` bloqueia, o que o fingerprint faz hash e o que deixa de fora de propósito, os quatro escopos de uma supressão, o checksum que apanha uma edição manual e o bloco `baseline:` que um Policy Pack pode carregar.
* [**Comportamento com Ficheiros Untracked**](https://gitpr.natanfiuza.dev.br/docs/untracked-files?lang=pt_pt) — Porque é que o GitPR ignora ficheiros não rastreados por predefinição por segurança, economia de tokens e alinhamento com o ciclo de vida do Git.

### Configuração e Infraestrutura

* [**Extensão para Editores (VS Code e Cursor)**](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=pt_pt) — Extensão VSIX thin-client que aciona o `gitpr-mcp` via stdio para geração de commits no Source Control, code reviews em Markdown, publicação de PR em duas etapas e diagnósticos inline no separador `Problems`.
* [**Guia de Publicação no Marketplace**](https://gitpr.natanfiuza.dev.br/docs/marketplace-publishing-guide?lang=pt_pt) — Automação de release passo a passo para publicar a extensão de editor do GitPR no Visual Studio Marketplace e no Open VSX Registry.
* [**Ecrã de Configuração Interativo (gitpr config)**](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=pt_pt) — Interface de terminal master-detail para visualizar, editar e validar configurações no `~/.gitpr/.env`.
* [**Integração Multi-Forge SCM**](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=pt_pt) — Camada unificada de fornecedores SCM para GitHub, GitLab, Bitbucket Cloud e Azure DevOps com assistente `--init`.
* [**Revisores Sugeridos**](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=pt_pt) — Sugestão automática de revisores via Git blame das linhas adicionadas mapeadas para logins da forge.
* [**Telemetria de Utilização e Registo de Auditoria**](https://gitpr.natanfiuza.dev.br/docs/usage-log?lang=pt_pt) — Registo local de invocações e histórico de auditoria para rastrear execuções da CLI.
* [**Assistente de Instalação**](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=pt_pt) — Configuração guiada passo a passo para configurar o GitPR num novo projeto.
* [**Provedores de IA**](https://gitpr.natanfiuza.dev.br/docs/providers-ia?lang=pt_pt) — Configuração e seleção entre Google Gemini, DeepSeek e Ollama.
* [**Auto-Updater**](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=pt_pt) — Como funcionam a atualização automática e o bloqueio obrigatório de atualização do GitPR.
* [**Marcadores de Versão (Recursos OTA)**](https://gitpr.natanfiuza.dev.br/docs/version-markers?lang=pt_pt) — Como os marcadores de versão em `~/.gitpr/.env` acompanham e atualizam traduções OTA, palavras do spinner, smart excludes, presets do linter e scripts de hooks.
* [**Otimização de Tokens em Ficheiros de Contexto**](https://gitpr.natanfiuza.dev.br/docs/otimizacao-de-tokens?lang=pt_pt) — Normas para manter instruções `.gitpr.*.md` abaixo de 150 tokens, reduzindo a latência e as alucinações.
* [**Arquitetura**](https://gitpr.natanfiuza.dev.br/docs/ARCHITECTURE?lang=pt_pt) — Arquitetura do projeto, padrões de design e visão geral da stack técnica.
* [**Token GitHub (PAT) — Integração e Segurança**](https://gitpr.natanfiuza.dev.br/docs/github-pat-integration?lang=pt_pt) — Entenda como o GitPR cria issues diretamente no repositório com autenticação.
* [**Internacionalização (i18n)**](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=pt_pt) — Arquitetura, padrões de uso e como adicionar novos idiomas.
* [**Integração MCP**](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=pt_pt) — Conecte o GitPR ao VS Code, Cursor e Claude Desktop via Model Context Protocol.
* [**MCP Prompts**](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=pt_pt) — Modelos de mensagem predefinidos (7 prompts, 35 variantes de idioma) para fluxos comuns no chat de IA do seu editor.
* [**MCP Tool Annotations**](https://gitpr.natanfiuza.dev.br/docs/mcp-annotations?lang=pt_pt) — Dicas de integração com IDEs (`readOnlyHint`, `destructiveHint`) para comportamento de IU mais inteligente e execução segura de ferramentas.
* [**Métricas e Telemetria**](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=pt_pt) — Analytics local offline para métricas de utilização da equipa, relatórios CSV exportáveis e dashboard TUI interativo.

## ⚡ Sistema de Cache Local (Poupança de Cota)

O GitPR possui um motor de cache inteligente baseado em **MD5**. Sempre que executa um comando (`--review`, `--commit`, etc.), a ferramenta gera um hash exato do seu código atual (diff) e das instruções.
Se executar o mesmo comando novamente sem alterar o código, o GitPR interceta o pedido e devolve o resultado instantaneamente (em milissegundos) da pasta `~/.gitpr/cache/prompts/`, poupando o seu tempo e as suas quotas da API!

## 🔄 Auto-Updater (Atualização Over-The-Air)

Nunca mais se preocupe em descarregar novas versões manualmente. O GitPR possui um Guardião de Conexão e um atualizador integrado:
* Verifica a disponibilidade de rede antes de iniciar para não bloquear o seu fluxo de trabalho offline.
* A cada execução, verifica no PyPI se foi publicada uma versão mais recente (com cache de 24 horas).
* Quando existe uma versão mais recente, **bloqueia a execução** e pede para executar `pip install --upgrade gitpr-cli`.
* Pode forçar a verificação a qualquer momento com `gitpr --update` ou `gitpr -u` — mostra o comando de atualização sem instalar nada.
* Scripts, Git hooks, o servidor MCP e a ajuda contextual nunca são bloqueados.

## Publicação no PyPI

```bash
pipenv run python -m build
pipenv run twine upload dist/*
```
## **🤝 Como Contribuir**

Contribuições são muito bem-vindas! Para contribuir:

1. Faça um fork do projeto.
2. Crie um ramo para a sua *feature* (git checkout -b feature/NovaFuncionalidade).
3. Faça commit das suas alterações (git commit -m 'feat: adiciona nova funcionalidade'). Dica: Use o próprio GitPR para gerar esta mensagem! 😄
4. Faça push para o ramo (git push origin feature/NovaFuncionalidade).
5. Abra um Pull Request.

## **✨ Agradecimentos e Autoria**

Projeto idealizado e desenvolvido por:

**Natan Fiuza** - [contato@natanfiuza.dev.br](mailto:contato@natanfiuza.dev.br)

## **📄 Licença**

Este projeto está licenciado sob a **GNU Lesser General Public License v2.1 (LGPL-2.1)**. Veja o ficheiro LICENSE para mais detalhes.
