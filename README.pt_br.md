# **GitPR CLI 🚀** — Português (Brasil)

<p align="center">
  <img src="https://raw.githubusercontent.com/natanfiuza/gitpr/main/docs/logo.png" alt="GitPR Logo" width="150">
</p>

<p align="center">
  <a href="https://gitpr.natanfiuza.dev.br/"><img src="https://img.shields.io/badge/GitPR-quality--checked-blue" alt="GitPR"></a>
</p>

O GitPR CLI é uma ferramenta de automação via linha de comando que usa inteligência artificial do **Google Gemini**, **DeepSeek** e **Ollama** para analisar suas alterações de código (git diff) ou arquivos inteiros. A ferramenta gera automaticamente mensagens de commit no padrão *Conventional Commits*, descrições detalhadas de Pull Request e revisões profundas de código com foco em reduzir dívida técnica.

🌐 **Site:** [gitpr.natanfiuza.dev.br](https://gitpr.natanfiuza.dev.br/) · 📂 **Repositório:** [https://github.com/gitpr-cli/gitpr.git](https://github.com/gitpr-cli/gitpr.git)

----

## ⚡ **Início Rápido**

### **1. Instalação via PyPI**

Instale o GitPR CLI usando o `pip`:

```bash
pip install gitpr-cli
```

### **2. Vendo Funcionar (Sem Configuração)**

O GitPR traz um tour guiado sobre um diff de exemplo. Ele não precisa de chave de API, de repositório Git nem de conexão:

```bash
gitpr demo
```

> **Tour Guiado:** Seis telas percorrendo um exemplo real — o diff, a mensagem de commit, a revisão de código e a descrição do pull request — com as respostas gravadas uma vez e reproduzidas. Use `--no-tui` para texto simples e `--scenario security-issue` para o outro exemplo.  
> 📖 **Documentação completa:** [https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_br](https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_br)

### **3. Inicializando em um Novo Repositório**

Para inicializar o GitPR na pasta de um novo repositório, execute:

```bash
gitpr --install
```

> **Configuração Guiada:** Configuração guiada que baixa templates de skill, instala Git Hooks, configura MCP para seus editores e verifica a chave de API do seu provedor de IA.  
> 📖 **Documentação completa:** [https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=pt_br](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=pt_br)

## **🛠️ Tecnologias e Bibliotecas Utilizadas**

Este projeto foi desenvolvido em Python e utiliza as seguintes bibliotecas principais:

* [**Click**](https://click.palletsprojects.com/): Para criar uma interface de linha de comando (CLI) robusta e amigável.
* [**Google GenAI**](https://pypi.org/project/google-genai/): SDK oficial para integração direta com a API do Gemini.
* [**OpenAI**](https://pypi.org/project/openai/): Biblioteca utilizada devido à sua total compatibilidade com a poderosa API da **DeepSeek**.
* [**Python-dotenv**](https://pypi.org/project/python-dotenv/): Para o gerenciamento seguro de variáveis de ambiente.
* [**Pytest**](https://docs.pytest.org/): Para executar testes unitários de forma simples, colorida e legível no console.
* [**Cryptography**](https://cryptography.io/): Para garantir que sua `GEMINI_API_KEY` seja armazenada de forma encriptada e segura em disco.
* [**PyYAML**](https://pyyaml.org/): Usado para ler e processar as regras personalizadas de análise estática do arquivo `.gitpr.linter.yml`.
* [**Textual**](https://textual.textualize.io/): Biblioteca poderosa para criação de Interfaces Gráficas de Terminal (TUI), usada no painel interativo de geração e edição de issues.
* [**Requests**](https://pypi.org/project/requests/): Biblioteca elegante e robusta para requisições HTTP, usada para comunicação com a API REST do GitHub.
* [**MCP**](https://pypi.org/project/mcp/): SDK oficial Python para o Model Context Protocol, permitindo que o GitPR se integre diretamente com editores e IDEs com tecnologia de IA.

----

## 🧪 Executando Testes

Para garantir que a lógica de captura do Git e a integração com a IA estão funcionando corretamente, utilizamos testes unitários.

1. Instale as dependências de teste (se ainda não o fez):
   ```bash
   pipenv install --dev pytest
   ```

2. Execute os testes com o comando:
   ```bash
   pipenv run pytest -v
   ```
O Pytest detectará automaticamente os arquivos dentro da pasta `tests/` e exibirá um relatório detalhado da execução.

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
*Nota: Sua configuração será salva com segurança no arquivo `~/.gitpr/.env`.*

*Nota (atualizações): O GitPR é distribuído exclusivamente pelo PyPI. A cada execução ele verifica se uma versão mais nova foi publicada e, quando existe, **bloqueia a execução** e pede para rodar `pip install --upgrade gitpr-cli`. Veja [gitpr.natanfiuza.dev.br/docs/auto-update](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=pt_br).*

> **🔒 Nota de Segurança:** O GitPR CLI usa criptografia simétrica (Fernet). Sua chave de API é armazenada como um hash no arquivo `.env`, e a chave mestra para descriptografia é gerada automaticamente em `~/.gitpr/secret.key`. **Nunca compartilhe seu arquivo secret.key.**

### A Partir do Código Fonte

1. Clone o repositório: `git clone https://github.com/gitpr-cli/gitpr.git`

2. Entre na pasta: `cd gitpr`

3. Instale em modo editável:
```bash
pip install -e .
```
4. Execute: `gitpr`

> Prefere um ambiente isolado? Instale as dependências com `pipenv install google-genai openai python-dotenv click cryptography` e rode `pipenv run python src/main.py`.
>
> **Nota sobre o portão de atualização:** uma instalação do fonte reporta a versão que está no seu checkout, então uma árvore atrás da release publicada é barrada na inicialização. Veja [Instalando o GitPR do código-fonte](docs/tutorial/install-from-source.pt_br.md).

## **💻 Como Usar**

O GitPR possui um comportamento padrão poderoso e várias opções avançadas para auxiliá-lo no seu dia a dia como desenvolvedor.

### **Comportamento Padrão (Pull Request)**
Simplesmente execute o comando puro no seu terminal:
```bash
gitpr
```
A ferramenta irá sincronizar com o remoto (`git fetch`), comparar suas alterações com a branch principal remota (ex.: `origin/main`) e gerar um arquivo Markdown (ex.: `feature-login_20260421110134_PR_DESC.md`) na raiz do seu projeto com a sugestão completa para o seu Pull Request.

### **Opções e Comandos Avançados**
Você pode passar as seguintes *flags* para ações específicas:

* `gitpr demo`: **Tour guiado** sobre um diff de exemplo que acompanha a ferramenta — a mensagem de commit, a revisão de código e a descrição do pull request, produzidas pelo pipeline real sobre um exemplo gravado. Não precisa de chave de API, de repositório Git nem de conexão, o que faz dele a primeira coisa a rodar numa máquina nova. Use `--scenario <name>` para outro exemplo, `--lang <code>` para outro idioma, `--no-tui` para texto simples. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_br)
* `gitpr badge`: **Selo de adoção para o seu README.** Imprime o snippet Markdown — `--readme` imprime apenas a linha, `--style` escolhe o estilo do shields.io (`flat`, `flat-square`, `for-the-badge`). Nada é escrito no seu README. Pull requests publicados carregam um selo próprio, com as contagens do linter do diff; `GITPR_BADGE=false` desliga. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/badge?lang=pt_br)
* `gitpr config`: **Tela interativa de configuração.** Abre uma TUI master-detail para visualizar, editar, buscar e validar todas as configurações armazenadas em `~/.gitpr/.env` (com encriptação de segredos e validação em tempo real). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=pt_br)
* `gitpr release`: **Gerador de Changelog e Release Notes.** Escaneia os commits desde a versão anterior, categoriza-os de acordo com Conventional Commits, sugere um bump semântico de versão, gera um resumo executivo com IA e opcionalmente publica a release na sua forge. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=pt_br)
* `gitpr fix [<finding_id>]`: **Aplicação de correções de revisão e rollback.** Transforma os apontamentos da última revisão de código (`gitpr -r`) em patches unificados seguros e auditáveis. Inclui classificação de segurança (`safe`, `review_required`, `experimental`), aplicação em lote com `--all-safe`, confirmação com `--force` e rollback com `--rollback <patch-id>`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=pt_br)
* `gitpr split`: **Divisor de commits atômicos.** Lê alterações não commitadas na árvore de trabalho, agrupa hunks por intenção usando IA e propõe commits atômicos ordenados sem alterar o conteúdo dos seus arquivos (`--dry-run`, `--apply`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=pt_br)
* `gitpr tests generate`: **Geração de suíte de testes com IA.** Analisa seu diff, um arquivo alvo (`--file`) ou um apontamento de revisão (`--finding`) e gera suítes de testes completas e executáveis (suporta pytest, jest, vitest, phpunit, pest). Use `--apply` para gravar em disco. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/tests-generate?lang=pt_br)
* `gitpr mentor [<finding_id>]`: **Explicações Pedagógicas (Modo Mentor Júnior).** Detalha os apontamentos da revisão com contexto educativo ("por que isso importa", analogia do mundo real, perguntas guiadas e lição principal) para apoiar o aprendizado e a mentoria de desenvolvedores. Funciona de forma isolada sobre a última revisão ou com `--finding <id>`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=pt_br)
* `gitpr explain`: **Gerador do Guia do Revisor.** Gera um resumo conciso explicando o que mudou, por que mudou, onde os revisores devem focar e riscos potenciais de regressão. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=pt_br)
* `gitpr review-pr <pr_number>`: **Revisão de Pull Request Remoto.** Busca e revisa um pull request aberto diretamente na forge (GitHub, GitLab, Bitbucket, Azure DevOps) sem precisar fazer checkout local da branch. Use `--post-comment` para publicar a revisão como comentário no PR. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=pt_br)
* `gitpr risk`: **Pontuação de Risco Local para Diffs.** Calcula uma pontuação de risco determinística e explicável (0.0 a 100.0) e insígnia (`LOW 🟢`, `MEDIUM 🟡`, `HIGH 🟠`, `CRITICAL 🔴`) usando sinais locais do repositório (caminhos críticos, testes ausentes, migrações, histórico de bugs e apontamentos estáticos). Use `--file <caminho>`, `--format json`, `--base <ref>` ou `--no-history`. Automaticamente incluído em revisões de código (`GITPR_RISK_INCLUDE_IN_REVIEW=true`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=pt_br)
* `gitpr policy`: **Política de qualidade compartilhada pelo repositório.** Adota um **Policy Pack** YAML versionável — skills de review, regras de linter, overrides de severidade, caminhos críticos, pesos de risco e convenções de PR/commit — e registra a escolha em `.gitpr/policy.lock.yml`, então o review, o linter e o score de risco passam a rodar sob a mesma política, com um checksum por pack. `list`, `validate`, `show`, `use`, `init`, `install`, `off`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=pt_br)
* `gitpr baseline`: **Baseline e supressões auditáveis para adoção em legado.** Registra em `.gitpr/baseline.json` os apontamentos que o repositório já tem, então cada execução classifica cada apontamento como `new`, `existing`, `resolved`, `ignored` ou `accepted_debt` — e **só `new` bloqueia**. Toda supressão carrega um motivo, e a dívida aceita carrega um responsável e um prazo opcional. `create`, `show`, `validate`, `update`, `suppress`, `unsuppress`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=pt_br)
* `gitpr check`: **Comando unificado de verificação para CI.** Consolida linter estático, varredura de segredos, bridges SAST externos (Semgrep, Gitleaks, Bandit), revisão de código por IA opcional, pontuação de risco e baseline em um único comando de pipeline. Gera artefatos em **SARIF 2.1.0**, **JSON** ou **JUnit XML** com códigos de saída determinísticos (`0`, `1`, `2`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/check-ci?lang=pt_br)
* `gitpr metrics`: **Registro local de uso e painel de métricas.** Registra uma linha por comando executado em um ledger SQLite local e o lê de volta: `export` (CSV/JSON), `bundle`, `merge`, `dashboard` (TUI com gráficos ASCII), `migrate`, `prune`, `purge`. Os custos usam uma tabela USD embutida, sobrescrita por modelo via `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=pt_br)
* `-c` ou `--commit`: Executa um `git diff` local e exibe **apenas a mensagem de commit sugerida**.
* `-r` ou `--review`: Realiza um **Code Review** detalhado das alterações locais.
* `-f` ou `--fullreview`: Realiza um **Code Review Completo** analisando todas as alterações desde a branch remota.
* `-i <arquivo>` ou `--input <arquivo>`: **Auditoria Completa de Arquivo.** Deve ser usado junto com `-r` ou `-f`; ignora o histórico git e faz um Code Review do arquivo inteiro. Excelente para atuar como consultor em refatoração de código legado.
* `--provider <gemini|deepseek|ollama>`: Força o uso de uma IA específica apenas para esta execução, ignorando o padrão salvo no `.env`.
* `--lang <codigo>`: Força o idioma da interface para esta execução (ex.: `en_us`, `pt_br`). Sobrescreve o `GITPR_LANG` do `.env` sem persistir a alteração.
* `-ch` ou `--chat`: Abre o **Chat Interativo de Pair Programming** — um terminal TUI onde a IA enxerga seu diff atual e mantém uma conversa contextual. Possui memória por branch, comandos slash (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patching (F5), atualização de diff (F2) e exportação de sessão (F6).
* `-l` ou `--linter`: Executa **apenas o linter estático local** (sem chamadas de IA). Ideal para uso em pipelines de CI/CD para bloquear código fora de conformidade.
* `--status`: Lista alterações de arquivos não commitados categorizadas como **novos**, **modificados** e **deletados** — rápido, sem IA, sem rede. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=pt_br)
* `--no-unstaged-check`: Pula a verificação de arquivos unstaged antes do processamento de IA para uma única execução. Equivalente a `GITPR_SKIP_UNSTAGED_CHECK=true` para uma execução. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=pt_br)
* `--no-suggest-reviewers`: Desativa o cálculo automático de sugestão de revisores no publicador de PR (padrão ATIVADO). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=pt_br)
* `--explain`: Inclui a seção Guia do Revisor ("Explain my PR") na descrição do Pull Request. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=pt_br)
* `--init`: **Assistente interativo de forges SCM.** Detecta a forge do repositório (GitHub, GitLab, Bitbucket Cloud, Azure DevOps), configura o provedor e armazena o token de acesso de forma encriptada. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=pt_br)
* `--linter-setup`: **Assistente interativo de linters externos.** Orienta a instalação e configuração de linters externos (ESLint, PHPCS, Stylelint) como bridge via Checkstyle XML. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=pt_br)
* `--mcp`: Inicia o GitPR como um **servidor MCP** (Model Context Protocol) no transporte stdio. Permite integração com VS Code, Cursor, Claude Desktop e outros editores compatíveis com MCP — expondo todas as capacidades de IA do GitPR como ferramentas diretamente dentro do seu IDE. Também disponível como comando standalone `gitpr-mcp`.
* `--plugins`: Lista todos os **plugins instalados globalmente** — pacotes de linter customizados de `~/.gitpr/plugins/linter/` e templates de prompt MCP de `~/.gitpr/plugins/prompts/`. Estes plugins aplicam-se a todos os seus projetos sem duplicação. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/plugins-system?lang=pt_br)
* `--install`: **Assistente de Configuração Interativo.** Executa uma configuração guiada em 4 etapas: baixa skill templates, instala Git Hooks, configura MCP para editores detetados e verifica/solicita sua chave de API do provedor de IA. Cada etapa pede confirmação antes de prosseguir.
* `-ih` ou `--installhooks`: Instala automaticamente **Git Hooks locais** (`pre-commit` e `prepare-commit-msg`) no seu repositório.
* `-s` ou `--skill`: Cria os arquivos de template de contexto da IA (`.gitpr.commit.md`, `.gitpr.pr.md`, `.gitpr.review.md`, `.gitpr.filereview.md`, `.gitpr.issue.md`, `.gitpr.blame.md`) e o Linter (`.gitpr.linter.yml`) em `.gitpr/skill/`.
* `-is` ou `--issue`: Gera automaticamente um rascunho de uma **Issue padronizada** e abre uma interface interativa (TUI) para edição ou envio direto via API REST. Esta funcionalidade possui **4 motores de contexto** dependendo da combinação de comandos:
  * **Issue de Código Novo (`gitpr -is`):** Lê o `git diff` atual. **Por que usar:** Ideal para documentar rapidamente a tarefa que você acabou de programar, antes de commitar.
  * **Issue de Épico/Release (`gitpr -is -ht`):** Lê o histórico completo da branch atual (Git Log + Cache de PR). **Por que usar:** Ideal para gerar documentação consolidada de uma release inteira ou de uma *feature* grande que levou vários dias/commits para ser concluída.
  * **Issue de Dívida Técnica/Arqueológica (`gitpr -is -b arquivo:linhas`):** Lê a linha do tempo de uma regra de negócio específica. **Por que usar:** Ideal para documentar dívida técnica, explicando como um bloco de código legado evoluiu e por que ele precisa ser refatorado.
  * **Issue Retroativa de Pull Request (`gitpr -is --pr [número]`):** Lê um pull request existente (metadados, descrição e diff), com seletor interativo quando o número é omitido. **Por que usar:** Ideal para documentar retroativamente um pull request que já está aberto ou mesclado. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_br)
* `-is --parent <N|URL>` / `--remove-from-projects`: **Sub-issues nativas do GitHub e limpeza de quadros de projetos.** Modificadores de `--issue` (não podem ser usados sozinhos): `--parent` (número da issue, `#N`, ou URL de issue do GitHub — incluindo uma issue de outro repositório, caso em que a pergunta de transferência é ignorada) vincula a issue criada como sub-issue nativa do GitHub via GraphQL `addSubIssue`; `--remove-from-projects` a remove de todos os quadros GitHub Projects v2 onde ela foi adicionada automaticamente. Ambas as etapas rodam de forma independente e degradam graciosamente nas demais forges. Ative a pergunta no formulário com o switch **Perguntar se Cria como Sub-issue** em `gitpr config` → **Issue** (`issue.sub_issue_enabled` em `.gitpr/conf/gitpr.config.yml`, fallback global `GITPR_ISSUE_SUBISSUE`). 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=pt_br)
* **Transferência de Issue entre Repositórios:** Depois de criar uma issue com `gitpr -is`, oferece opcionalmente transferi-la para outro repositório da mesma forge (GitHub e GitLab). Opt-in por repositório via `issue.transfer_enabled` em `.gitpr/conf/gitpr.config.yml` (ou `gitpr config` → **Issue**), com `GITPR_ISSUE_TRANSFER` como fallback global. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=pt_br)
* `--close-issue` / `--no-close-issue`: Controlam o **fechamento automático da issue**. Depois que `gitpr -is` cria uma issue no GitHub, a próxima execução de `gitpr` oferece adicionar `close #N` à descrição do Pull Request — o registro fica em `.gitpr/conf/github.yml`, que o GitPR adiciona ao `.gitignore` automaticamente. `--close-issue` aceita sem perguntar, `--no-close-issue` pula a verificação na execução e `GITPR_ISSUE_AUTOCLOSE=false` desliga a funcionalidade. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=pt_br)
* **Publicador de PR (padrão):** Executar `gitpr` gera a descrição do PR com IA, salva o arquivo `.md` em `.gitpr/reports/pr_desc/` e abre uma interface interativa no terminal (TUI) para revisar, editar e publicar o Pull Request diretamente no GitHub, GitLab, Bitbucket ou Azure DevOps via REST API. Antes da geração, verifica se há arquivos não commitados (unstaged), calcula revisores sugeridos e oferece um modal para gerenciá-los. Use `--no-publish` para salvar apenas o arquivo do PR localmente sem abrir o publicador, ou `--no-edit` para fazer auto-commit das alterações pendentes (com validação de lint), auto-push e publicar imediatamente — tratando atualizações de PRs existentes, auto-merge opcional e feedback claro de erro quando ocorrem conflitos de merge. Use `--base <branch>` para alterar a branch de destino. 📖 [Documentação completa](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=pt_br)
* `-h` ou `--help`: Mostra a ajuda geral com todas as opções. Use junto com outra flag para **ajuda contextual** (ex.: `gitpr -h --issue`, `gitpr -h --linter`) com um link direto para a documentação detalhada de cada funcionalidade.
* `-u` ou `--update`: Verifica no PyPI a versão mais recente do GitPR e mostra como atualizá-la (Auto-Updater).

> **⚙️ Nota Técnica (--hook):** O GitPR possui uma flag oculta `--hook <arquivo>` que é acionada exclusivamente pelo sistema de Git Hooks em segundo plano. Ela permite que a IA injete a mensagem sugerida diretamente no arquivo temporário do Git, sem poluir seu terminal.
>
> **⚙️ Nota Técnica (--pre-save):** O GitPR possui uma flag oculta de debug `--pre-save` que pode ser combinada com qualquer comando de IA (ex.: `gitpr -c --pre-save`). Antes de cada chamada à IA, ela salva o payload completo que será enviado ao modelo (system instruction + prompt + contadores de caracteres) em um arquivo `_{acao}-{datahora}.json` na pasta atual, e depois prossegue normalmente. Útil para inspecionar prompts muito grandes. Obs.: quando a resposta vem do cache local, nenhuma chamada é feita e nenhum arquivo é gerado.

### 📦 Diffs Gigantes (Map-Reduce)

Quando o diff é grande demais para uma única chamada de IA (acima de ~90 mil tokens estimados), o GitPR o divide automaticamente em lotes por arquivo, pede à IA um resumo técnico de cada parte (Map) e unifica tudo na mensagem de commit, review ou descrição de PR final (Reduce). Sem flags — ativa sob demanda e mostra o progresso no console.

📚 Documentação completa: [gitpr.natanfiuza.dev.br/docs/map-reduce-diff](https://gitpr.natanfiuza.dev.br/docs/map-reduce-diff?lang=pt_br)

## 🛡️ Linter Local (Análise Estática e Segurança)

O GitPR CLI permite que você defina regras rigorosas que serão validadas instantaneamente durante o `--review` ou `--fullreview`, sem depender de IA. Isso é ideal para impedir que erros comuns (como `console.log` ou IPs de teste) cheguem ao repositório.

### Como configurar o `.gitpr.linter.yml`:
Ao executar `gitpr --skill`, um template será gerado. Você pode configurar regras usando Expressões Regulares (Regex):

```yaml
rules:
  - name: "check-localhost"
    extensions: ["js", "php"] # Extensões a serem validadas
    regex: 'http(s)?://(localhost|127\.0\.0\.1)' # O que procurar
    message: "🚨 Localhost usage detected in file {file_name}"
    ignore_comments: true # Ignora se a linha estiver comentada
    ignore_paths: # Pastas ou arquivos ignorados (aceita *)
      - "vendor/*"
      - "node_modules/*"
```

O Linter analisa apenas as **linhas adicionadas** no seu `git diff`, garantindo uma execução focada e extremamente rápida. Se houver violações, elas aparecerão destacadas no topo do seu arquivo de review.

### Linters Externos e Bridges SAST (Bridge via Checkstyle)

Se o seu projeto já usa ferramentas como ESLint, PHP_CodeSniffer, Stylelint, Semgrep, Gitleaks ou Bandit, o GitPR pode atuar como bridge — executando-as em segundo plano e filtrando erros **apenas das linhas que você alterou** no seu diff atual. Qualquer linter ou scanner SAST que emita relatórios no formato `checkstyle` é suportado. Além disso, o GitPR possui regras embutidas de varredura de segredos (secret scanning) para detectar chaves de API, tokens e credenciais antes que saiam da sua máquina.

Em vez de configurar o YAML manualmente, use o assistente interativo:

```bash
gitpr --linter-setup
```

O assistente mostra presets pré-configurados (PHPCS, ESLint, Stylelint — controlados remotamente via `templates/gitpr.linter-presets.json`), orienta o comando de instalação nativa (ex.: `npm install --save-dev eslint`) e injeta o bloco `external_linters` correto no seu `.gitpr.linter.yml`.

Cada execução — manual via `--linter` ou automática antes dos commits — consolida as Regras Regex, Regras de Segurança Embutidas e Linters Externos em um único relatório Markdown salvo em `.gitpr/reports/linter/` (personalizável via `OUTPUT_FILE_NAME_LINTER`). O relatório é gerado apenas quando há violações — execuções limpas não criam arquivos.

## ⚡ Pontuação de Risco Local (gitpr risk)

O GitPR calcula uma pontuação de risco local, determinística e explicável (de `0.0` a `100.0`) para arquivos modificados individualmente e para o pull request como um todo. Não requer acesso à rede, consome zero tokens de IA e avalia sinais do repositório e do Git offline:

* **Caminhos Críticos e Segurança (`+25`):** Autenticação, faturamento, credenciais e módulos operacionais sensíveis.
* **Banco de Dados e Infraestrutura (`+20`):** Migrações, definições de esquema, workflows de CI/CD, Docker e configurações Kubernetes.
* **Testes Ausentes (`+15`):** Código de produção executável alterado sem atualizações de testes correspondentes no diff.
* **Sinais de Histórico (`+10` a `+20`):** Arquivos associados a correções recentes de bugs, reversões ou alta rotatividade de commits.
* **Apontamentos:** Apontamentos bloqueadores (`+25`) ou críticos (`+15`) relatados por linters estáticos ou scanner de segredos.
* **Presença de Testes (`-10`):** Crédito atenuante quando arquivos de teste são adicionados ou alterados junto com o código.

### Níveis de Risco e Insígnias

| Nível | Faixa de Pontuação | Insígnia | Significado |
|---|---|---|---|
| **LOW** | 0.0 – 24.0 | `LOW 🟢` | Alterações de rotina com baixa probabilidade de regressão |
| **MEDIUM** | 25.0 – 49.0 | `MEDIUM 🟡` | Alterações moderadas exigindo vigilância normal de revisão |
| **HIGH** | 50.0 – 79.0 | `HIGH 🟠` | Alterações significativas tocando áreas críticas ou sem testes |
| **CRITICAL** | 80.0 – 100.0 | `CRITICAL 🔴` | Alta exposição a regressões, bloqueadores ou impactos arquiteturais sensíveis |

### Fórmula de Agregação (50 / 30 / 20)

A pontuação agregada do PR combina:
* **50%**: Pontuação máxima de arquivo individual
* **30%**: Média ponderada das pontuações dos arquivos por linhas alteradas
* **20%**: Pontuação de evidências críticas agregadas

### Integração com Revisões

Quando ativado (`GITPR_RISK_INCLUDE_IN_REVIEW=true` em `~/.gitpr/.env`), o GitPR anexa automaticamente uma seção `## ⚡ Avaliação de Risco` aos relatórios de revisão gerados (`-r`, `-f`, `gitpr review-pr`) e direciona o foco do prompt de revisão por IA para áreas críticas.

```bash
gitpr risk                        # Calcula o risco do diff atual
gitpr risk --file src/auth.py     # Decompõe o risco de um arquivo específico
gitpr risk --format json          # Saída JSON para pipelines de CI/CD
gitpr risk --base main            # Avalia em relação a uma referência git explícita
```

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/risk-scoring](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=pt_br)

## 🧾 Adoção em legado: baseline e supressões auditáveis (gitpr baseline)

Adotar o GitPR num repositório que já carrega centenas de apontamentos é o momento em que a ferramenta é menos útil: o portão falha em problemas que ninguém nesta mudança introduziu, e as alternativas são desligá-lo ou gastar um sprint corrigindo código que ninguém está mexendo. Um **baseline** é o registro do que o repositório já tem, commitado no Git, para que cada execução classifique o que encontra em vez de partir do zero.

```bash
gitpr baseline create                    # Registra os apontamentos do diff atual
gitpr baseline show                      # Os apontamentos, as decisões e as contagens
gitpr baseline validate                  # Todo defeito do arquivo — exit 1 em qualquer um
gitpr baseline update                    # Registra o diff de hoje de novo, mantendo as decisões
gitpr baseline suppress <id> --reason "…"    # Uma decisão sobre um apontamento
gitpr baseline unsuppress <id>           # Desfaz uma decisão
```

Uma supressão não é um filtro silencioso: carrega um **motivo**, um autor e uma data, e a dívida aceita carrega um **responsável** e um **prazo** opcional. `--scope finding|line|file|rule` amplia uma decisão para além de um apontamento, e tudo o que é mais amplo do que um apontamento vive em `.gitpr/baseline.overrides.yml`, onde é revisado junto com o código. Um checksum sobre o registro apanha uma edição feita fora do GitPR — o `gitpr baseline validate` nomeia a divergência em vez de aplicar o arquivo. Um **Policy Pack** pode carregar um bloco `baseline:` próprio, aplicado em memória e atribuído ao pack.

Quatro variáveis em `~/.gitpr/.env`, também editáveis pelo `gitpr config` na seção **Baseline**:

| Chave | Padrão | Efeito |
|---|---|---|
| `GITPR_BASELINE_ENABLED` | `true` | `false` → nenhuma execução lê o baseline: o comportamento de todas as versões anteriores, byte a byte |
| `GITPR_BASELINE_PATH` | *(vazio)* | `.gitpr/baseline.json`; um caminho relativo é resolvido a partir da raiz do repositório |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` | Um checksum divergente torna o registro inutilizável: os fluxos que bloqueiam recusam e saem com código diferente de zero |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` | `false` → `.gitpr/baseline.overrides.yml` não é lido |

Só um apontamento de nível `error` com status `new` sai com código diferente de zero, e só apontamentos `new` pontuam no risco — todo o resto chega ao relatório de risco como evidência de zero pontos com o seu status. O baseline nunca é enviado à IA, e nenhuma entrada guarda código ou segredo: o arquivo é commitado, então só um digest da linha ofensora é mantido.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/baseline-suppressions](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=pt_br)

## 🤝 Assinatura de Coautoria

Toda mensagem de commit gerada pelo GitPR carrega automaticamente o trailer de coautoria:

```text
Co-Authored-By: Gitpr-cli <gitpr@natanfiuza.dev.br>
```

O trailer é anexado programaticamente (nunca pela IA) em todos os fluxos: sugestão no console (`gitpr -c`), hook `prepare-commit-msg`, auto-commit (`--no-edit`), TUI de publicação de PR e a ferramenta MCP `generate_commit_message`. É idempotente — nunca é duplicado quando a mensagem já o contém — e fica oculto da tela de edição da TUI, sendo injetado apenas na execução do commit.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/commit-message-ia](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=pt_br)

## 🏷️ Selo de Pull Request

Todo pull request que o GitPR publica carrega um selo no rodapé do corpo, com o que o linter local contou naquele diff:

```text
GitPR | 0 errors · 2 warnings
```

Ele é montado de uma medição real, nunca de uma alegação: vermelho quando há um achado bloqueante, amarelo para aviso, verde quando as regras não encontraram nada — e **nenhum selo quando não há regras de linter configuradas**, porque um selo verde sobre um diff que ninguém checou diria algo que o GitPR não pode sustentar. Ele vem ligado por padrão; `GITPR_BADGE=false` desliga, e `gitpr --skill` é o que dá regras para ele contar.

Para o seu próprio README existe um selo estático. `gitpr badge --readme` imprime a linha e não escreve nada — colar é decisão sua:

[![GitPR](https://img.shields.io/badge/GitPR-quality--checked-blue)](https://gitpr.natanfiuza.dev.br/)

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/badge](https://gitpr.natanfiuza.dev.br/docs/badge?lang=pt_br)

## 🔗 Fechamento Automático da Issue (--close-issue)

`gitpr -is` cria uma issue, e o Pull Request é onde ela é fechada. Esta funcionalidade leva o número de um ponto ao outro: quando `F3` cria a issue no GitHub, o GitPR a registra em `.gitpr/conf/github.yml` (adicionado ao `.gitignore` automaticamente) — uma issue por vez, a última vence.

Na próxima execução do `gitpr`, antes de gerar a descrição, o GitPR verifica a issue registrada no GitHub. Enquanto ela estiver aberta, oferece adicionar `close #N` ao corpo do Pull Request; a linha vira um parágrafo próprio no final e nunca é duplicada. O merge do Pull Request então fecha a issue automaticamente.

| Flag / configuração | Efeito |
|---|---|
| `--close-issue` | Adiciona a linha sem perguntar (a issue continua sendo verificada) |
| `--no-close-issue` | Pula a verificação nesta execução — nenhum registro é lido e nenhuma chamada ao forge é feita |
| `GITPR_ISSUE_AUTOCLOSE=false` | Desliga a funcionalidade em todas as execuções; `--close-issue` não a reativa |
| `GITPR_ISSUE_AUTOCLOSE_TIMEOUT` | Segundos de espera pelo forge ao verificar a issue (padrão `5`) |

Somente GitHub; os outros forges pulam a funcionalidade em silêncio. Uma execução sem terminal não pergunta — use `--close-issue` para participar. O registro sobrevive a uma publicação que falhou ou foi cancelada e só é limpo depois que o corpo chega ao forge; uma issue fechada, excluída ou um número de pull request se esquecem sozinhos, e um registro de outro repositório é ignorado e mantido.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/issue-autoclose](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=pt_br)

## 🧠 Arquitetura Multi-Modelo (IA Agnóstica)

O GitPR não está preso a uma única Inteligência Artificial. Durante a configuração inicial, o usuário pode escolher seu motor padrão. Atualmente oferecemos suporte a:
* **Google Gemini** (Padrão: `gemini-pro-latest`)
* **DeepSeek** (Padrão: `deepseek-v4-pro`)
* **Ollama** (Local) — execute modelos localmente sem internet, totalmente compatível com o formato da API OpenAI

Você pode alternar dinamicamente os modelos configurando as variáveis `GEMINI_API_MODEL_PRIMARY` ou `DEEPSEEK_API_MODEL_PRIMARY` no seu arquivo `~/.gitpr/.env`, ou alternar em tempo real usando a flag `--provider`.

## 🎯 Sistema de "Skills" Customizáveis (Prompt Engineering)

Em vez de esconder instruções de IA no código fonte, o GitPR usa arquivos Markdown locais que atuam como *System Instructions*. Ao executar `gitpr -s`, os seguintes arquivos são gerados em `.gitpr/skill/` para personalizar a "persona" da IA de acordo com as regras de negócio da sua empresa:

* `.gitpr.commit.md`: Regras para gerar mensagens de commit curtas.
* `.gitpr.pr.md`: Estrutura de tópicos obrigatória para a descrição do Pull Request.
* `.gitpr.review.md`: Define o foco arquitetural (ex.: SOLID, Clean Code) para análise do diff.
* `.gitpr.filereview.md`: Define regras rigorosas de coesão e acoplamento para auditoria completa de arquivo (usado com `--input`).
* `.gitpr.issue.md`: Define a estrutura e o nível de detalhe necessários para gerar Issues padronizadas (usado com `--issue`).
* `.gitpr.blame.md`: Define o foco da análise arqueológica para rastreamento de código legado (usado com `--blame`).

## 🌐 Internacionalização (i18n)

O GitPR detecta automaticamente o idioma do seu sistema e exibe as mensagens no seu idioma nativo. O sistema i18n é inspirado no **helper `__()` do Laravel**:

* **Detecção automática:** Na primeira execução, o GitPR detecta o idioma do SO e salva em `~/.gitpr/.env` (`GITPR_LANG`).
* **Arquivos de tradução:** Os pacotes de idioma são baixados automaticamente do repositório oficial para `~/.gitpr/langs/`.
* **5 idiomas:** Inglês, Português (Brasil), Português (Portugal), Espanhol e Francês. Os pacotes são versionados (`__lang_version__`) e se atualizam automaticamente (OTA) quando uma nova versão de traduções é publicada.
* **Fallback em inglês:** Se uma tradução estiver faltando, o texto em inglês é exibido diretamente.
* **API do desenvolvedor:** Use `from src.i18n import __` e envolva todas as strings de interface com `__("Seu texto aqui")`.
* **Placeholders:** Suporta parâmetros nomeados — `__("Baixando {file}...", file="template.md")`.

Para forçar um idioma específico, defina `GITPR_LANG=pt_br` ou `GITPR_LANG=en` no `~/.gitpr/.env`.

> 📖 **Guia completo do desenvolvedor:** [gitpr.natanfiuza.dev.br/docs/i18n_explanation](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=pt_br) — arquitetura, padrões de uso, precauções com import circular e como adicionar novos idiomas.

## 🔄 Versionamento e Sincronização Automática de Scripts de Hooks

O GitPR inclui um sistema automático de versionamento para scripts de Git hooks (`pre-commit`, `prepare-commit-msg`, `pre-push`, `post-checkout`, `post-merge`). Toda vez que você executa `gitpr`, o sistema verifica silenciosamente se seus hooks instalados correspondem à versão mais recente e os atualiza automaticamente se necessário — tudo respeitando sua preferência de idioma.

**Como funciona:**
1. Lê `SCRIPTS_VERSION` e `SCRIPTS_INSTALLED_LANG` do `~/.gitpr/.env`
2. Compara com a versão mais recente (`__scripts_version__`) enviada com sua release do GitPR, e com o idioma que você pediu (`SCRIPTS_LANG`, vazio = seguir o idioma da interface)
3. Se as versões ou o idioma diferirem → baixa e atualiza os hooks automaticamente
4. Se tudo corresponder → ignora completamente (leitura única do `.env`, zero I/O de rede)

**Exemplo:**
```bash
# Primeira execução — sem hooks instalados ainda
$ gitpr --installhooks
📥 Baixando pre-commit...
📥 Baixando prepare-commit-msg...
✅ Scripts sincronizados com sucesso!

# Execuções seguintes — verificações silenciosas
$ gitpr  # (sem saída = hooks estão atualizados)
```

O sistema suporta **5 idiomas**: Inglês (padrão), Português (Brasil), Português (Portugal), Francês e Espanhol. Os scripts são thin shims — a lógica real reside no CLI, então mesmo hooks ligeiramente desatualizados continuam funcionando corretamente.

📚 [Documentação Completa](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=pt_br)

## 🔌 Integração MCP (Model Context Protocol)

O GitPR pode ser executado como um **servidor MCP**, expondo suas capacidades com IA como ferramentas que o assistente de IA do seu editor pode invocar diretamente — sem precisar de terminal. Isso permite um fluxo de trabalho totalmente integrado onde você pode gerar mensagens de commit, revisar código, executar linters, rastrear origens de código e criar issues sem sair do seu IDE.

### Editores Compatíveis

| Editor | Arquivo de Configuração |
| ------ | ----------------------- |
| **VS Code** | `.vscode/mcp.json` |
| **Cursor** | `.cursor/mcp.json` |
| **Claude Code** | `.mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Zed** | `settings.json` |

### Configuração Rápida

Use o instalador integrado para configurar seu editor automaticamente:

```bash
gitpr-mcp --install vscode    # Cria .vscode/mcp.json
gitpr-mcp --install cursor      # Cria .cursor/mcp.json
gitpr-mcp --install claude-code # Cria .mcp.json
gitpr-mcp --install claude      # Atualiza config do Claude Desktop
gitpr-mcp --install zed         # Atualiza config do Zed
gitpr-mcp --install auto      # Auto-detectar e instalar para todos
```

O instalador cria o diretório de config se necessário, mescla com qualquer
config existente (nunca sobrescreve outros servidores) e é seguro executar
múltiplas vezes.

> Configuração manual também é suportada — veja [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=pt_br)
> para o formato JSON de cada editor.

Uma vez configurado, use linguagem natural no chat de IA do seu editor:

   * *"Revise minhas alterações atuais"* → chama `review_code`
   * *"Gere uma mensagem de commit"* → chama `generate_commit_message`
   * *"Crie uma descrição de PR"* → chama `generate_pr_description`
   * *"Execute o linter no meu diff"* → chama `run_linter`

### Ferramentas MCP Disponíveis

| Ferramenta | Descrição |
| ---------- | --------- |
| `get_git_context` | Branch atual, nome do repositório e URL do remote |
| `analyze_diff` | Diff git das alterações não commitadas |
| `get_full_diff` | Diff completo contra origin/main |
| `generate_commit_message` | Mensagem Conventional Commits gerada por IA |
| `review_code` | Code review com IA das alterações locais |
| `full_review` | Code review com IA de todas as alterações desde origin/main |
| `generate_pr_description` | Descrição completa de PR (título + corpo) |
| `run_linter` | Linter estático baseado no `.gitpr.linter.yml` |
| `analyze_blame` | Git blame + classificação por IA |
| `generate_issue` | Issue estruturada a partir de diff, histórico ou blame |
| `list_unstaged_files` | Alterações não commitadas categorizadas (novos/modificados/deletados) |
| `analyze_unstaged_diff` | Diff apenas unstaged (working tree vs index) |
| `list_fix_candidates` | Candidatos de correção da última revisão: patch, classificação, id (somente leitura) |
| `review_remote_pr` | Revisão por IA de um pull request já aberto na forge, buscado pelo número (somente leitura) |
| `run_check` | Portão de qualidade estruturado para CI/Editor retornando apontamentos normalizados e status |
| `publish_pull_request` | Publica ou atualiza um Pull Request na forge remota a partir de título e corpo |
| `get_baseline_status` | Digest da baseline técnica: contagens por status, principais regras, dívida suprimida e aceita com responsáveis e prazos, dívida atrasada e estado do checksum (somente leitura) |
| `get_usage_metrics` | Registro local de uso em uma janela: execuções, custo por modelo, módulos tocados, provedores e taxas de qualidade (somente leitura) |

### Invocação Direta via CLI

Todas as ferramentas MCP do GitPR podem ser invocadas diretamente do terminal sem iniciar o servidor stdio:

```bash
# Listar todas as ferramentas disponíveis com suas assinaturas
gitpr-mcp --tool

# Invocar uma ferramenta específica
gitpr-mcp --tool get_git_context
gitpr-mcp --tool review_code
gitpr-mcp --tool generate_commit_message --tool-args '{"diff_text":"..."}'
gitpr-mcp --tool analyze_blame --tool-args '{"file_path":"src/main.py","start_line":"270","end_line":"284"}'
```

Ideal para scripts, pipelines de CI/CD e consultas pontuais onde você não precisa de um servidor MCP persistente. A saída JSON vai para stdout; todas as mensagens de diagnóstico vão para stderr — seguro para pipe.

📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=pt_br) — disponível em 5 idiomas (EN, PT-BR, PT-PT, ES, FR).

> 🧩 **Extensão Oficial para VS Code e Cursor** — Prefere comandos nativos no editor, botões na barra do Source Control e diagnósticos inline na aba `Problems`? Instale a extensão thin-client em [`extensions/vscode/`](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=pt_br), alimentada pelo `gitpr-mcp`.

> 💬 **MCP Prompts** — O GitPR também expõe 7 modelos de mensagem predefinidos (prompts) para fluxos comuns como "Revisar PR", "Gerar Mensagem de Commit" e "Criar Issue a partir do Diff". Consulte o [guia de MCP Prompts](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=pt_br) para a lista completa.

## 🎯 Smart Excludes (Otimização de Tokens)

O GitPR remove automaticamente arquivos que não são código do seu `git diff` antes de enviá-los para a IA — reduzindo o consumo de tokens e os custos da API sem necessidade de configuração.

**Duas camadas de exclusões:**
- **Lockfiles e arquivos gerados:** `package-lock.json`, `*.min.js`, `*.map`, `*.pyc`, `*.svg` e mais de 30 outros padrões definidos no [`gitpr.smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.smart-excludes.json)
- **Documentação em prosa:** `*.md`, `*.txt`, `*.rst`, `*.adoc`, `*.tex` e mais de 20 outras extensões definidas no [`gitpr.docs-smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.docs-smart-excludes.json)

**Rastreamento de documentação:** Mesmo que o conteúdo da documentação seja excluído do diff, o GitPR ainda informa à IA _quais_ arquivos de documentação foram alterados, injetando seus caminhos como metadados nas instruções do sistema. A IA tem contexto completo sobre as atualizações de documentação sem consumir tokens com seu conteúdo.

**Benefícios:**
- ✅ Até **98% de redução de tokens** em branches com muita documentação
- ✅ **Respostas mais rápidas da IA** — menos texto para processar por chamada
- ✅ **Análise de maior qualidade** — IA foca nas alterações de código, não em markup
- ✅ **Configuração zero** — funciona automaticamente em cada execução, gerenciado remotamente

**Configuração local do projeto:** Cada projeto pode definir exclusões extras em `.gitpr/conf/gitpr.smart-excludes.json`. O arquivo é criado automaticamente na primeira execução e mesclado com a lista global em tempo de execução:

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

Adicione artefatos de build de frameworks específicos, pastas geradas ou qualquer padrão que se aplique apenas a este projeto. O arquivo pode ser versionado — sua equipe recebe as mesmas exclusões.

> 📖 **Documentação completa:** [gitpr.natanfiuza.dev.br/docs/smart-excludes](https://gitpr.natanfiuza.dev.br/docs/smart-excludes?lang=pt_br) — disponível em 5 idiomas (EN, PT-BR, PT-PT, FR, ES).

## 📁 Estrutura de Diretórios de Saída

Por padrão, o GitPR salva todos os arquivos gerados no diretório `.gitpr/reports/`, organizados por tipo de artefato:

| Artefato | Local Padrão |
|---|---|
| Descrição de PR | `.gitpr/reports/pr_desc/` |
| Code Review | `.gitpr/reports/review/` |
| Full Review | `.gitpr/reports/full_review/` |
| File Review | `.gitpr/reports/file_review/` |
| Relatório de Blame | `.gitpr/reports/blame/` |
| Rascunho de Issue | `.gitpr/reports/issue/` |
| Relatório do Linter | `.gitpr/reports/linter/` |

Os diretórios são criados automaticamente no primeiro uso. **Compatível com versões anteriores:** se o seu `.env` já contém caminhos personalizados com separadores de diretório (ex.: `OUTPUT_FILE_NAME=/home/user/prs/my_pr.md`), eles são respeitados como estão — o GitPR apenas redireciona nomes de arquivo simples para `.gitpr/reports/`.

## 📚 Documentação Técnica e Guias Avançados

Para manter este README conciso, detalhamos as implementações mais avançadas focadas em **DevOps** e **Integração Contínua** em documentos separados.

Se você deseja implementar o GitPR como uma barreira de qualidade automatizada em sua equipe, confira os guias abaixo.

> 🌐 Cada guia está disponível em **5 idiomas** — adicione `.pt_br`, `.pt_pt`, `.fr_fr` ou `.es_es` antes da extensão `.md` para versões traduzidas (ex.: `docs/understanding_chat_functionality.pt_br.md`). Inglês é o padrão sem sufixo.

### Chat e Recursos Interativos

* [**🧠 Chat Interativo (Pair Programming)**](https://gitpr.natanfiuza.dev.br/docs/understanding_chat_functionality?lang=pt_br) — Como usar o chat com IA com memória, comandos slash, auto-patch e exportação de sessão.

### DevOps & CI/CD

* [**Git Hooks Locais (Shift-Left)**](https://gitpr.natanfiuza.dev.br/docs/git-hooks-locais?lang=pt_br) — Como usar `gitpr --installhooks` para criar barreiras de qualidade na máquina do desenvolvedor e usar IA para gerar mensagens de commit automaticamente.
* [**Versionamento e Sincronização de Scripts de Hooks**](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=pt_br) — Como o sistema de versionamento automático e sincronização com suporte a i18n mantém seus Git hooks sempre atualizados.
* [**Linter Estático Customizável**](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=pt_br) — Como criar regras de validação no `.gitpr.linter.yml`, integrar linters externos (ESLint, PHPCS, Stylelint) e gerar relatórios Markdown para CI/CD e hooks de pre-commit.
* [**Guia Prático de Expressões Regulares**](https://gitpr.natanfiuza.dev.br/docs/guia-regex-gitpr?lang=pt_br) — Como escrever regras regex performáticas no `.gitpr.linter.yml` evitando *catastrophic backtracking*.
* [**Integração CI/CD (GitHub Actions)**](https://gitpr.natanfiuza.dev.br/docs/github-ci-linter?lang=pt_br) — Como executar o GitPR no pipeline para bloquear "Merge" de PRs com violações.
* [**Varredura de Segredos Embutida**](https://gitpr.natanfiuza.dev.br/docs/secret-scanning?lang=pt_br) — As sete regras regex embutidas que acompanham o linter (chaves AWS, GitHub, Slack e Google, chaves privadas, URLs de banco e credenciais genéricas), como o ruleset é disposto em camadas e como desligá-lo com `GITPR_LINTER_SECURITY`.
* [**Bridges SAST (Semgrep, Gitleaks, Bandit)**](https://gitpr.natanfiuza.dev.br/docs/sast-bridges?lang=pt_br) — Como as bridges opt-in rodam ferramentas externas de segurança nos arquivos alterados, normalizam os achados e mesclam segredos confirmados com o ruleset regex.
* [**Testes e CI**](https://gitpr.natanfiuza.dev.br/docs/testing-and-ci?lang=pt_br) — Como rodar a suíte pytest, os pins de ambiente e as guardas de rede do `tests/conftest.py`, e o que cada workflow do GitHub Actions verifica.

### Funcionalidades Principais

* [**Tour Guiado (gitpr demo)**](https://gitpr.natanfiuza.dev.br/docs/demo?lang=pt_br) — Como o subcomando `gitpr demo` percorre a mensagem de commit, a revisão de código e a descrição do pull request sobre um exemplo gravado, sem chave de API, sem repositório e sem rede.
* [**Selo de Pull Request**](https://gitpr.natanfiuza.dev.br/docs/badge?lang=pt_br) — O que diz o selo que o GitPR anexa aos pull requests publicados, onde ele é anexado, quando fica de fora e como imprimir o estático para o seu próprio README.
* [**Spinner Animado**](https://gitpr.natanfiuza.dev.br/docs/animated-spinner?lang=pt_br) — Como o spinner em braille e suas palavras de raciocínio são carregados, exibidos durante as chamadas de IA e mantidos em sincronia via OTA.
* [**Smart Cache (MD5)**](https://gitpr.natanfiuza.dev.br/docs/smart-cache?lang=pt_br) — Como as respostas da IA são armazenadas localmente por prompt, origem do diff e escopo de policy para que reexecuções não gastem tokens duas vezes.
* [**Pull Request (Modo Padrão)**](https://gitpr.natanfiuza.dev.br/docs/pr-descricao-padrao?lang=pt_br) — Fluxo completo para gerar descrições de PR sem flags.
* [**Publicador de Pull Request (TUI)**](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=pt_br) — Como revisar e publicar Pull Requests diretamente no GitHub pelo terminal.
* [**Code Review com IA**](https://gitpr.natanfiuza.dev.br/docs/code-review-ia?lang=pt_br) — Guia dos modos de review (`--review`, `--fullreview`), auditoria de arquivos (`--input`) e review de pull request remoto (`gitpr review-pr`).
* [**Review de Pull Request Remoto (gitpr review-pr)**](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=pt_br) — Como o subcomando `gitpr review-pr` revisa um pull request já aberto na forge, buscando o diff pela API sem fazer checkout da branch.
* [**Mensagens de Commit com IA**](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=pt_br) — Como gerar mensagens no padrão Conventional Commits e integrar com Git Hooks.
* [**Geração de Issues e Interface TUI**](https://gitpr.natanfiuza.dev.br/docs/issue-tui-help?lang=pt_br) — Como usar a interface gráfica de terminal (TUI) e os 3 motores de contexto para gerenciar Issues estruturadas.
* [**Opções de Geração de Issues (gitpr -is)**](https://gitpr.natanfiuza.dev.br/docs/gitpr-issue-option?lang=pt_br) — Como o motor de contexto triplo (`gitpr -is`, `-is -ht`, `-is -b`) gera issues padronizadas no formato O Que/Por Que/Onde/Como.
* [**Fechamento Automático da Issue (--close-issue)**](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=pt_br) — Como a issue criada por `gitpr -is` é registrada em `.gitpr/conf/github.yml`, a ordem dos gates que decide quando o próximo Pull Request oferece `close #N`, por que o registro sobrevive a uma publicação que falha e como a linha é impedida de ser duplicada.
* [**Issues a partir de Pull Requests (gitpr -is --pr)**](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=pt_br) — Como gerar issues retroativas a partir de um pull request existente informando o número ou pelo seletor TUI interativo sem gravar no registro local de fechamento automático.
* [**Sub-issues Nativas do GitHub (gitpr -is --parent)**](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=pt_br) — Como vincular as issues criadas como sub-issues nativas do GitHub e removê-las de quadros do GitHub Projects v2.
* [**Transferência de Issue entre Repositórios**](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=pt_br) — Como o `gitpr -is` oferece transferir uma issue recém-criada para outro repositório da mesma forge, como o recurso é ativado por repositório, quais provedores suportam a transferência nativa e como o fechamento automático acompanha a issue transferida.
* [**Arqueólogo de Código (Git Blame)**](https://gitpr.natanfiuza.dev.br/docs/blame-arqueologo?lang=pt_br) — Como rastrear a origem de regras de negócio com `git blame` e IA.
* [**Sistema de Skills e Templates**](https://gitpr.natanfiuza.dev.br/docs/skill-template?lang=pt_br) — Como personalizar o comportamento da IA com arquivos `.gitpr.*.md`.
* [**Notas de Versão e Changelog (gitpr release)**](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=pt_br) — Como o subcomando `gitpr release` gera o changelog / as notas de versão de um repositório, sugere a próxima versão semântica e publica releases na forge.
* [**Comando Fix (gitpr fix)**](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=pt_br) — Como o subcomando `gitpr fix` transforma os apontamentos da última revisão em patches que você lê antes de tocarem a sua árvore, classifica cada um por segurança e desfaz um patch aplicado sob demanda.
* [**Modo Mentor Júnior (gitpr mentor)**](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=pt_br) — Explicações pedagógicas aditivas e opcionais (`--mentor` ou `gitpr mentor`) com analogias e conceitos-chave de engenharia.
* [**Comando Split (gitpr split)**](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=pt_br) — Como o subcomando `gitpr split` lê uma árvore de trabalho com várias preocupações, agrupa os hunks por intenção com IA e os transforma em commits atômicos ordenados, sem nunca escrever nos seus arquivos.
* [**Pontuação de Risco Local (gitpr risk)**](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=pt_br) — Como o comando `gitpr risk` avalia riscos de regressão, decompõe sinais (fórmula 50/30/20) e destaca áreas de alto risco em revisões de código offline.
* [**Policy Packs (gitpr policy)**](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=pt_br) — Como um repositório adota um Policy Pack versionável que carrega skills, regras de linter, overrides de severidade, caminhos críticos e pesos de risco em conjunto, a escada de precedência que combina os packs, o lockfile que o time commita e as três falhas que abortam em vez de degradar em silêncio.
* [**Baseline e Supressões Auditáveis (gitpr baseline)**](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=pt_br) — Como um repositório legado registra os apontamentos que já tem, como cada execução os classifica como `new`, `existing`, `resolved`, `ignored` ou `accepted_debt`, por que só `new` bloqueia, o que o fingerprint hasheia e o que deixa de fora de propósito, os quatro escopos de uma supressão, o checksum que apanha uma edição manual e o bloco `baseline:` que um Policy Pack pode carregar.
* [**Comportamento com Arquivos Untracked**](https://gitpr.natanfiuza.dev.br/docs/untracked-files?lang=pt_br) — Por que o GitPR ignora arquivos não rastreados por padrão por segurança, economia de tokens e alinhamento ao ciclo de vida do Git.

### Configuração e Infraestrutura

* [**Extensão para Editores (VS Code e Cursor)**](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=pt_br) — Extensão VSIX thin-client que aciona o `gitpr-mcp` via stdio para geração de commits no Source Control, code reviews em Markdown, publicação de PR em duas etapas e diagnósticos inline na aba `Problems`.
* [**Guia de Publicação no Marketplace**](https://gitpr.natanfiuza.dev.br/docs/marketplace-publishing-guide?lang=pt_br) — Automação de release passo a passo para publicar a extensão de editor do GitPR no Visual Studio Marketplace e no Open VSX Registry.
* [**Tela de Configuração Interativa (gitpr config)**](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=pt_br) — Interface de terminal master-detail para visualizar, editar e validar configurações no `~/.gitpr/.env`.
* [**Integração Multi-Forge SCM**](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=pt_br) — Camada unificada de provedores SCM para GitHub, GitLab, Bitbucket Cloud e Azure DevOps com assistente `--init`.
* [**Revisores Sugeridos**](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=pt_br) — Sugestão automática de revisores via Git blame das linhas adicionadas mapeadas para logins da forge.
* [**Telemetria de Uso e Log de Auditoria**](https://gitpr.natanfiuza.dev.br/docs/usage-log?lang=pt_br) — Registro local de invocações e histórico de auditoria para rastrear execuções da CLI.
* [**Assistente de Instalação**](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=pt_br) — Configuração guiada passo a passo para configurar o GitPR em um novo projeto.
* [**Provedores de IA**](https://gitpr.natanfiuza.dev.br/docs/providers-ia?lang=pt_br) — Configuração e seleção entre Google Gemini, DeepSeek e Ollama.
* [**Auto-Updater**](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=pt_br) — Como funcionam a atualização automática e o bloqueio obrigatório de atualização do GitPR.
* [**Marcadores de Versão (Recursos OTA)**](https://gitpr.natanfiuza.dev.br/docs/version-markers?lang=pt_br) — Como os marcadores de versão em `~/.gitpr/.env` rastreiam e atualizam traduções OTA, palavras do spinner, smart excludes, presets do linter e scripts de hooks.
* [**Otimização de Tokens em Arquivos de Contexto**](https://gitpr.natanfiuza.dev.br/docs/otimizacao-de-tokens?lang=pt_br) — Padrões para manter instruções `.gitpr.*.md` abaixo de 150 tokens, reduzindo latência e alucinações.
* [**Arquitetura**](https://gitpr.natanfiuza.dev.br/docs/ARCHITECTURE?lang=pt_br) — Arquitetura do projeto, padrões de design e visão geral da stack técnica.
* [**Token GitHub (PAT) — Integração e Segurança**](https://gitpr.natanfiuza.dev.br/docs/github-pat-integration?lang=pt_br) — Entenda como o GitPR cria issues diretamente no repositório com autenticação.
* [**Internacionalização (i18n)**](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=pt_br) — Arquitetura, padrões de uso e como adicionar novos idiomas.
* [**Integração MCP**](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=pt_br) — Conecte o GitPR ao VS Code, Cursor e Claude Desktop via Model Context Protocol.
* [**MCP Prompts**](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=pt_br) — Modelos de mensagem predefinidos (7 prompts, 35 variantes de idioma) para fluxos comuns no chat de IA do seu editor.
* [**MCP Tool Annotations**](https://gitpr.natanfiuza.dev.br/docs/mcp-annotations?lang=pt_br) — Dicas de integração com IDEs (`readOnlyHint`, `destructiveHint`) para comportamento de UI mais inteligente e execução segura de ferramentas.
* [**Métricas e Telemetria**](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=pt_br) — Analytics local offline para métricas de uso da equipe, relatórios CSV exportáveis e dashboard TUI interativo.

## ⚡ Sistema de Cache Local (Economia de Cota)

O GitPR possui um motor de cache inteligente baseado em **MD5**. Sempre que você executa um comando (`--review`, `--commit`, etc.), a ferramenta gera um hash exato do seu código atual (diff) e das instruções.
Se você executar o mesmo comando novamente sem alterar o código, o GitPR intercepta a requisição e retorna o resultado instantaneamente (em milissegundos) da pasta `~/.gitpr/cache/prompts/`, economizando seu tempo e suas cotas da API!

## 🔄 Auto-Updater (Atualização Over-The-Air)

Nunca mais se preocupe em baixar novas versões manualmente. O GitPR possui um Guardião de Conexão e um atualizador integrado:
* Verifica a disponibilidade de rede antes de iniciar para não bloquear seu fluxo de trabalho offline.
* A cada execução, verifica no PyPI se há uma versão mais nova publicada (com cache de 24 horas).
* Quando existe uma versão mais nova, **bloqueia a execução** e pede para rodar `pip install --upgrade gitpr-cli`.
* Você pode forçar a verificação a qualquer momento com `gitpr --update` ou `gitpr -u` — ele mostra o comando de atualização sem instalar nada.
* Scripts, Git hooks, o servidor MCP e a ajuda contextual nunca são bloqueados.

## Publicação no PyPI

```bash
pipenv run python -m build
pipenv run twine upload dist/*
```
## **🤝 Como Contribuir**

Contribuições são muito bem-vindas! Para contribuir:

1. Faça um fork do projeto.
2. Crie uma branch para sua *feature* (git checkout -b feature/NovaFuncionalidade).
3. Faça commit das suas alterações (git commit -m 'feat: adiciona nova funcionalidade'). Dica: Use o próprio GitPR para gerar esta mensagem! 😄
4. Faça push para a branch (git push origin feature/NovaFuncionalidade).
5. Abra um Pull Request.

## **✨ Agradecimentos e Autoria**

Projeto idealizado e desenvolvido por:

**Natan Fiuza** - [contato@natanfiuza.dev.br](mailto:contato@natanfiuza.dev.br)

## **📄 Licença**

Este projeto está licenciado sob a **GNU Lesser General Public License v2.1 (LGPL-2.1)**. Veja o arquivo LICENSE para mais detalhes.
