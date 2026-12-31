# 🚀 Sugestão de Pull Request

**Mensagem de Commit Recomendada:**
```text
feat(mcp): add --describe CLI mode to inspect one tool
```

---

## 🎯 Summary

Adds a `--describe <tool>` CLI mode to `gitpr-mcp` that prints a single tool's arguments (type, required, default, enum, description) plus a ready-to-run `--tool` example as pure JSON. This lets users and automated agents discover exactly how to invoke a tool without booting the MCP server or scrolling through the whole `--list` catalog.

To guarantee the new command cannot drift from reality, the tool catalog's `parameters` are now rebuilt from each handler's Python signature at load time. The signature becomes the single source of truth for `type`, `required`, and `default`; the hand-written catalog keeps contributing `description` and `enum`. `--list`, `--tool`, and `--describe` therefore all agree on what a tool actually accepts.

## 🛠️ Technical Changes

- Add `--describe NAME` argument to the mutually exclusive CLI mode group in `main()`, exiting with `_run_describe()` (0 on success, 1 for unknown tools).
- Add `_json_type_for()` to map Python annotations to JSON-schema types (`boolean`, `integer`, `number`, `array`, `string`).
- Add `_merge_signature_parameters()` to rebuild each tool's `parameters` from `inspect.signature()`; drops catalog-only params and includes signature-only params with empty descriptions.
- Call `_merge_signature_parameters()` inside `_build_tools_catalog()` so `--list`, `--tool`, and `--describe` share one source of truth.
- Add `_build_example()` to generate a `gitpr-mcp --tool ... --tool-args '...'` line, filling defaults for optional params and placeholders for required ones; short form when a tool has no parameters.
- Add `_build_describe_payload()` and `_run_describe()`, returning `{name, description, parameters, annotations, example}` or a JSON error listing `available_tools`.
- Expose `annotations` in `_get_tool_registry()` so the describe payload can surface them.
- Add `enum` values for closed-set parameters: `provider` (`"", gemini, deepseek, ollama`), `context_type` (`diff, history, blame`), and `fail_on` (`"", info, warning, error`).
- Add the English/`pt_br` translation string for the new `--describe` help text.
- Add unit and E2E tests covering defaults/enums, required-param placeholders, boolean defaults, parameterless tools, unknown tools, mutual exclusion with `--tool`, and a drift guard asserting the catalog matches handler signatures.

## ⚠️ Impact/Warnings

- **Behavior change in `--list` output:** tool `parameters` are now derived from handler signatures. Parameters that existed only in the hand-written catalog are silently dropped, and signature-only parameters now appear (with empty descriptions). Any consumer relying on the previous `--list` shape should be reviewed.
- **New enums in existing output:** `provider`, `context_type`, and `fail_on` now carry an `enum` field in `--list` and `--describe`; additive but changes payload shape.
- No database, environment variable, or dependency changes.

close #363

---

[![GitPR](https://devtools.natanfiuza.dev.br/api/badges/static/GitPR/no_issues.svg?color=brightgreen&logo=gitpr)](https://gitpr.natanfiuza.dev.br/)