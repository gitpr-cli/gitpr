# **🚀 GitPR - Revisão Inteligente de Código e Automação de Pull Requests**

O **GitPR** é uma ferramenta de Interface de Linha de Comandos (CLI) desenvolvida em Python que atua como um assistente de engenharia de software diretamente no terminal. Combina a velocidade de validações estáticas locais com o poder analítico de Inteligências Artificiais (**Google Gemini**, **DeepSeek** e **Ollama** — local) para automatizar e elevar a qualidade de Commits, Code Reviews, Issues e Pull Requests.

Além da CLI, o GitPR também opera como **servidor MCP (Model Context Protocol)** — expondo todas as suas capacidades de IA a editores como VS Code, Cursor, Claude Desktop, Zed e Claude Code — e oferece interfaces TUI (Textual) para publicação de PR, criação de Issues, chat de pair-programming, demo guiada e dashboard de métricas.

## **🎯 Para que serve?**

O objetivo principal do GitPR é eliminar trabalho repetitivo e garantir um padrão elevado de qualidade (*Quality Gate*) no ciclo de vida do desenvolvimento de software. Resolve três problemas principais:

1. **Histórico Git Poluído:** Impõe *Conventional Commits* e gera mensagens semânticas automaticamente — incluindo através de git hooks instalados no repositório.  
2. **Pull Requests Vazios ou Fracos:** Escreve descrições detalhadas baseadas no diff, separando alterações técnicas do impacto de negócio, e publica o PR diretamente no GitHub via TUI.  
3. **Dívida Técnica e Bugs:** Realiza Code Reviews semânticos e validações por regras (Regex) antes mesmo de o código sair da máquina do programador (abordagem *Shift-Left*), além de arqueologia de código com `git blame` para rastrear a origem das regras de negócio.

---

## **✨ Principais Funcionalidades**

* **📝 Auto-Commit (`-c` / `--commit`):** Lê as alterações em stage (git diff) e gera uma mensagem de commit concisa em formato imperativo (Conventional Commits). Em modo hook (`--hook`), injeta a mensagem diretamente no ficheiro temporário do Git; ignora merges, squashes e amends. Os commits incluem um trailer `Co-Authored-By`, anexado apenas em tempo de execução — os ecrãs de edição da TUI nunca o mostram.
* **📖 Geração de Pull Request → Publicador de PR (Padrão):** Analisa o diff entre a branch atual e a principal, gerando um .md com resumo, impacto e detalhes técnicos. Depois abre uma TUI (Textual) para rever, editar e publicar o PR diretamente na forge configurada — GitHub por omissão, com GitLab, Bitbucket Cloud e Azure DevOps suportados pela abstração `ScmProvider`. Conta com auto-commit validado pelo linter, push automático, atualização de PR existente e merge opcional. Modificadores: `--no-publish` (guarda apenas localmente), `--no-edit` (publica direto, sem TUI) e `--base <branch>` (branch de destino).
* **🕵️ Code Review Inteligente (`-r` / `--review`):** Inspeciona o código alterado à procura de más práticas de arquitetura, violações de SOLID e vulnerabilidades de segurança.
* **🔬 Auditoria de Ficheiro Completo (`-i` / `--input`):** Aponta o GitPR para um ficheiro específico (ex.: código legado) para que a IA faça uma análise arquitetural de cima a baixo, sugerindo refatorações para o ficheiro inteiro.
* **⚡ Linter Estático Local (`-l` / `--linter`):** Motor ultrarrápido de Expressões Regulares (Regex) que corre localmente para detetar erros óbvios (ex.: console.log, chaves hardcoded) sem gastar tokens de IA. Inclui o ruleset embutido de varrimento de segredos (`security_ruleset.py`) e suporta **linters externos** (ESLint, PHPCS, Stylelint como bridges Checkstyle, além de Semgrep, Gitleaks e Bandit) — configurados por um assistente interativo (`--linter-setup`).
* **🪝 Integração com Git Hooks (`-ih` / `--installhooks`):** Injeta o GitPR no ciclo natural do Git, executando o Linter no pre-commit ou sugerindo mensagens no prepare-commit-msg. Instala **5 hooks** (pre-commit, prepare-commit-msg, pre-push, post-checkout, post-merge) com **auto-sync versionado e localizado** (EN, PT-BR, PT-PT, ES, FR).
* **🗿 Arqueologia de Código (`-b` / `--blame`):** Rastreia a origem de uma regra de negócio com `git blame` + IA (profundidade máxima de 4 commits pais), classificando cada commit como **ORIGIN** ou **REFACTORING** e gerando uma linha temporal com resumo executivo.
* **📋 Issues Padronizadas (`-is` / `--issue`):** Gera um rascunho de Issue no formato **What / Why / Where / How** e abre uma TUI para edição ou publicação via API da forge configurada (GitHub, GitLab, Bitbucket; Azure DevOps não tem endpoint universal de issues — guarda localmente). Possui **4 motores de contexto**: diff (padrão), histórico da branch (`-ht`), blame (`-b file:lines`) e Pull Requests existentes (`--pr`).
* **🔗 Sub-issues Nativas do GitHub e Limpeza de Projetos (`-is --parent N|#N|URL --remove-from-projects`):** Associa a issue criada como sub-issue nativa do GitHub (mutation GraphQL `addSubIssue`) de uma issue pai indicada como número, `#number` ou URL de issue do GitHub (incluindo uma issue de outro repositório), e opcionalmente remove-a de todos os quadros GitHub Projects v2 em que foi adicionada automaticamente (após aguardar a automação do GitHub Projects). A pergunta de sub-issue no formulário é opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`; `--parent` força-a ativada); ambas as etapas são operações independentes com degradação graciosa em forges não suportadas.
* **🔁 Issue Retroativa de um Pull Request (`-is --pr [number]`):** Documenta um Pull Request existente como Issue retroativa padronizada (metadados, descrição e diff), com um seletor interativo de PR quando o número é omitido.
* **📦 Transferência de Issue entre Repositórios:** Após criar uma issue com `gitpr -is`, abre opcionalmente um seletor para a transferir para outro repositório do mesmo fornecedor (GitHub e GitLab), ativado via `.gitpr/conf/gitpr.config.yml`.
* **📌 Fecho Automático de Issue (`--close-issue` / `--no-close-issue`):** Lembra a issue criada por `gitpr -is` e oferece adicionar `close #N` na descrição do próximo Pull Request, multi-forge, com registo auditável por repositório.
* **🔧 Achados de Revisão como Patches (`gitpr fix`):** Transforma os achados da última revisão de código em diffs unificados revísiveis, com classificação de segurança (`safe`, `review_required`, `experimental`), dry run por omissão, lote `--all-safe`, validação `--force` e `--rollback <patch-id>`.
* **🛰️ Revisão Remota de Pull Request (`gitpr review-pr`):** Obtém e revê um pull request aberto diretamente na forge (GitHub, GitLab, Bitbucket, Azure DevOps) sem fazer checkout da branch localmente, com `--post-comment` opcional.
* **🧩 Split de Commits Atómicos (`gitpr split`):** Lê alterações não commitadas, agrupa hunks por intenção usando IA e propõe commits atómicos ordenados sem tocar nos ficheiros da working tree; grava apenas com `--apply`.
* **🚀 Release e Changelog (`gitpr release`):** Percorre commits desde a secção anterior do changelog, classifica-os por Conventional Commits, sugere um bump de versão semântica, escreve a secção do `CHANGELOG.md` com resumo de IA, links de PR/commit e contribuidores, e opcionalmente publica o release na forge (`--publish`).
* **🚦 Verificação Unificada de CI (`gitpr check`):** Consolida linter, varrimento de segredos, bridges externos (Semgrep, Gitleaks, Bandit), revisão de IA opcional, risco e baseline num único comando de pipeline de CI, emitindo artefactos **SARIF 2.1.0**, JSON ou **JUnit XML** com códigos de saída determinísticos.
* **🎯 Pontuação Local de Risco (`gitpr risk`):** Calcula uma pontuação de risco determinística e explicável (0.0 a 100.0) e badge (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) a partir de sinais locais do repositório — caminhos críticos, testes em falta, migrations, histórico de bugs e achados estáticos.
* **📜 Policy Packs (`gitpr policy`):** Adota um **Policy Pack** YAML versionado (skills de revisão, regras de linter, substituições de severidade, caminhos críticos, pesos de risco, convenções de PR/commit) registado em `.gitpr/policy.lock.yml`, com packs embutidos (`laravel-quality`, `node-quality`, `php-security`, `vue-quality`).
* **📊 Baseline e Supressões Auditáveis (`gitpr baseline`):** Regista achados existentes em `.gitpr/baseline.json` para que cada execução os classifique como `new`, `existing`, `resolved`, `ignored` ou `accepted_debt` — apenas `new` bloqueia; toda supressão tem um motivo e a dívida aceite tem dono e prazo opcional.
* **🎓 Mentor Pedagógico (`gitpr mentor`):** Detalha os achados da revisão com contexto educativo — porque é importante, analogia do mundo real, perguntas guiadas e lição-chave. Também disponível dentro das revisões via `--mentor`.
* **🧭 Guia para Revisores (`gitpr explain`):** Gera um resumo conciso do que mudou, porquê, onde os revisores devem focar-se e possíveis riscos de regressão; também disponível nas descrições de PR via `--explain`.
* **🧪 Geração de Testes com IA (`gitpr tests generate`):** Analisa o diff, um ficheiro alvo (`--file`) ou um achado de revisão (`--finding`) e gera suítes de teste executáveis (pytest, jest, vitest, phpunit, pest); `--apply` grava em disco.
* **🎬 Demo Guiada (`gitpr demo`):** Executa o pipeline real sobre um exemplo gravado embutido (mensagem de commit, code review, descrição de PR) com um fornecedor de IA falso — sem API key, sem repositório Git e sem rede.
* **🏅 Badge de Adoção (`gitpr badge`):** Imprime um badge Markdown do BadgeForge para o README do projeto; Pull Requests publicados incluem um badge com as contagens do linter do diff (`GITPR_BADGE=false` desativa).
* **🧩 Extensão de Editor e GitHub Action:** Inclui uma extensão VS Code fina (`extensions/vscode/`) que comunica com o servidor `gitpr-mcp`, e uma GitHub Action composta (`action.yml`) que envolve `gitpr check` com upload de SARIF/JSON/JUnit.
* **💬 Chat de Pair-Programming (`-ch` / `--chat`):** TUI interativa onde a IA vê o diff atual e mantém uma conversa contextual, com memória por branch, comandos slash (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patch e exportação de sessão.
* **🔌 Servidor MCP (`--mcp` / `gitpr-mcp`):** Expõe todas as capacidades de IA como **18 ferramentas**, **19 recursos** e **7 prompts** para editores compatíveis com MCP (VS Code, Cursor, Claude Desktop, Zed, Claude Code). Instalação automática via `gitpr-mcp --install <editor|auto>`. Invocação direta sem servidor persistente: `gitpr-mcp --tool <name> --tool-args '{...}'` — JSON em stdout, diagnósticos em stderr (seguro para pipes, scripts e CI).
* **📊 Métricas e Telemetria Local (`gitpr metrics`):** Ledger offline de uso — uma linha SQLite por comando executado (comando, status, fornecedor, modelo, tokens, duração, autor, módulos) — com exportação CSV/JSON, merge de bundles, dashboard TUI com gráficos ASCII e janelas de tempo configuráveis, tudo com escopo por repositório.
* **🧙 Assistente de Setup (`--install`):** Configuração guiada em 5 passos — configuração local do projeto, templates de skill e linter, git hooks, configuração MCP nos editores detetados e verificação da API key do fornecedor de IA.
* **🌱 Semeadura da Configuração do Projeto (`gitpr seed` / `--seed`):** Cria `.gitpr/conf/gitpr.config.yml` e `.gitpr/conf/gitpr.smart-excludes.json` sem percorrer o assistente de setup interativo.
* **🪄 Assistente de Forge SCM (`--init`):** Deteta a forge do repositório pelo remote origin (GitHub, GitLab, Bitbucket Cloud, Azure DevOps), recolhe extras do fornecedor e o token de acesso, valida-o contra a API da forge e persiste a configuração — apenas em caso de sucesso: o token encriptado no slot da própria forge (`GITLAB_TOKEN_ENCRYPTED`, …), mais um override `scm.provider` no ficheiro do projeto apenas quando a forge escolhida não é a detetada.
* **🔎 Estado de Ficheiros (`--status`):** Lista ficheiros não commitados categorizados (novos / modificados / eliminados) — rápido, sem IA e sem rede.
* **🧩 Sistema de Plugins (`--plugins`):** Packs globais de regras de linter (`~/.gitpr/plugins/linter/*.yml`) e prompts MCP (`~/.gitpr/plugins/prompts/*.md`) aplicados aditivamente em todos os projetos.
* **🔄 Multi-Modelo (Agnóstico de IA):** Escolha entre **Google Gemini**, **DeepSeek** ou **Ollama** (local, sem rede) como motor de raciocínio, alternando dinamicamente via .env ou flag `--provider`, com fallback automático entre fornecedores.
* **🌐 Internacionalização (`--lang`):** Interface em 5 idiomas com deteção automática do SO, fallback para inglês e override temporário por flag.
* **🗜️ Otimização de Tokens (Map-Reduce + Smart Excludes):** Diffs acima de ~90k tokens são divididos em chunks por ficheiro (com particionamento de tokens por fornecedor) e resumidos (Map) antes da consolidação final (Reduce). Lockfiles, ficheiros minificados e documentação são excluídos automaticamente do diff (listas remotas + configuração local por projeto).
* **🔄 Auto-Update (`-u` / `--update`):** Consulta o PyPI por uma versão mais recente e bloqueia a execução até a ferramenta ser atualizada com `pip install --upgrade gitpr-cli`.

---

## **🛠️ Detalhes de Desenvolvimento e Arquitetura**

O GitPR foi arquitetado com foco em **Performance**, **Segurança** e **Extensibilidade**.

### **1. Facade/Mediator (core.py)**

O módulo `core.py` orquestra tudo: operações git, montagem de prompts, cache, skills, hooks, smart excludes e saída em ficheiro. A CLI (`main.py`) apenas encaminha flags; os módulos especializados (IA, linter, blame, issues, MCP, métricas, TUI) são coordenados pelo core. Os componentes visuais ficam isolados no subpacote `src/ui/`.

### **2. Sistema de Skills (Prompt Engineering Desacoplado)**

Em vez de fixar os *prompts* da IA no código Python, o GitPR usa um sistema de ficheiros .md locais (Skills) que funcionam como *System Instructions*.

* `.gitpr.commit.md`
* `.gitpr.pr.md`
* `.gitpr.review.md`
* `.gitpr.filereview.md`
* `.gitpr.issue.md`
* `.gitpr.blame.md`
* `.gitpr.release.md` (com front matter YAML `language:` lido por `skill_frontmatter.py`)
* `.gitpr.fix.md`
* `.gitpr.tests.md`
* `.gitpr.explain.md`
* `.gitpr.mentor.md`
* `gitpr.linter.yml` — não é uma skill: é o catálogo de regras do linter
* `.gitpr.risk.yml` — não é uma skill: é a configuração de regras de pontuação de risco

Isto permite que cada equipa adapte a "personalidade" e as regras de negócio da IA sem alterar uma única linha do código-fonte da ferramenta. Os ficheiros vivem em `.gitpr/skill/` (com migração automática dos caminhos legados da raiz do projeto).

### **3. Strategy Pattern para Fornecedores de IA**

O módulo `ai_providers.py` isola a comunicação com as APIs externas. O motor (Core) só pede JSON, e este módulo decide como montar o pedido usando o SDK da Google (Gemini) ou o SDK da OpenAI (DeepSeek e Ollama — 100% compatíveis com a API da OpenAI). Características:

* **Retry Automático** (3 tentativas, intervalo de 2s) para instabilidade de rede.
* **Fallback automático** para o outro fornecedor quando o configurado falha.
* **JSON estruturado obrigatório** e temperatura 0.0 para saída determinística.
* **Tiering de modelos por complexidade:** tarefas simples (commit) usam o modelo secundário/barato; tarefas avançadas (review, PR, issue) usam o modelo primário.

### **4. Segurança das Chaves (Criptografia)**

As API keys (API_KEYS) nunca são guardadas em texto simples. O módulo `security.py` usa a biblioteca cryptography (Fernet) para gerar uma chave mestra local e guardar as credenciais encriptadas no ficheiro `~/.gitpr/.env`. Cada forge tem o seu próprio slot de token encriptado (`GITHUB_TOKEN_ENCRYPTED`, `GITLAB_TOKEN_ENCRYPTED`, `BITBUCKET_TOKEN_ENCRYPTED`, `AZURE_DEVOPS_TOKEN_ENCRYPTED`), validado contra a API da forge antes do uso, com loop de reautenticação (máx. 3 tentativas) quando expira.

### **5. Sistema de Cache MD5**

Para poupar consumo de tokens de IA (dinheiro) e tempo (latência), o GitPR cria um hash MD5 do *prompt* gerado a partir do *diff*. Se o programador pedir um Code Review do mesmo código duas vezes, o sistema recupera a resposta do diretório `~/.gitpr/cache/prompts/` instantaneamente. Cada entrada guarda **repo + branch** — o filtro duplo evita colisões entre projetos com o mesmo nome de branch, e o histórico de PR em cache alimenta o contexto de issue por histórico (`-ht`) e o backfill de métricas.

### **6. Triplo "Quality Gate" (Performance)**

A ferramenta foi desenhada para equilibrar o consumo de recursos:

* **Camada 1 (Linter Local):** Rápida (<100ms), offline, focada em sintaxe (via `linter_engine.py`, `.gitpr.linter.yml`, o ruleset embutido de varrimento de segredos `security_ruleset.py` e plugins globais de linter).
* **Camada 2 (Bridges Externos):** Bridge Checkstyle para ESLint/PHPCS/Stylelint mais bridges SAST para Semgrep, Gitleaks e Bandit (`src/infrastructure/linter/external/`) — os achados são filtrados pelas linhas alteradas no diff.
* **Camada 3 (IA na Nuvem):** Profunda (2s-8s), online, focada em semântica e intenção.

### **7. Map-Reduce para Diffs Gigantes**

Quando o diff excede ~90k tokens estimados, o GitPR divide-o em chunks por ficheiro (preservando os cabeçalhos `diff --git`), pede à IA um resumo técnico de cada parte (Map) e unifica tudo na mensagem final de commit, review, PR ou issue (Reduce). Ficheiros únicos grandes são ainda fatiados conforme os limites de tokens por fornecedor (ADR-0035). Ativação automática, sem flags — com progresso na consola e métrica própria.

### **8. Smart Excludes (Otimização de Tokens)**

Ficheiros que não são código são removidos do diff antes de ir para a IA, em duas camadas controladas remotamente: lockfiles/gerados (`.lock`, `*.min.js`, `*.map`, `*.svg`…) e prosa de documentação (`*.md`, `*.txt`, `*.rst`…). A documentação alterada ainda é comunicada à IA como **metadados** (apenas caminhos, sem conteúdo). Cada projeto pode adicionar exclusões locais em `.gitpr/conf/gitpr.smart-excludes.json`, fundidas com a lista global em tempo de execução. Overrides via env: `GITPR_SKIP_SMART_EXCLUDES`.

### **9. Verificação de Ficheiros Unstaged**

Antes de qualquer comando de IA, o GitPR lista os ficheiros não commitados (novos/modificados/eliminados) e oferece uma TUI de seleção de staging — ou faz auto-stage quando `GITPR_AUTO_STAGE=true`. O comportamento é adaptado por comando (PR/issue exigem staging, review apenas informa) e pode ser desligado com `--no-unstaged-check`.

### **10. Saída Centralizada (.gitpr/reports/)**

Todos os artefactos gerados (PR, review, full review, file review, blame, issue, linter, release, generator, fix e tests) são guardados em `.gitpr/reports/<type>/` via `resolve_output_path()`. Caminhos personalizados no `.env` (com separador de diretório) são respeitados — apenas nomes "simples" de ficheiro são redirecionados (retrocompatível). O relatório do linter só é gerado quando há violações.

### **11. Ledger Local de Uso (ledger.py + metrics.py)**

A telemetria de uso é um ledger **SQLite** local em `~/.gitpr/metrics/telemetry.db` (WAL, chave primária UUID, `PRAGMA user_version`), escrito de forma **síncrona** — uma linha por comando executado — para que um processo de hook nunca sobreviva à sua própria escrita de telemetria.

* `src/ledger.py` é o único escritor; `log_command_metric()` resolve o contexto git uma vez por processo e regista comando, status, fornecedor, modelo, tokens, duração, autor, módulos e custo.
* `src/metrics.py` mantém as superfícies de leitura; `gitpr metrics` é um grupo que expõe `export`, `bundle`, `merge`, `migrate`, `prune`, `purge`, `dashboard` e o oculto `hook-event`; cada métrica é calculada uma vez e renderizada uma vez para CLI e TUI.
* O custo usa uma tabela USD embutida para os modelos distribuídos, substituída por modelo via `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`; ambas as taxas são obrigatórias, e `GITPR_METRICS_CURRENCY` diferente de USD descarta a tabela.
* `bundle` exporta a janela como um `.db` autónomo que `merge` importa por UUID, recusando esquemas mais novos antes do `ATTACH`; linhas `cache_backfill` reconstruídas do cache de IA ficam fora dos agregados de execução, e o dashboard desenha gráficos ASCII (`ascii_chart.py`).

### **12. Sistema de Plugins Global**

`~/.gitpr/plugins/` guarda packs de regras de linter (`linter/*.yml`) e templates de prompts MCP (`prompts/*.md`). As regras são fundidas **aditivamente** com o `.gitpr.linter.yml` do projeto; os prompts tornam-se resources e prompts dinâmicos do MCP via closures de fábrica (evitando late-binding em loops). Plugins malformados geram um aviso, nunca quebram a execução.

### **13. Servidor MCP (Isolamento de stdout)**

O `mcp_server.py` corre sobre stdio e expõe **18 ferramentas anotadas** (`get_git_context`, `analyze_diff`, `list_unstaged_files`, `analyze_unstaged_diff`, `get_full_diff`, `generate_commit_message`, `review_code`, `full_review`, `generate_pr_description`, `run_linter`, `analyze_blame`, `generate_issue`, `list_fix_candidates`, `review_remote_pr`, `get_baseline_status`, `get_usage_metrics`, `run_check`, `publish_pull_request`), **19 recursos** (skills, linter, resumo de baseline e prompts) e **7 prompts** pré-construídos. A arquitetura isola o JSON-RPC via **monkey-patching de stdout** (todo print é redirecionado para stderr, expondo apenas o buffer real ao transporte MCP) — aplicado antes de qualquer import interno. O modo `--tool` invoca qualquer ferramenta diretamente pela linha de comandos sem servidor persistente. Como o SDK MCP executa handlers sync inline no event loop, todos os handlers são envolvidos por um decorator `_offload` (threads worker anyio) para que trabalho bloqueante (subprocess do git, downloads, chamadas de IA) nunca congele o servidor stdio.

### **14. Ecossistema TUI (Textual)**

As interfaces visuais vivem em `src/ui/` e seguem padrões comuns: estado retornado via `final_action`/`final_message` (permitindo loops de reautenticação no main), chamadas de IA em threads de fundo, modais de ajuda (F1) com URLs localizadas, e o wrapper `_with_real_stdout()` que contorna o conflito Textual×click no Windows. Aplicações: `PrPublishApp` (publicação de PR com staging, commit, linter e ecrãs de erro), `IssueApp`, `PrPickerApp`, `TransferIssueScreen`, `CommitApp`, `ChatApp`, `ConfigApp`, `MetricsApp`, `MetricsMigrationApp`, `LinterApp` e as apps em `src/ui/demo/`.

### **15. Motor de Internacionalização (__())**

`src/i18n.py` implementa um motor inspirado no helper `__()` do Laravel: chaves em inglês no código, traduções em JSON (`~/.gitpr/langs/{lang}.json`) descarregadas OTA quando o idioma muda, fallback para o próprio texto em inglês e suporte a placeholders nomeados. Idiomas: EN, PT-BR, PT-PT, ES, FR. Todas as strings voltadas ao utilizador — CLI, TUI, erros de fornecedor e ajuda contextual — passam por `__()`. O invariante é imposto pela guarda AST `TestDisplayedTextUsesI18n` em `tests/test_i18n.py`: toda chave passada a `__()` deve ser um literal de string e literais nos pontos de exibição de CLI/TUI/SCM/MCP devem ser envolvidos em `__()` (apenas uma pequena allowlist de fragmentos de formatação está isenta). Os seis catálogos em `langs/` (`pt_br`, `pt_pt`, `es_es`, `es`, `fr_fr`, `fr`) são mantidos com conjuntos de chaves idênticos por `tests/sync_i18n.py` (`es` espelha `es_es`, `fr` espelha `fr_fr`). Os termos técnicos de estado `ORIGIN`/`REFACTORING` em `blame_engine.py` ficam sem tradução de propósito.

### **16. Version Markers (Recursos OTA)**

Recursos remotos (traduções, thinking words, smart excludes, presets de linter, scripts de hook) são novamente descarregados em lote quando os marcadores de versão (`__lang_version__`, `__scripts_version__` em `updater.py`) mudam. Os hooks instalados são comparados com `SCRIPTS_VERSION` + `SCRIPTS_INSTALLED_LANG` no `.env` e **sincronizados automaticamente em silêncio** a cada execução (respeitando `SCRIPTS_LANG`, o idioma escolhido pelo utilizador, ou o idioma da interface quando vazio).

Os cinco marcadores (`LANG_VERSION`, `SMART_EXCLUDES_VERSION`, `THINKING_WORDS_VERSION`, `LINTER_PRESETS_VERSION`, `SCRIPTS_VERSION`), o que cada um armazena em cache e a ordem correta para publicar uma alteração estão documentados em **[version-markers.md](version-markers.md)**.

### **17. Sistema de Auto-Update**

O GitPR é distribuído exclusivamente via PyPI, e o módulo `updater.py` consulta a API JSON do PyPI (`pypi.org/pypi/gitpr-cli/json`) como fonte única de verdade da versão publicada. A verificação é guardada diariamente em cache (`~/.gitpr/update_cache.json`) e protegida por uma verificação de ligação (socket `8.8.8.8:53`) antes de qualquer operação de rede.

Quando a versão publicada é mais recente que `__version__`, o gate de arranque **bloqueia a execução**, imprime o comando de upgrade e sai com código diferente de zero — não há fallback que mantenha uma versão desatualizada a correr. O gate é saltado nos modos `--quiet`, `--hook` e `--mcp`, em `-u`/`--update` (o comando que explica como atualizar) e na ajuda contextual; quando a versão publicada não pode ser determinada (offline), a ferramenta corre normalmente.

### **18. Spinner Adaptativo**

Durante chamadas de IA, o `spinner.py` corre em thread de fundo com caracteres braille, "thinking words" descobertas letra a letra (lista controlada remotamente, em cache por versão) e velocidade adaptativa ao comprimento da frase.

### **19. SCM Multi-Forge (ScmProvider)**

A publicação de PR e issues não é exclusiva do GitHub: `src/infrastructure/scm/` abstrai as forges de alojamento de código por trás de um contrato (GitHub, GitLab, Bitbucket Cloud e Azure DevOps são totalmente suportados):

* **`base.py`** — ABC `ScmProvider` (PR, diff, comment, issues, sub-issues, limpeza de projetos, revisores, teste de ligação, parsing de repo), as dataclasses `RepoRef`/`PullRequestRequest`/`PullRequestResult`/`IssueRequest`/`IssueResult` e a hierarquia `ScmProviderError` / `ScmNotSupportedError`.
* **Providers** — um módulo por forge (`github_provider.py`, `gitlab_provider.py`, `bitbucket_provider.py`, `azure_devops_provider.py`), cada um implementando os mesmos verbos com auth e payloads específicos; `list_pull_requests(repo, state, since, until)` é paginado nos quatro e `supports_reviewable_diff` / `supports_merged_dates` declaram capacidades antes de qualquer chamada de rede. Providers **levantam** `ScmProviderError` (`http_status` 0 = rede) — os antigos tuples silenciosos `(ok, data, status)` sobrevivem apenas na fronteira da UI (`src/github_api.py` é agora um shim deprecado).
* **`factory.py`** — `resolve_scm_provider()` constrói o provider a partir das configurações planas que `src/scm_settings.py` resolve por repositório (override do projeto → remote origin → `github`); `detect_provider_from_remote()` adivinha a forge pela URL do remote origin e, com `default=None`, informa "desconhecida" em vez de assumir GitHub.
* **Assistente `--init`** — `core.run_scm_init_wizard()` deteta a forge, recolhe extras do fornecedor (organização/projeto Azure, utilizador Bitbucket) e o token de acesso, valida via `test_connection()` (3 tentativas, re-prompt em 401) e persiste **apenas em caso de sucesso**: o token no slot da forge (Fernet) mais a base URL e extras em `~/.gitpr/.env`, e o override do projeto quando difere da forge detetada.
* **Notas de design** — veja [scm-multiforge.md](scm-multiforge.md) e o [glossário e ADR Multi-Forge](plans/glossary-scm-multiforge.md) em `docs/plans/` para peculiaridades por forge (`api-version` do Azure, `iid` vs `id` no GitLab, App Password no Bitbucket, diff textual do Azure), desvios aprovados e provisionamento por repositório (ADR-0028 / ADR-0033).

### **20. Alvo de PR Local ao Projeto (project_config.py)**

A branch contra a qual um pull request é aberto já não é apenas uma flag ou um default da máquina. `src/project_config.py` possui um **ficheiro versionado na raiz do repositório** — `.gitpr/conf/gitpr.config.yml` — para que o alvo viaje com o projeto em vez de viver no `~/.gitpr/.env` de cada programador:

```yaml
# Project configuration for GitPR — versioned with the repository.
pull_request:
  base_branch: develop
```

* **Cadeia de resolução** — `resolve_pull_request_base()` aplica `--base` → ficheiro do projeto → `PR_DEFAULT_BASE` → `origin/HEAD` detetado → `main`. Todo consumidor (fluxo padrão de PR, `--no-edit`, `PrPublishApp`, MCP `publish_pull_request`) passa por este único resolver; um YAML quebrado é reportado e a resolução continua a descer a cadeia, nunca reparado.
* **Semeadura** — o ficheiro é criado na primeira invocação dentro de um repositório e por `--install`, e nunca é sobrescrito. `GITPR_SKIP_PROJECT_CONFIG_SEED` desativa esse comportamento (suite de testes).
* **Validação** — `verify_remote_base()` recusa um alvo ausente no `origin` (com o comando `git fetch` a executar) e, antes disso, um alvo igual à branch em checkout, levantando `CurrentBranchError` — um `BaseBranchError` mais estreito, para que o CLI e o mapeamento de erros do MCP continuem a funcionar sem alterações.
* **Reparação** — uma publicação interativa (sem `--base`, stdin tty, sem `--quiet`) cujo alvo do projeto é a branch atual abre `src/ui/pr_base_app.py::BaseBranchPromptApp`, grava a branch escolhida no ficheiro do projeto e resolve novamente. `--quiet`, stdin não interativo e `--base` explícito mantêm o erro em vez de reescrever o repositório.
* **TUI de configuração** — `gitpr config` ganhou uma categoria **Project** suportada por `ConfigField.store` (`STORE_ENV` / `STORE_PROJECT`). A linha da branch é um picker sobre `list_branches()` (branches locais mais `origin/*`, `origin/HEAD` excluído) que nunca oferece a branch atual, rotula um valor atual guardado como **(current branch)** e recusa uma edição que o gravaria. Cada campo também pode transportar uma ligação de documentação própria: `ConfigField.doc` alimenta o botão `📚 Documentation` e a linha de ligação renderizada por `FieldRow` com uma URL sensível ao idioma (`config-tui.md` §1.5).
* O ficheiro do projeto controla **apenas o alvo do PR**: a base do diff da IA continua a ser a branch padrão detetada. Essa divisão é dívida conhecida, registada em [ADR-0016](adr/0016-project-local-pr-base.md).

### **21. Subpacote Fix (src/fix/, gitpr fix)**

Os achados de revisão tornam-se diffs unificados revísiveis dentro do subpacote `src/fix/` (ADR-0005). O fluxo é apenas-leitura até `--apply`:

* **Extração e classificação** — `patch_extractor.py` transforma blocos de código cercados da revisão em cache em diffs unificados validados; `patch_safety_classifier.py` é puro (sem I/O) e classifica cada patch como `SAFE`, `REVIEW_REQUIRED` ou `EXPERIMENTAL` a partir de limites de tamanho e caminhos excluídos (`GITPR_FIX_SAFE_MAX_LINES_CHANGED`, `GITPR_FIX_SAFE_EXCLUDED_PATHS`).
* **Aplicação e histórico** — `apply_fix.py` executa `git apply --check` através de `src/infrastructure/git/patch_applier.py` antes de tocar na árvore; cada patch aplicado é registado em `.gitpr/fix_history.json` (`fix_history.py`).
* **Rollback** — `rollback_fix.py` reverte um patch registado com `git apply --reverse`; `patch_provenance.py` contém o contrato de dados partilhado pelos módulos.

### **22. Revisão Remota de PR (src/review/, gitpr review-pr)**

O `gitpr review-pr` revê um pull request já aberto na forge sem fazer checkout da branch (ADR-0006):

* **Fonte de diff fora do motor** — `diff_source.py` modela `DiffOrigin`/`DiffSource` (proveniência e escopo de cache) e `diff_normalizer.py` valida o diff e aplica smart excludes em Python.
* **Metadados da forge e gate** — `remote_pr.py` orquestra a obtenção na forge via `ScmProvider.get_pull_request()` e `get_pull_request_diff()`; `supports_reviewable_diff` barra o fluxo antes de qualquer chamada de rede (Azure DevOps devolve uma lista de ficheiros, não um diff unificado).
* **Renderização partilhada** — `render.py` compõe o artefacto de revisão para os fluxos local e remoto; `--post-comment` publica o resultado de volta no PR pelo provider.

### **23. Split de Commits Atómicos (src/split/, gitpr split)**

O `gitpr split` propõe um commit por grupo lógico de hunks sem alterar a working tree até `--apply` (ADR-0007):

* **Parsing puro** — `hunk_parser.py` converte texto de diff em modelos `Hunk`/`OpaqueSection`/`ChangeUnit` e reconstrói patches (`build_patch`), sem nunca correr git; `split_plan.py` define o contrato de dados.
* **Agrupamento por IA e pré-validação** — `hunk_grouper.py` monta o prompt dentro de um orçamento, chama a IA uma vez e valida o agrupamento; `generate_split_plan.py` executa a pré-validação de conflitos e permanece apenas-leitura.
* **Aplicação seletiva** — apenas `apply_split_plan.py` modifica: faz stage de hunks via `src/infrastructure/git/selective_stager.py`, verifica-os em `HEAD` e commita um grupo de cada vez.

### **24. Motor de Release (release_engine.py, gitpr release)**

O subcomando `gitpr release` (ADR-0003 / ADR-0004) ancora o intervalo de commits em **a secção de versão anterior do changelog**, não em `git describe`:

* **Intervalo e classificação** — `release_engine.py` lê a secção anterior, descarta commits cujo hash curto já aparece noutra secção (`_drop_released`) e aborta quando nada sobrevive; `commit_classifier.py` classifica Conventional Commits e `version_bump.py` sugere o bump semântico.
* **Changelog e links** — `changelog_builder.py` escreve bullets no formato `- subject ([hash](url)) — scope · [#n](url) · date`; uma segunda passagem sobre commits de merge recupera números de PR e `src/infrastructure/scm/web_links.py` monta URLs de commit/PR/utilizador.
* **Resumo e publicação** — `upsert_changelog(force=True)` substitui apenas a secção `## [x.y.z]` do `CHANGELOG.md`; um resumo executivo de IA é gerado e `--publish` cria o release na forge.

### **25. Suíte de Issues (--pr, Transferência, Sub-issues, Auto-close)**

O comando `-is` ganhou uma família de funcionalidades que partilham a TUI `IssueApp` e o contrato de issues do `ScmProvider`:

* **Issues retroativas de PRs (`--pr`)** — `src/ui/pr_picker_app.py` lista pull requests via `list_pull_requests()` paginado; os metadados, a descrição e o diff do PR alimentam o motor de contexto de issue (`issue-by-pr.md`).
* **Transferência entre repositórios** — `src/ui/transfer_issue_screen.py` e os métodos de transferência do provider movem uma issue recém-criada para outro repositório da mesma forge (GitHub e GitLab), rastreada pela configuração de projeto `issue.transfer_enabled` com fallback global `GITPR_ISSUE_TRANSFER` (`issue-transfer.md`).
* **Sub-issues nativas do GitHub (`--parent`, `--remove-from-projects`)** — `parse_issue_url()` (exportado por `src/infrastructure/scm/`) aceita um número, `#number` ou URL de issue do GitHub (incluindo de outro repositório); `GitHubProvider.add_sub_issue(parent_repo=...)` resolve o node ID da issue pai nesse repositório e executa `addSubIssue`. O switch `#create_sub_issue` do formulário é opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`) e revela o campo `#parent_issue`; um URL de issue pai de outro repositório dispensa a `TransferIssueScreen`, mantendo a issue no repositório atual. `remove_issue_from_projects()` pagina `projectItems` e chama `deleteProjectV2Item`, aguardando a automação do GitHub Projects (`project_cleanup_delay`, 2,5 s, 2 passagens); ligação e limpeza correm como **operações independentes** com degradação graciosa (`sub-issues.md`).
* **Fecho automático de issue** — `src/issue_autoclose/` mantém um registo por repositório, resolve a issue a fechar e insere a linha de fecho na próxima descrição de PR (ADR-0020 a ADR-0027, multi-forge pelo ADR-0027).
* **Invariantes partilhadas** — forges não-GitHub levantam `ScmNotSupportedError` em vez de falhar o fluxo; `--parent` força a ativação do switch de sub-issue, e uma issue pai ausente ou inválida apenas emite um aviso — a issue é criada mesmo assim; `--parent` e `--remove-from-projects` são modificadores de `--issue` e geram erro de uso quando usados sozinhos.

### **26. Pipeline de Qualidade e Arquitetura em Camadas**

As funcionalidades de qualidade (check, risk, policy, baseline, mentor, explain, tests) seguem uma separação em camadas que mantém as regras de domínio puras e o I/O nas bordas:

* **Use cases de aplicação (`src/application/use_cases/`)** — 15 use cases orquestram os fluxos: `activate_policy_pack`, `baseline_gate`, `baseline_summary`, `calculate_risk`, `compare_against_baseline`, `create_baseline`, `generate_mentor_explanation`, `generate_pr_explanation`, `generate_test_file`, `install_policy_pack`, `publish_pull_request`, `resolve_effective_policy`, `run_check`, `suppress_finding` e `validate_policy_pack`.
* **Domínio (`src/domain/`)** — subpacotes puros `baseline`, `check`, `finding`, `linter`, `mentor`, `policy`, `pr`, `risk` e `tests_generation` contêm achados com fingerprint, comparação, resolução de policy, regras de risco e construtores de scaffold.
* **Infraestrutura (`src/infrastructure/`)** — `baseline` (`local_baseline_repository.py`), `policy` (`local_policy_repository.py`, `policy_pack_loader.py`), `ci` (`sarif_builder.py`, `junit_builder.py`, `masking.py`), `git` (`identity.py`, `risk_history_reader.py`, `test_matcher.py`, `patch_applier.py`, `selective_stager.py`) e `linter/external` fazem a ponte com o filesystem e ferramentas.
* **Check unificado (`gitpr check`)** — `src/application/use_cases/run_check.py` executa linter, segredos, bridges externos, revisão de IA opcional, risco e baseline, e então `src/infrastructure/ci/` emite SARIF 2.1.0, JSON ou JUnit XML com códigos de saída `0` (ok), `1` (violações) e `2` (erro); `action.yml` envolve este comando (ADR-0014, ADR-0029).
* **Comandos policy, risk e baseline** — `gitpr policy` resolve e trava policy packs (`src/policy_packs/`: laravel-quality, node-quality, php-security, vue-quality); `gitpr risk` pontua diffs (`domain/risk/risk_calculator.py`); `gitpr baseline` classifica achados contra `.gitpr/baseline.json`, enquanto `mentor` e `explain` enriquecem revisões e descrições de PR (ADR-0010 a ADR-0013, ADR-0018).

### **27. Usage Log, Demo Guiada e Badge de Adoção**

Três superfícies de apoio ajudam a adoção e a observabilidade sem tocar no pipeline principal:

* **Usage log** — `src/usage_log.py` regista cada invocação com versão, idioma e comando num ficheiro local para diagnóstico e suporte (`usage-log.md`).
* **Demo guiada** — `src/demo/` inclui `demo_runner.py`, `fake_ai_provider.py` e cenários gravados (`laravel_bug_fix`, `security_issue`); `gitpr demo` corre o pipeline real sem API key, sem repositório e sem rede, renderizando pelas apps Textual em `src/ui/demo/` (`demo.md`).
* **Badge de adoção** — `src/branding/badge_builder.py` e `badge_data.py` renderizam badges do BadgeForge para trechos de README e pull requests publicados (`badge.md`).

### **28. Extensão de Editor e GitHub Action**

O GitPR integra-se com editores e CI através de superfícies finas que delegam todo o trabalho à CLI ou ao servidor MCP:

* **Extensão VS Code** — `extensions/vscode/` é um **thin client** MCP que inicia `gitpr-mcp` e expõe as suas ferramentas, recursos e prompts dentro do editor (ADR-0015).
* **GitHub Action composta** — `action.yml` executa o pipeline unificado `gitpr check`, aceita fornecedor, API key e formato de artefacto (`sarif`, `json`, `junit`) e faz upload dos relatórios (ADR-0029).
* **Site de documentação** — a documentação da extensão e o guia de marketplace (`editor-extension.md`, `marketplace-publishing-guide.md`) seguem o contrato de fallback multilingue do site de docs (ADR-0030).

---

## **💻 Stack Tecnológico**

| Componente | Tecnologia |
| --- | --- |
| Framework CLI | click >= 8.0.0 |
| TUI (issues, PRs, chat, dashboard, demo) | Textual (ModalScreen, App, bindings) |
| IA (Gemini) | SDK `google-genai` |
| IA (DeepSeek / Ollama) | SDK `openai` (compatível com a API) |
| Servidor MCP | `mcp` (SDK oficial Python) |
| APIs de Forge | `requests` (REST + GraphQL, PAT via header) |
| Ledger local | SQLite (WAL, `PRAGMA user_version`) |
| Artefactos de CI | SARIF 2.1.0, JUnit XML, JSON |
| i18n | Motor `__()` próprio inspirado no Laravel |
| Config/Build | `pyproject.toml` + setuptools >= 61 |
| Criptografia | `cryptography.fernet` (simétrico) |
| Linter | `pyyaml` (regras) + regex |
| Testes | pytest + unittest.mock |
| Empacotamento | Pacote PyPI (wheel + sdist, `build`/`twine`) |

---

## **🗂️ Estrutura do Projeto**

```text
src/
├── main.py                 # CLI (Click) — roteamento de comandos e flags
├── core.py                 # Orquestração — ops git, prompts de IA, cache, skills, hooks
├── config.py               # Configuração, .env, API keys, modelos, plugins
├── config_schema.py        # Schema declarativo de `gitpr config` (campos, categorias, stores, ligações de documentação por campo)
├── project_config.py       # Config do projeto (.gitpr/conf/gitpr.config.yml): seed, resolver, validar
├── scm_settings.py         # Resolução de forge por repositório e slots de credencial
├── security.py             # Criptografia Fernet (API keys em repouso)
├── security_ruleset.py     # Ruleset embutido de varrimento de segredos
├── cache.py                # Cache local de respostas de IA (MD5, repo+branch)
├── ai_providers.py         # Camada unificada de chamada de IA (Gemini + DeepSeek + Ollama)
├── spinner.py              # Spinner braille animado com thinking words
├── i18n.py                 # Motor de internacionalização (__())
├── doc_links.py            # Construtor de URLs de documentação por idioma
├── net.py                  # Guarda de conectividade de rede
├── skill_frontmatter.py    # Leitor de front matter YAML das skills (idioma do release)
├── linter_engine.py        # Análise estática com regex (regras YAML) + linters externos
├── linter_wizard.py        # Assistente de linters externos (bridge Checkstyle)
├── blame_engine.py         # Arqueologia de código com git blame + IA
├── issue_engine.py         # Geração de issue com IA (4 motores de contexto)
├── diff_parser.py          # Helpers de parsing de diff
├── chat_memory.py          # Persistência de sessões de chat (repo+branch, histórico de diff)
├── tui_issue.py            # Validação de token SCM + ponto de entrada da TUI
├── ledger.py               # Ledger SQLite de uso (escritor síncrono)
├── metrics.py              # Superfícies de leitura de métricas, tabela de custo e secção de ciclo
├── ascii_chart.py          # Gráficos ASCII do dashboard de métricas
├── usage_log.py            # Log local de invocações
├── reviewer_resolution.py  # Resolução de login de revisores
├── reviewer_suggestion.py  # Cálculo de revisores sugeridos
├── suggest_reviewers.py    # Integração de revisores sugeridos no PR
├── release_engine.py       # Orquestração de `gitpr release`
├── changelog_builder.py    # Construtor de secção de changelog
├── commit_classifier.py    # Classificador de Conventional Commits
├── version_bump.py         # Sugestão de bump semântico de versão
├── github_api.py           # SHIM DEPRECADO → src/infrastructure/scm/github_provider.py
├── application/            # Use cases de aplicação
│   └── use_cases/          # 15 use cases (check, risk, policy, baseline, mentor, explain, tests...)
├── domain/                 # Regras de domínio puras
│   ├── baseline/           # Fingerprints, comparação, manifesto, supressões
│   ├── check/              # Config, saída e tipos de check
│   ├── finding/            # Tipos de achados normalizados
│   ├── linter/             # Mapeador de achados SAST
│   ├── mentor/             # Construtor de explicações do mentor
│   ├── policy/             # Resolver, checksum, manifesto, compatibilidade de policy
│   ├── pr/                 # Construtor da secção explain do PR
│   ├── risk/               # Calculadora, explicação, regras e tipos de risco
│   └── tests_generation/   # Detetor de framework e construtor de scaffold
├── fix/                    # `gitpr fix` — patches a partir de achados de revisão
├── review/                 # `gitpr review-pr` — revisão remota de PR
├── split/                  # `gitpr split` — split de commits atómicos
├── issue_autoclose/        # Registo e linha de fecho automático de issue
├── branding/               # Construtor e dados do badge de adoção
├── demo/                   # Runner da demo guiada, fornecedor de IA falso, cenários
├── policy_packs/           # Policy packs embutidos (laravel, node, php-security, vue)
├── infrastructure/         # Código de fronteira partilhado pelas features
│   ├── scm/                # SCM multi-forge: base, providers, factory, web_links
│   ├── git/                # patch_applier, selective_stager, identity, risk_history_reader, test_matcher
│   ├── baseline/           # Repositório local de baseline
│   ├── policy/             # Repositório local de policy e carregador de packs
│   ├── ci/                 # Builders SARIF/JUnit e masking
│   └── linter/external/    # Bridges Checkstyle/SAST (semgrep, gitleaks, bandit)
├── mcp_server.py           # Servidor MCP (stdio) + 18 tools / 19 resources / 7 prompts + modo --tool
├── updater.py              # Verificação de versão (PyPI), bloqueio de update obrigatório e version markers
└── ui/                     # Subpacote: componentes TUI (Textual)
    ├── config_app.py       # TUI de `gitpr config` (stores env + projeto)
    ├── issue_app.py        # TUI de edição e publicação de issue (switch de sub-issue condicionado à config, campo de issue pai por número/URL)
    ├── pr_picker_app.py    # Seletor de PR para issue retroativa
    ├── transfer_issue_screen.py # Ecrã de transferência de issue entre repositórios
    ├── commit_app.py       # TUI de mensagem de commit
    ├── pr_base_app.py      # Modal de reparação da branch base na publicação
    ├── pr_publish_app.py   # TUI do publicador de PR + seleção de staging + ecrãs de commit
    ├── chat_app.py         # TUI de chat de pair-programming
    ├── metrics_app.py      # TUI do dashboard de métricas (gráficos ASCII)
    ├── metrics_migration_app.py # Ecrã de migração do ledger de métricas
    ├── linter_app.py       # Exibição de violações do linter
    ├── help_screen.py      # Modal de ajuda (F1) — atalhos e instruções
    ├── pr_publish_help.py  # Modal de ajuda do publicador de PR
    └── demo/               # Apps TUI da demo guiada

scripts/            # Templates de git hooks localizados (5 idiomas)
templates/          # Templates remotos servidos do GitHub (--skill)
langs/              # Ficheiros de tradução (pt_br, pt_pt, es, es_es, fr, fr_fr)
extensions/vscode/  # Extensão VS Code thin client MCP
action.yml          # GitHub Action composta (gitpr check)
tests/              # Testes unitários (unittest + mock)
docs/               # Documentação técnica (EN canónico + sufixos de idioma)
docs/adr/           # Architecture Decision Records (0001..0035)
```

---

## **📜 Registos de Decisão de Arquitetura**

As decisões arquiteturais são registadas como ADRs numeradas em [docs/adr/](adr/):

| ADR | Título |
| --- | --- |
| [ADR-0001](adr/0001-scm-abstraction.md) | Abstração SCM Multi-Forge (`ScmProvider`) |
| [ADR-0002](adr/0002-reviewer-suggestion.md) | Sugestão de Revisores para Pull Requests (`suggest_reviewers`) |
| [ADR-0003](adr/0003-gitpr-release-subcommand.md) | Primeiro subcomando do CLI (`gitpr release` via `click.group`) |
| [ADR-0004](adr/0004-gitpr-release-flat-modules.md) | `gitpr release` em módulos flat (sem camadas DDD) |
| [ADR-0005](adr/0005-fix-subcommand-package.md) | `gitpr fix` em subpacote `src/fix/` |
| [ADR-0006](adr/0006-review-pr-subcommand.md) | Review de PR remoto como `gitpr review-pr`, com `DiffSource` fora do motor |
| [ADR-0007](adr/0007-split-apply-safety.md) | Split usa captura de diff própria, exige índice limpo e não aplica smart excludes |
| [ADR-0008](adr/0008-secret-ruleset-location-and-severity.md) | Security ruleset embutido no pacote, apenas `error`/`warning` |
| [ADR-0009](adr/0009-metrics-ledger.md) | Ledger de uso é SQLite, uma linha por execução, escrita síncrona |
| [ADR-0010](adr/0010-mentor-domain-package.md) | Estrutura de Domínio e Acoplamento de `gitpr mentor` |
| [ADR-0011](adr/0011-risk-scoring-domain-structure.md) | Arquitetura de Domínio e Ingestão do `gitpr risk` |
| [ADR-0012](adr/0012-policy-packs.md) | Policy Packs: manifesto declarativo sobre skills fixas |
| [ADR-0013](adr/0013-baseline-suppressions.md) | Baseline de achados: fingerprint sem conteúdo, decisões auditáveis e camadas |
| [ADR-0014](adr/0014-check-ci-command.md) | `gitpr check`: comando unificado de CI |
| [ADR-0015](adr/0015-editor-extension-thin-client.md) | Extensão de editor como thin client MCP |
| [ADR-0016](adr/0016-project-local-pr-base.md) | Base do pull request definida no projeto |
| [ADR-0017](adr/0017-secret-ruleset-coverage-extension.md) | Extensão de cobertura do security ruleset embutido |
| [ADR-0018](adr/0018-reviewer-attach-returns-read-back.md) | `request_pull_request_reviewers` devolve o read-back |
| [ADR-0019](adr/0019-canonical-package-version-ssot.md) | SSOT canónico da versão do pacote e sincronia da documentação de agentes |
| [ADR-0020](adr/0020-local-formato-registro.md) | Registo de issue: local, formato e versionamento |
| [ADR-0021](adr/0021-sem-chave-de-usuario.md) | Registo único por repositório, sem chave de utilizador |
| [ADR-0022](adr/0022-verificacao-de-estado.md) | Verificação de estado e política de falha |
| [ADR-0023](adr/0023-insercao-e-idempotencia.md) | Inserção na descrição e idempotência |
| [ADR-0024](adr/0024-momento-da-pergunta-e-modos.md) | Momento da pergunta e modos de execução |
| [ADR-0025](adr/0025-uso-do-scmprovider.md) | Uso do ScmProvider e escopo GitHub |
| [ADR-0026](adr/0026-ciclo-de-vida-do-registro.md) | Ciclo de vida do registo |
| [ADR-0027](adr/0027-multiforge-issue-autoclose.md) | Fecho automático de issue multi-forge (GitLab, Bitbucket, Azure) |
| [ADR-0028](adr/0028-per-provider-scm-settings.md) | Forge por repositório e credencial por provider |
| [ADR-0029](adr/0029-action-unified-check-migration.md) | Quebra de contrato na composite action (`action.yml`) com `gitpr check` |
| [ADR-0030](adr/0030-documentation-site-language-fallback.md) | Contrato de fallback multilingue no site de documentação |
| [ADR-0031](adr/0031-dashboard-ascii-charts-and-tabbed-navigation.md) | Gráficos 2D em ASCII e navegação por abas no dashboard de métricas |
| [ADR-0032](adr/0032-project-configuration-seed-segregation.md) | Segregação entre auto-seed de runtime e provisionamento explícito de configurações de projeto |
| [ADR-0033](adr/0033-per-repo-scm-provisioning-migration.md) | Nota de migração de SCM por repositório e provisionamento automatizado |
| [ADR-0034](adr/0034-strict-boolean-update-check-migration.md) | Semântica de avaliação estrita do switch `GITPR_SKIP_UPDATE_CHECK` |
| [ADR-0035](adr/0035-map-reduce-per-provider-token-partitioning.md) | Fatiamento intra-ficheiro e limites de tokens por provider no map-reduce |

---

## **📚 Documentação Detalhada**

Cada funcionalidade tem um guia dedicado em `docs/` (inglês canónico + `.pt_br` / `.pt_pt` / `.es_es` / `.fr_fr`):

* [pull-request-publication.md](pull-request-publication.md) — Publicador de PR (TUI, auto-commit, merge)
* [config-tui.md](config-tui.md) — `gitpr config`: categorias, stores env + projeto, base do PR
* [pr-descricao-padrao.md](pr-descricao-padrao.md) — Modo padrão de descrição de PR
* [understanding_chat_functionality.md](understanding_chat_functionality.md) — Chat de pair-programming
* [mcp-integration.md](mcp-integration.md) — Integração MCP com editores
* [mcp-annotations.md](mcp-annotations.md) — Anotações das ferramentas MCP
* [mcp-prompts.md](mcp-prompts.md) — Prompts MCP predefinidos
* [metricas-telemetria.md](metricas-telemetria.md) — Métricas e telemetria local
* [plugins-system.md](plugins-system.md) — Sistema de plugins global
* [map-reduce-diff.md](map-reduce-diff.md) — Map-reduce para diffs gigantes
* [smart-excludes.md](smart-excludes.md) — Otimização de tokens
* [hooks-versioning.md](hooks-versioning.md) — Versionamento e auto-sync de hooks
* [git-hooks-locais.md](git-hooks-locais.md) — Guia de git hooks locais
* [linter-regras-customizadas.md](linter-regras-customizadas.md) — Regras do linter e linters externos
* [guia-regex-gitpr.md](guia-regex-gitpr.md) — Guia de regex para regras do linter
* [github-ci-linter.md](github-ci-linter.md) — Integração em CI do linter
* [blame-arqueologo.md](blame-arqueologo.md) — Arqueologia de código (git blame)
* [issue-tui-help.md](issue-tui-help.md) — Issues padronizadas e TUI
* [gitpr-issue-option.md](gitpr-issue-option.md) — Opções de geração de issue
* [issue-by-pr.md](issue-by-pr.md) — Issues retroativas de Pull Requests existentes (`--pr`)
* [issue-transfer.md](issue-transfer.md) — Transferência de issue entre repositórios
* [sub-issues.md](sub-issues.md) — Sub-issues nativas do GitHub e limpeza de Project boards
* [issue-autoclose.md](issue-autoclose.md) — Fecho automático de issue (`--close-issue`)
* [commit-message-ia.md](commit-message-ia.md) — Mensagens de commit com IA
* [code-review-ia.md](code-review-ia.md) — Code review com IA
* [review-pr.md](review-pr.md) — Revisão remota de pull request (`gitpr review-pr`)
* [fix-command.md](fix-command.md) — Achados de revisão como patches revísiveis (`gitpr fix`)
* [split-command.md](split-command.md) — Split de commits atómicos (`gitpr split`)
* [release-notes.md](release-notes.md) — Changelog e notas de release (`gitpr release`)
* [check-ci.md](check-ci.md) — Check unificado de CI (`gitpr check`)
* [risk-scoring.md](risk-scoring.md) — Pontuação local de risco (`gitpr risk`)
* [policy-packs.md](policy-packs.md) — Policy packs de qualidade partilhados (`gitpr policy`)
* [baseline-suppressions.md](baseline-suppressions.md) — Baseline e supressões auditáveis (`gitpr baseline`)
* [mentor-mode.md](mentor-mode.md) — Explicações pedagógicas do mentor (`gitpr mentor`)
* [explain-pr.md](explain-pr.md) — Gerador de guia para revisores (`gitpr explain`)
* [tests-generate.md](tests-generate.md) — Geração de suítes de teste com IA (`gitpr tests generate`)
* [suggested-reviewers.md](suggested-reviewers.md) — Revisores sugeridos para pull requests
* [scm-multiforge.md](scm-multiforge.md) — Suporte SCM multi-forge
* [demo.md](demo.md) — Demo guiada (`gitpr demo`)
* [badge.md](badge.md) — Badge de adoção (`gitpr badge`)
* [editor-extension.md](editor-extension.md) — Extensão de editor VS Code
* [marketplace-publishing-guide.md](marketplace-publishing-guide.md) — Publicação da extensão no marketplace
* [usage-log.md](usage-log.md) — Log local de uso
* [install-wizard.md](install-wizard.md) — Assistente de setup
* [i18n_explanation.md](i18n_explanation.md) — Motor de i18n
* [github-pat-integration.md](github-pat-integration.md) — Segurança do GitHub PAT
* [git-status.md](git-status.md) — Listagem de estado de ficheiros não commitados
* [untracked-files.md](untracked-files.md) — Explicação de ficheiros não rastreados
* [auto-update.md](auto-update.md) — Auto-updater e bloqueio de update obrigatório
* [version-markers.md](version-markers.md) — Version markers e recursos OTA
* [tutorial/install-from-source.md](tutorial/install-from-source.md) — Instalação a partir do código-fonte e desbloqueio do gate de update
* [providers-ia.md](providers-ia.md) — Fornecedores de IA (Gemini, DeepSeek, Ollama)
* [skill-template.md](skill-template.md) — Sistema de skills e templates
* [animated-spinner.md](animated-spinner.md) — Spinner animado e palavras de raciocínio
* [smart-cache.md](smart-cache.md) — Cache local MD5 de prompts
* [secret-scanning.md](secret-scanning.md) — Ruleset de varrimento de segredos embutido
* [sast-bridges.md](sast-bridges.md) — Bridges SAST (Semgrep, Gitleaks, Bandit)
* [testing-and-ci.md](testing-and-ci.md) — Suite de testes e workflows de CI

Tutoriais (apenas em português):

* [github-issue-prompt-com-gh.md](extra/github-issue-prompt-com-gh.md) — Formatação e atualização de issues via gh CLI
* [como_reverter_commit_git_localmente.md](extra/como_reverter_commit_git_localmente.md) — Reversão de commits localmente
* [testar_sem_usar_pypi.md](extra/testar_sem_usar_pypi.md) — Testar sem gastar uma versão no PyPI
* [otimizacao-de-tokens.md](otimizacao-de-tokens.md) — Otimização de tokens em ficheiros de contexto (.gitpr.*.md)

---
