# Survey — `gitpr-mcp --describe <tool>` (consulta JSON dos argumentos de uma tool)

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Task:** `mcp_describe_command`
- **Argumento original:** "Preciso de um comando no gitpr-mcp que retorne os argumentos que posso utilizar com cada comando exemplo seria usar -h algo como: `gitpr-mcp --tool -h generate_issue` Ele retornaria um json com os argumentos que esta tool recebe. Ja existe algum assim?"

## 1. Contexto e premissa

O pedido era um comando que listasse, em JSON, os argumentos aceitos por cada tool do `gitpr-mcp`. A pergunta "já existe algum assim?" foi respondida com fatos do código antes de qualquer desenho:

- `gitpr-mcp --list` **já** imprime JSON com as 18 tools e `parameters` (`type`/`required`/`description` por parâmetro) — porém tudo de uma vez, sem defaults/enums, a partir de um catálogo escrito à mão (`_build_tools_catalog()`, `src/mcp_server.py:1994`).
- `gitpr-mcp --tool` (sem nome) imprime help legível com `(required)`/`(optional)`; `--tool <nome> --tool-args '<json>'` executa.
- **Não existia** consulta JSON de uma tool isolada.
- `gitpr-mcp --tool -h generate_issue` **não** faz o pedido: `-h` é o help do argparse e `parse_known_args()` ignora argumentos desconhecidos (`src/mcp_server.py:3086`).

## 2. Fatos levantados no código

- Entry point: `pyproject.toml` → `gitpr-mcp = "src.mcp_server:main"`; `main()` em `src/mcp_server.py:3025` usa `argparse` com `mode_group` mutuamente exclusivo (`--list`, `--install`, `--tool`, e um `--tool-args` separado).
- Registro de tools: `@mcp.tool(...)` + `@_offload` (FastMCP deriva o `inputSchema` da assinatura Python); `_TOOL_FUNCS` (`src/mcp_server.py:2534`) mapeia nome → `func.__wrapped__`; `_get_tool_registry()` (`:2556`) mescla catálogo + funções, mas **descartava `annotations`**; `_run_tool()` valida required lendo `entry["parameters"]` do catálogo (`:2691`).
- As 18 assinaturas usam apenas `str` e `bool` com defaults literais (ex.: `run_check(fail_on: str = "", base: str = "", no_ia: bool = True)`, `:1322`). Nenhum handler usa `Literal`/`Enum` — `enum` não é descobrível pela assinatura sem alterá-la.
- Conjuntos fechados identificados no catálogo/descrições: `context_type` (`diff`/`history`/`blame`), `provider` (`""`/`gemini`/`deepseek`/`ollama`, 5 tools), `fail_on` (`""`/`info`/`warning`/`error`).
- `--list` usa `_write_real_stdout` (`:2474`) e `json.dumps(..., indent=2, ensure_ascii=False)`; tool desconhecida no `--tool` devolve JSON de erro com `available_tools` + help legível anexado e exit 1.
- Docs: `docs/mcp-integration.{md,pt_br,pt_pt,es_es,fr_fr}.md`, `docs/mcp-annotations.*`, `docs/mcp-prompts.*`, `CLAUDE.md` §MCP Server. Testes: `tests/test_mcp_server.py` (`TestToolsCatalog`, `TestToolRegistry`, `TestRunTool`, `TestMainCli`), `tests/test_mcp_server_e2e.py` (`TestMcpToolCliMode`).

## 3. Decisões do grill

| Rodada | Pergunta | Decisão |
|--------|----------|---------|
| Q1 | Invocação | Flag nova `gitpr-mcp --describe <name>` no `mode_group` (ao lado de `--list`/`--install`/`--tool`); exige `NAME`; JSON puro no stdout |
| Q2 | Fonte do schema | `inspect.signature` do handler real (`_TOOL_FUNCS[name]`) dá `type`/`required`/`default`; descrição e `annotations` vêm do catálogo |
| Q3 | Formato do JSON | Entrada do catálogo (`name`, `description`, `parameters`, `annotations`) + `"example"` (linha `gitpr-mcp --tool ... --tool-args '...'` pronta) |
| Q4 | Escopo no `--list` | Mesmo builder enriquecido para `--list` (parâmetros ganham `default` e `enum`); `example` só no `--describe` |
| Q5 | Fonte do `enum` | Campo `"enum"` escrito à mão no catálogo para os conjuntos fechados (`context_type`, `provider`, `fail_on`); sem tocar assinaturas |
| Q6 | Divergência assinatura × catálogo | Assinatura é a verdade: parâmetro só na assinatura entra (descrição `""`); parâmetro só no catálogo é descartado |
| Q7 | Conteúdo do `example` | Todos os parâmetros: defaults preenchidos nos opcionais, placeholder `"..."` nos required; tool sem parâmetros → `gitpr-mcp --tool <name>` |
| Q8 | Help humano do `--tool` | `_print_tool_help()` intocado |
| Q9 | Verdade no `--tool` | Metadados derivados para todos: `--tool`, `--describe` e `--list` usam o mesmo objeto; a validação de required do `--tool` também segue a assinatura |

Convenções assumidas: tool desconhecida no `--describe` devolve só JSON `{"status":"error","message":"Unknown tool: '<name>'.","available_tools":[...]}` com exit 1 (sem anexar o help humano).

## 4. Implementação realizada

- `src/mcp_server.py`: `import inspect`; `_json_type_for()`; `_merge_signature_parameters()` chamado no fim de `_build_tools_catalog()` para cada tool; `enum` nos 7 parâmetros fechados do catálogo; `_get_tool_registry()` passa a incluir `annotations`; `_build_example()`, `_build_describe_payload()`, `_run_describe()`; `--describe NAME` no `mode_group` e roteamento em `main()`; docstring de uso atualizada.
- `langs/pt_br.json`: tradução da nova help string do `--describe`.
- `tests/test_mcp_server.py`: classe `TestDescribeTool` (11 testes: defaults/enum, example com defaults e placeholders, booleanos no example, tool sem parâmetros, tool desconhecida só JSON, enums de `provider`/`fail_on`, `--list` enriquecido sem `example`, param só no catálogo descartado, param só na assinatura incluído, drift-guard catálogo × assinatura) + 2 testes em `TestMainCli` (`--describe` não inicia o servidor; exclusão mútua com `--tool`).
- `tests/test_mcp_server_e2e.py`: `TestMcpDescribeCliMode` (JSON em `--describe generate_issue`; tool desconhecida exit 1 com stdout só JSON).
- Docs: `docs/mcp-integration.*` ×5 (seção "Inspect one tool's arguments (`--describe`)" + `--describe` na lista de modos não suportados por `gitpr --mcp`); `CLAUDE.md` §MCP Server.

## 5. Verificação

- `python -m src.mcp_server --describe generate_issue` → JSON com `default: "diff"` e `enum: ["diff","history","blame"]`, `example` com `{"context_type": "diff"}`.
- `--describe analyze_blame` → required com `"..."`; `--describe get_full_diff` → `parameters: {}` e `example` sem `--tool-args`; `--describe publish_pull_request` → `draft: false` no example; `--describe nope` → JSON de erro + exit 1.
- `--tool analyze_blame` continua acusando required ausente (agora derivado da assinatura).
- `python -m pytest tests/test_mcp_server.py tests/test_mcp_prompts.py -q` → 142 passed; `tests/test_mcp_server_e2e.py` → 8 passed.

## 6. Achados fora de escopo

- O catálogo continua sendo a fonte das descrições e dos `enum`; um `enum` novo precisa ser mantido à mão (ainda que o drift-guard cubra nomes/required/default).
- `gitpr --mcp` passa `sys.argv` ao parser do `mcp_server`, então na prática os flags funcionariam; a doc segue dizendo que o alias sempre inicia o servidor.
- Nada foi commitado (`git add`/`commit`/`push` não executados — regra do CLAUDE.md).
