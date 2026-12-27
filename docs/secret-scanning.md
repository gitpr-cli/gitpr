# 🔐 Built-in Secret Scanning

GitPR ships a set of security rules that run with **every** linter invocation — whether you triggered it yourself (`gitpr --linter`), through the pre-commit hook, through the PR flow or through CI — and need no `.gitpr.linter.yml` of your own. The rules live in the package (`src/security_ruleset.py`), not in a downloaded template, because a secret gate has to be identical on every machine and in every CI run: a project with zero custom rules still gets scanned.

---

## 1. How the Ruleset Enters the Engine

- `load_linter_rules(policy=None)` in `src/config.py` builds the catalogue in layers: project `.gitpr.linter.yml` rules, global linter plugins, the embedded security ruleset, Policy Pack rules, then the pack's severity overrides.
- The security ruleset is appended only while `GITPR_LINTER_SECURITY` is enabled; names listed in `GITPR_LINTER_SECURITY_DISABLED_RULES` (`;`-separated) are dropped before appending.
- The precedence ladder, lowest first: embedded ruleset, Policy Pack, repository `.gitpr.linter.yml`, global linter plugins. A pack or a project rule with the same `name` redefines the `sec-*` rule; `_merge_rule_layers()` keeps the position where the name first appeared, so one rule is never reported twice.
- The pack's severity overrides apply last, against the final catalogue.
- Both keys are seeded into `~/.gitpr/.env` by the first run and appear in the configuration screen under the `linter` category (`src/config_schema.py`).

---

## 2. The Seven Rules

| Rule | Level | Pattern |
| :--- | :--- | :--- |
| `sec-aws-access-key` | `error` | `(?<![A-Z0-9])(?:AKIA\|ASIA)[0-9A-Z]{16}` |
| `sec-github-token` | `error` | `gh[pousr]_[A-Za-z0-9]{36,}` or `github_pat_[A-Za-z0-9_]{82,}` |
| `sec-slack-token` | `error` | `xox[baprscd]-[A-Za-z0-9-]{10,}` |
| `sec-google-api-key` | `error` | `AIza[0-9A-Za-z\-_]{35}` |
| `sec-private-key-block` | `error` | `-----BEGIN [A-Z ]*PRIVATE KEY-----` |
| `sec-db-connection-string` | `warning` | `(mysql\|postgres\|postgresql\|mongodb(\+srv)?)://[^:\s]+:[^@\s]+@` |
| `sec-generic-credential-assignment` | `warning` | key names `password`, `senha`, `secret`, `api_key`/`api-key`, `token` assigned with `:` or `=` |

- **Why two levels:** `error` is reserved for the five patterns that are proof by themselves — a value only a credential looks like, plus the private-key header. The two formats that also appear legitimately in fixtures, docs and examples are `warning`: they report without blocking. A third level between the two would add a word without adding behaviour.
- **Every file is scanned:** all seven rules use `extensions: ["*"]`, which is how `.env`, `id_rsa`, `Dockerfile` and lockfiles are covered — the files secrets actually leak from. Without the extension key the suffix match would leave exactly those files out.
- **Line by line:** the engine strips each line and applies the regex to it, so a pattern can never span lines; `sec-private-key-block` matches only the header line, because the header is already definitive on its own and the base64 body is never read.

---

## 3. The Generic Credential Rule

`sec-generic-credential-assignment` is the only rule with guard rails built into the regex:

- **Key names:** `password`, `senha`, `secret`, `api_key` (also `api-key`/`apikey`) and `token`, case-insensitive through a group-scoped `(?i:…)`; the negative lookbehind `(?<![a-zA-Z0-9])` gives the key a left boundary, so `mytoken` is ignored while `db_password`, `user_token` and `api-key` are still inspected.
- **Assignment:** `:` or `=`, optional spaces, then either a quoted value of at least 6 characters (single or double quotes) or an unquoted value of at least 6 non-space characters up to `#`, `;` or `,`.
- **Placeholder filter:** values matching `changeme`, `xxx+`, `your_key_here`/`your_password_here`/`your_secret_here`/`your_token_here`, `placeholder`, `example`/`examples`, `dummy`, `sample` or `sua_senha` never alert.
- **Runtime filter (unquoted only):** `true`, `false`, `null`, `none` and values starting with `$`, `process.`, `os.` or `env(` are skipped, so `password = os.getenv("PASSWORD")` raises nothing.

---

## 4. What an Alert Contains (and Never Contains)

- **No value is echoed:** no rule message interpolates the matched value — the engine only substitutes `{file_name}` and `{line_number}`, so an alert names the category and the location. The message reaches the terminal, the Markdown report and, in the PR flow, the pull request body; echoing the secret would copy it into all of them.
- **The invariant is tested:** `tests/test_security_ruleset.py` (77 tests) covers the seven rules, their placeholder and runtime filters, the translations of every message, and holds the no-echo invariant.

---

## 5. Turning It Off

```bash
# Turn the whole ruleset off
GITPR_LINTER_SECURITY=false

# Or drop individual rules by name, separated by semicolons
GITPR_LINTER_SECURITY_DISABLED_RULES=sec-db-connection-string;sec-slack-token
```

- **Fail-open switch:** the ruleset is on by default and only a recognised negative value (`false`, `0`, `no`, `off`, `n`) turns it off — an empty or unrecognised value keeps it running, so a typo cannot silently disable the scan.
- **Seeded and editable:** both keys are registered in `src/config_schema.py` under the `linter` category and seeded into `~/.gitpr/.env` by the first run, so the opt-out is a one-line edit and is visible in the configuration screen.
- **Test suite:** `tests/conftest.py` pins `GITPR_LINTER_SECURITY=false` so three suites keep seeing an empty rule list — the ruleset itself is exercised by its own test file.

---

## 6. Decisions and Coverage History

- **[ADR-0008](adr/0008-secret-ruleset-location-and-severity.md)** — the security ruleset is embedded in the package and uses only the engine's `error`/`warning` levels.
- **[ADR-0017](adr/0017-secret-ruleset-coverage-extension.md)** — extended coverage: unquoted assignments, `ASIA…`, `github_pat_…`, `xoxc-`/`xoxd-`, the left boundary on the key name and the placeholder/runtime filters.
- **[glossary-gitpr-secret-scanning.md](plans/glossary-gitpr-secret-scanning.md)** — canonical vocabulary for the secret scanning feature.
- **Module docstring:** `src/security_ruleset.py` cites ADR-0008 and documents the schema keys, the two levels and the escape hatches.

---

## 7. Related Documentation

- [linter-regras-customizadas.md](linter-regras-customizadas.md) — the linter rule catalogue and its section 7 on built-in secret scanning.
- [sast-bridges.md](sast-bridges.md) — external SAST tools; Gitleaks confirms regex alerts on the same file and line.
- [check-ci.md](check-ci.md) — the CI kit and how the linter runs in pipelines.
- [git-hooks-locais.md](git-hooks-locais.md) — the pre-commit hook that blocks the five `error` rules.
- [ARCHITECTURE.md](ARCHITECTURE.md) — module map and design overview.
