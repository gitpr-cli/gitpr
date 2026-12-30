## Completion Report — `gitpr-mcp --describe <tool>` JSON argument lookup

### What was done
- Added the `gitpr-mcp --describe <name>` flag (mutually exclusive with `--list`/`--install`/`--tool`) that prints one tool's arguments as a single JSON object: `name`, `description`, `parameters` (`type`, `required`, `description`, plus `default` and `enum` when known), `annotations`, and a ready-to-run `example` (`gitpr-mcp --tool <name> --tool-args '{...}'`; tools without parameters keep the short form without `--tool-args`). Unknown tool prints only `{"status": "error", "message": ..., "available_tools": [...]}` and exits 1.
- Made the handler signature the single source of truth for `type`/`required`/`default`: `_merge_signature_parameters()` rebuilds each tool's `parameters` inside `_build_tools_catalog()` using `inspect.signature(_TOOL_FUNCS[name])`, taking `description`/`enum` from the hand-written catalog. Params only in the catalog are dropped; params only in the signature enter with an empty description. `--list`, `--describe` and the `--tool` required-argument validation now all read the same enriched metadata.
- Added hand-written `enum` metadata for the closed sets: `context_type` (`diff`/`history`/`blame`), `provider` (`""`/`gemini`/`deepseek`/`ollama`, 5 tools), `fail_on` (`""`/`info`/`warning`/`error`). No handler signatures changed.
- `_get_tool_registry()` now carries `annotations`; added `_json_type_for()`, `_build_example()`, `_build_describe_payload()`, `_run_describe()`; updated the module usage docstring.
- Did not touch `_print_tool_help()` (the human `--tool` help), per decision Q8.
- Translated the new `--describe` help string in `langs/pt_br.json`; documented `--describe` in `docs/mcp-integration.*` (5 languages) and `CLAUDE.md` §MCP Server.
- Created the grill artifacts (survey facts, plan facts, plan) and this report. No `git add`, `git commit` or `git push`.

### Changed files
| File | Change type | Description |
|------|-------------|-------------|
| src/mcp_server.py | feat | `--describe NAME`, signature-derived `parameters` merge, catalog `enum`s, `annotations` in the registry, example/payload/describe helpers |
| langs/pt_br.json | feat | PT-BR translation of the `--describe` help string |
| tests/test_mcp_server.py | test | `TestDescribeTool` (11 tests incl. drift guard) + 2 `TestMainCli` cases for `--describe` |
| tests/test_mcp_server_e2e.py | test | `TestMcpDescribeCliMode` (2 subprocess tests) |
| docs/mcp-integration.md (+ .pt_br/.pt_pt/.es_es/.fr_fr) | docs | New "Inspect one tool's arguments (`--describe`)" section; `--describe` added to the `gitpr --mcp` unsupported-modes list |
| CLAUDE.md | docs | §MCP Server mentions `gitpr-mcp --describe <name>` and the signature-as-truth rule |
| docs/survey/20261230_mcp_describe_command_surveyfacts.md | docs | Grill survey and facts |
| docs/plans/develop_natan/20261230_mcp_describe_command_plansfacts.md | docs | Grill plan facts |
| docs/claude-code/plans/develop_natan/2026-12-30_develop_natan_mcp_describe_command.md | docs | Implementation plan |
| docs/claude-code/reports/develop_natan/2026-12-30_mcp_describe_command.md | docs | This report |

### Impact
- **Functionality:** New `gitpr-mcp --describe <name>` command. `gitpr-mcp --list` parameter entries gain `default` and `enum` keys (additive; existing keys unchanged). `--tool` required-argument validation now derives from the Python signature instead of the hand-written catalog — for the 18 current tools both agree (covered by a drift-guard test).
- **Performance:** Negligible — `inspect.signature` runs once per tool when the catalog is built (only in `--list`/`--describe`/`--tool` CLI modes).
- **Compatibility:** Backward compatible. `--list` tool entries keep their shape other than the additive `default`/`enum` keys; `example` appears only in `--describe`. The literal `gitpr-mcp --tool -h generate_issue` syntax requested initially is not supported (`-h` is argparse's help); use `gitpr-mcp --describe generate_issue` instead.

### Verification
- `python -m src.mcp_server --describe generate_issue` → JSON with `default: "diff"`, `enum: ["diff","history","blame"]`, example `'{"context_type": "diff"}'`.
- `--describe analyze_blame` → placeholders `"..."`; `--describe get_full_diff` → `parameters: {}`, no `--tool-args`; `--describe publish_pull_request` → `"draft": false` in the example; `--describe nope` → JSON error + exit 1.
- `python -m src.mcp_server --tool analyze_blame` → still reports the missing required arguments.
- `pytest tests/test_mcp_server.py tests/test_mcp_prompts.py -q` → 142 passed; `tests/test_mcp_server_e2e.py` → 8 passed; `tests/unit/test_docs_translation_parity.py` → 3 passed.

### Next steps (if applicable)
- Review and commit the working-tree changes (tests + docs + translation + artifacts); nothing is staged.
- The catalog stays the manual home of `description`/`enum`; a new closed set needs an `enum` added by hand.
