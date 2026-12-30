# Plano — `gitpr-mcp --describe <tool>`

- **Data:** 2026-12-30
- **Branch:** `develop_natan`
- **Tarefa:** `mcp_describe_command`
- **Origem:** `/grill-with-docs`

## Contexto

`gitpr-mcp --list` já imprime um JSON com as 18 tools e seus `parameters` (`type`/`required`/`description`), mas não existe consulta JSON de **uma** tool isolada; `gitpr-mcp --tool` sem nome só imprime help legível; e `gitpr-mcp --tool -h generate_issue` não funciona (`-h` é o help do argparse e `parse_known_args` ignora o resto). O pedido é um comando que devolva, em JSON, os argumentos que uma tool recebe.

Há duas verdades no código: o FastMCP deriva o `inputSchema` da assinatura Python (é o que o servidor anuncia e o que `--tool` invoca), enquanto `_build_tools_catalog()` (`src/mcp_server.py:1994`) é um catálogo escrito à mão, sem defaults, do qual dependem `--list` e a validação de required do `--tool` (`src/mcp_server.py:2691`).

### Decisões fechadas (grill)

| # | Decisão |
|---|---------|
| Q1 | Flag nova `--describe <name>` no `mode_group`; exige `NAME`; JSON puro no stdout. |
| Q2 | Assinatura do handler real dá tipo/required/default; descrição e `annotations` vêm do catálogo. |
| Q3 | Payload = entrada do catálogo (`name`, `description`, `parameters`, `annotations`) + `"example"`. |
| Q4 | `--list` usa o mesmo builder enriquecido (`default` e `enum`); `example` só no `--describe`. |
| Q5 | `enum` escrito à mão no catálogo: `context_type`, `provider` (5 tools), `fail_on`. |
| Q6 | Assinatura é a verdade; parâmetro só no catálogo é descartado. |
| Q7 | `example` com todos os parâmetros: defaults preenchidos, placeholder `"..."` nos required; tool sem parâmetros → `gitpr-mcp --tool <name>`. |
| Q8 | `_print_tool_help()` intocado. |
| Q9 | Metadados derivados para todos; `--tool`, `--describe` e `--list` usam o mesmo objeto. |

Convenção: tool desconhecida no `--describe` devolve só JSON de erro + `available_tools`, exit 1.

## Mudanças

### 1. `src/mcp_server.py`

- `_json_type_for()`, `_merge_signature_parameters()` aplicado no fim de `_build_tools_catalog()` (assinatura manda; catálogo contribui `description`/`enum`).
- `enum` novo nos parâmetros fechados do catálogo.
- `_get_tool_registry()` inclui `annotations`.
- `_build_example()`, `_build_describe_payload()`, `_run_describe()`; `--describe NAME` no `mode_group` e roteamento em `main()`; help string via `__()`.
- `langs/pt_br.json`: tradução da nova help string.

### 2. Testes

- `tests/test_mcp_server.py`: `TestDescribeTool` (payload de `generate_issue`, placeholders de `analyze_blame`, `draft: false` em `publish_pull_request`, `get_full_diff` sem `--tool-args`, tool desconhecida, enums, `--list` enriquecido, descarte de param só do catálogo, inclusão de param só da assinatura, drift-guard catálogo × assinatura) + casos de `main()` com `--describe`.
- `tests/test_mcp_server_e2e.py`: `TestMcpDescribeCliMode` (sucesso e tool desconhecida).

### 3. Documentação

- `docs/mcp-integration.*` ×5: seção `--describe` com exemplo de saída; `--describe` na lista de modos não suportados por `gitpr --mcp`.
- `CLAUDE.md` §MCP Server e docstring de uso do `src/mcp_server.py`.

## Verificação

```bash
python -m src.mcp_server --describe generate_issue
python -m src.mcp_server --describe analyze_blame
python -m src.mcp_server --describe get_full_diff
python -m src.mcp_server --describe nope
python -m src.mcp_server --list
python -m src.mcp_server --tool analyze_blame
python -m pytest tests/test_mcp_server.py tests/test_mcp_prompts.py tests/test_mcp_server_e2e.py -q
```
