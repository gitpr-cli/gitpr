# Plano — `gitpr-mcp --describe <tool>`

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Tarefa:** `mcp_describe_command`
- **Origem:** `/grill-with-docs` — "Preciso de um comando no gitpr-mcp que retorne os argumentos que posso utilizar com cada comando ... Ja existe algum assim?"

## Contexto

`gitpr-mcp --list` já imprime JSON com as 18 tools e `parameters` (`type`/`required`/`description`), mas não existe consulta JSON de uma tool isolada; `--tool` sem nome só imprime help legível; `gitpr-mcp --tool -h generate_issue` não funciona (`-h` é o help do argparse e `parse_known_args` ignora o resto). Há duas verdades: FastMCP deriva o `inputSchema` da assinatura Python (o que o servidor anuncia e o `--tool` invoca) e `_build_tools_catalog()` é um catálogo manual sem defaults, do qual dependem `--list` e a validação de required do `--tool`.

## Decisões do grill (2026-12-30)

- **Q1 — Invocação:** flag nova `--describe <name>` no `mode_group`; exige `NAME`; JSON puro no stdout.
- **Q2 — Fonte:** assinatura do handler real (`inspect.signature` sobre `_TOOL_FUNCS[name]`) dá tipo/required/default; descrição e `annotations` vêm do catálogo.
- **Q3 — Payload:** entrada do catálogo (`name`, `description`, `parameters`, `annotations`) + `"example"` (linha `gitpr-mcp --tool ... --tool-args '...'`).
- **Q4 — `--list`:** mesmo builder enriquecido — parâmetros ganham `default` e `enum`; `example` só no `--describe`.
- **Q5 — `enum`:** escrito à mão no catálogo (`context_type`, `provider` ×5, `fail_on`); sem tocar assinaturas.
- **Q6 — Divergência:** assinatura é a verdade; parâmetro só no catálogo é descartado; parâmetro só na assinatura entra com descrição `""`.
- **Q7 — `example`:** todos os parâmetros — defaults preenchidos, placeholder `"..."` nos required; tool sem parâmetros → `gitpr-mcp --tool <name>`.
- **Q8 — Help humano:** `_print_tool_help()` intocado.
- **Q9 — Verdade no `--tool`:** metadados derivados para todos; `--tool`, `--describe` e `--list` usam o mesmo objeto e a validação de required do `--tool` também segue a assinatura.

Convenção: tool desconhecida no `--describe` devolve só JSON `{"status":"error","message":"Unknown tool: '<name>'.","available_tools":[...]}` com exit 1.

## Mudanças executadas

1. `src/mcp_server.py`
   - `import inspect`; `_json_type_for(annotation)` (`str`→string, `bool`→boolean, `int`→integer, `float`→number, `list`→array, fallback string).
   - `_merge_signature_parameters(tool)`: reconstrói `parameters` pela assinatura; copia `description` e `enum` do catálogo por nome; `required = sem default`; `default` do default literal; descarta param só no catálogo.
   - `_build_tools_catalog()`: monta `catalog` e aplica `_merge_signature_parameters()` em cada tool antes de retornar.
   - `enum` novo em `context_type`, `provider` (5 tools) e `fail_on`.
   - `_get_tool_registry()` passa a incluir `annotations`.
   - `_build_example()`, `_build_describe_payload()`, `_run_describe()` (JSON indentado em `_write_real_stdout`; erro só JSON + exit 1).
   - `main()`: `--describe NAME` no `mode_group`, roteado para `sys.exit(_run_describe(...))`.
   - Docstring de uso com `gitpr-mcp --describe generate_issue`.
2. `langs/pt_br.json`: chave da help string do `--describe`.
3. `tests/test_mcp_server.py`: `TestDescribeTool` (11 testes) + `test_main_describe` e `test_main_mutually_exclusive_describe_and_tool` em `TestMainCli`.
4. `tests/test_mcp_server_e2e.py`: `TestMcpDescribeCliMode` (2 testes de subprocesso).
5. `docs/mcp-integration.*` ×5: seção `--describe` e menção na lista de modos não suportados por `gitpr --mcp`; `CLAUDE.md` §MCP Server.
6. Artefatos: este `plansfacts`, o `surveyfacts`, o plano em `docs/claude-code/plans/` e o relatório de conclusão em `docs/claude-code/reports/`.

## Verificação

```bash
python -m src.mcp_server --describe generate_issue
python -m src.mcp_server --describe analyze_blame
python -m src.mcp_server --describe get_full_diff
python -m src.mcp_server --describe nope          # exit 1, JSON puro
python -m src.mcp_server --list                   # parâmetros com default/enum
python -m src.mcp_server --tool analyze_blame     # required ausente continua acusado
python -m pytest tests/test_mcp_server.py tests/test_mcp_prompts.py tests/test_mcp_server_e2e.py -q
```

Resultado: 142 passed (server + prompts) e 8 passed (e2e).
