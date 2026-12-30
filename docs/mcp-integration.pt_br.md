# Integração MCP — GitPR

O GitPR suporta o **Model Context Protocol (MCP)**, permitindo integração direta
com editores e ferramentas de IA compatíveis com MCP como **VS Code**, **Cursor** e
**Claude Desktop**.

Quando conectado, o GitPR expõe suas capacidades com IA como ferramentas que o
assistente de IA do seu editor pode invocar — sem sair do editor ou abrir um terminal.

## Instalação Rápida

A maneira mais fácil de configurar o MCP é com o instalador integrado:

```bash
# Instalar para um editor específico
gitpr-mcp --install vscode      # Cria .vscode/mcp.json
gitpr-mcp --install cursor      # Cria .cursor/mcp.json
gitpr-mcp --install claude-code # Cria .mcp.json
gitpr-mcp --install claude      # Atualiza config do Claude Desktop
gitpr-mcp --install zed         # Atualiza config do Zed

# Auto-detectar editores e instalar para todos encontrados
gitpr-mcp --install auto
gitpr-mcp --install              # Igual a --install auto
```

O instalador:

* Cria o diretório de config do editor se ele não existir
* Mescla com a config existente — nunca sobrescreve outros servidores
* Mostra quais editores foram configurados
* É idempotente — seguro executar múltiplas vezes

## Ponto de Entrada Alternativo (`gitpr --mcp`)

O CLI principal `gitpr` também expõe um **alias oculto `--mcp`** que inicia o
servidor MCP diretamente:

```bash
gitpr --mcp    # Inicia o servidor MCP (igual ao gitpr-mcp)
```

Este alias sempre inicia o servidor — ele não suporta os modos `--list`,
`--describe`, `--install` ou `--tool` (use `gitpr-mcp` para eles). O banner de inicialização
é suprimido automaticamente para que o stdout fique limpo para o transporte
JSON-RPC.

## Invocação Direta via CLI

Você pode invocar qualquer ferramenta MCP diretamente do terminal sem iniciar o servidor.
Isso é útil para debugging, scripting e teste de ferramentas sem um cliente MCP.

```bash
# Ferramentas sem parâmetros
gitpr-mcp --tool get_git_context
gitpr-mcp --tool analyze_diff
gitpr-mcp --tool run_linter

# Ferramentas com parâmetros (JSON)
gitpr-mcp --tool analyze_blame --tool-args '{"file_path":"src/main.py","start_line":"10","end_line":"20"}'
gitpr-mcp --tool generate_commit_message --tool-args '{"provider":"gemini"}'
gitpr-mcp --tool generate_issue --tool-args '{"context_type":"history"}'

# Listar todas as ferramentas disponíveis e seus parâmetros
gitpr-mcp --tool
```

No modo CLI `--tool`, o JSON é a única saída: o stdout carrega apenas o payload —
todas as mensagens de diagnóstico (spinners, banners, logs) são suprimidas, então
o stderr permanece vazio. No modo servidor (MCP), as mensagens vão para stderr como
de costume. A configuração do `.env` é carregada automaticamente, então as chaves
de API funcionam sem prompts interativos.

> **Nota:** No Windows Command Prompt, use aspas duplas para `--tool-args` e
> escape as aspas internas: `"{\"file_path\":\"src/main.py\",\"start_line\":\"10\"}"`.
> PowerShell e shells Unix aceitam aspas simples como mostrado acima.

### Inspecionar os argumentos de uma ferramenta (`--describe`)

```bash
gitpr-mcp --describe generate_issue
```

Imprime um único objeto JSON com `name`, `description`, `parameters` (`type`,
`required`, `default`, `enum`, `description`), `annotations` e um `example` pronto
para executar. `type`, `required` e `default` vêm da assinatura Python do handler;
as descrições e os valores de `enum` vêm do catálogo (os mesmos `parameters`
enriquecidos que o `--list` traz para todas as ferramentas).

```json
{
  "name": "generate_issue",
  "parameters": {
    "context_type": {
      "type": "string",
      "required": false,
      "description": "Context source: 'diff' (default), 'history', or 'blame'.",
      "default": "diff",
      "enum": ["diff", "history", "blame"]
    }
  },
  "annotations": {"readOnlyHint": false, "destructiveHint": false, "idempotentHint": false},
  "example": "gitpr-mcp --tool generate_issue --tool-args '{\"context_type\": \"diff\"}'"
}
```

Uma ferramenta desconhecida imprime `{"status": "error", "message": ..., "available_tools": [...]}`
e encerra com exit 1.

## Ferramentas Disponíveis

| Ferramenta | Descrição |
|-----------|-------------|
| `get_git_context` | Branch atual, nome do repositório e URL do remote |
| `analyze_diff` | Diff git das alterações não commitadas (`git diff HEAD`) |
| `list_unstaged_files` | Arquivos não commitados agrupados como novos, modificados ou excluídos (JSON estruturado) |
| `analyze_unstaged_diff` | Apenas alterações não staged (`git diff` — index vs árvore de trabalho) |
| `get_full_diff` | Diff completo contra origin/main (`git fetch` + diff) |
| `generate_commit_message` | Mensagem de commit no formato Conventional Commits gerada por IA |
| `review_code` | Code review com IA das alterações locais (não commitadas) |
| `full_review` | Code review com IA de todas as alterações desde origin/main |
| `generate_pr_description` | Descrição completa de PR (título + corpo) |
| `run_linter` | Linter estático baseado nas regras do `.gitpr.linter.yml` |
| `analyze_blame` | Git blame + classificação IA (ORIGIN vs REFACTORING) |
| `generate_issue` | Issue estruturada a partir de diff, histórico ou contexto de blame |
| `list_fix_candidates` | Candidatos de correção da última revisão de código: cada achado com o patch que o corrige, sua classificação de segurança e seu id (somente leitura — nenhum patch é aplicado) |
| `review_remote_pr` | Revisão com IA de um pull request já aberto na forge, buscado pelo número sem fazer checkout da branch (somente leitura — nada é publicado) |
| `get_baseline_status` | Resumo do baseline técnico: entradas por status, regras mais ruidosas, dívida aceita e vencida, estado do checksum (somente leitura — nunca roda o linter, nunca grava) |
| `get_usage_metrics` | Ledger local de uso em uma janela: execuções, custo por modelo, módulos tocados, provedores e taxas de qualidade (somente leitura) |
| `run_check` | Pipeline unificado `gitpr check` (linter, bridges externos, varredura de segredos, pontuação de risco, baseline, revisão de IA opcional) em JSON estruturado |
| `publish_pull_request` | Publica um Pull Request na forge SCM configurada com título e corpo explícitos (nunca faz commit ou push automaticamente) |

## Recursos Disponíveis

| URI | Conteúdo |
|-----|---------|
| `skill://list` | Lista de todas as URIs de templates de skill disponíveis |
| `skill://pr` | Instruções de IA personalizadas para descrições de PR |
| `skill://commit` | Instruções de IA personalizadas para mensagens de commit |
| `skill://review` | Instruções de IA personalizadas para code reviews |
| `skill://filereview` | Instruções de IA personalizadas para auditorias de arquivos |
| `skill://issue` | Instruções de IA personalizadas para geração de issues |
| `skill://blame` | Instruções de IA personalizadas para análise de blame |
| `skill://release` | Instruções de IA personalizadas para notas de release |
| `skill://fix` | Instruções de IA personalizadas para patches de correção |
| `linter://config` | Regras YAML do linter (`.gitpr.linter.yml`) |
| `baseline://summary` | O resumo do baseline em JSON — a mesma resposta que a tool `get_baseline_status` devolve |

### Recursos de Prompts

Os templates de prompt também são expostos como recursos — e como prompts
selecionáveis no chat de IA do seu editor:

| URI | Conteúdo |
|-----|----------|
| `prompt://list` | Lista de todas as URIs de templates de prompt disponíveis |
| `prompt://review` | Code review completo da branch atual |
| `prompt://commit` | Geração de mensagem Conventional Commits |
| `prompt://pr` | Geração de descrição de Pull Request |
| `prompt://linter` | Execução do linter estático nas alterações |
| `prompt://issue` | Geração de issue estruturada a partir das alterações |
| `prompt://blame` | Rastreamento de origem de código com git blame + IA |
| `prompt://explore` | Exploração do contexto do projeto e skills disponíveis |

Prompts personalizados instalados em `~/.gitpr/plugins/` são registrados
automaticamente como `prompt://plugin/<nome>`.

O servidor também expõe estes **prompts** integrados (mensagens iniciais
selecionáveis no chat de IA do editor): *Review PR*, *Generate Commit Message*,
*Create PR Description*, *Run Code Linter*, *Create Issue from Diff*,
*Trace Code Origin* e *Explore Project Context*.

## Configuração nos Editores

### VS Code

Crie `.vscode/mcp.json` na raiz do seu projeto:

```json
{
  "servers": {
    "gitpr": {
      "type": "stdio",
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

Ou instale globalmente via configurações do VS Code.

### Cursor

Crie `.cursor/mcp.json` na raiz do seu projeto:

```json
{
  "mcpServers": {
    "gitpr": {
      "type": "stdio",
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

### Claude Code

Crie `.mcp.json` na raiz do seu projeto:

```json
{
  "mcpServers": {
    "gitpr": {
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

### Claude Desktop

Adicione ao `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "gitpr": {
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

### Zed

Adicione ao `settings.json`:

```json
{
  "context_servers": {
    "gitpr": {
      "command": {
        "path": "gitpr-mcp",
        "args": []
      }
    }
  }
}
```

## Exemplos de Uso

Após conectar o GitPR via MCP, você pode usar linguagem natural no chat de IA
do seu editor:

- **"Revise minhas alterações atuais"** → chama `review_code`
- **"Gere uma mensagem de commit para estas alterações"** → chama `generate_commit_message`
- **"Crie uma descrição de PR da minha branch"** → chama `generate_pr_description`
- **"Execute o linter no meu diff"** → chama `run_linter`
- **"Rastreie a origem das linhas 10-20 em src/main.py"** → chama `analyze_blame`
- **"Gere uma issue a partir das minhas alterações"** → chama `generate_issue`
- **"Em qual branch estou?"** → chama `get_git_context`

## Pré-requisitos

1. **GitPR instalado:** `pip install gitpr-cli`
2. **Chaves de API configuradas:** Execute `gitpr` uma vez interativamente para
   configurar as chaves de API, ou crie `~/.gitpr/.env` manualmente com suas chaves criptografadas
3. **Um editor compatível com MCP:** VS Code, Cursor, Zed, Claude Desktop, etc.

## Como Funciona

O comando `gitpr-mcp` inicia um servidor MCP via **transporte stdio** (entrada/saída
padrão). O editor o executa como um processo filho e se comunica via mensagens
JSON-RPC 2.0.

Para manter o canal JSON-RPC limpo, a saída de terminal do GitPR (banners, spinners,
mensagens coloridas) é automaticamente redirecionada para stderr ao executar no
modo MCP. Isso não requer nenhuma configuração — acontece de forma transparente.

## Solução de Problemas

### O editor não descobre as ferramentas do GitPR
- Verifique se `gitpr-mcp` está no seu PATH: `where gitpr-mcp` (Windows) ou `which gitpr-mcp` (Linux/macOS)
- Execute `pip install -e .` do diretório fonte do GitPR se estiver desenvolvendo localmente
- Verifique os logs do editor para erros de conexão MCP

### As ferramentas retornam erros
- Certifique-se de que as chaves de API estão configuradas em `~/.gitpr/.env`
- Verifique a saída stderr do servidor MCP (visível nos logs do editor)
- Execute `gitpr --help` normalmente para verificar se a CLI funciona

### Erro "Prompt interativo não está disponível"
- Você precisa pré-configurar as chaves de API em `~/.gitpr/.env` — o modo MCP não pode solicitar interativamente
- Execute `gitpr` uma vez no terminal para completar a configuração inicial
