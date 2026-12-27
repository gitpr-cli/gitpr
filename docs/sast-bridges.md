# 🛡️ SAST Bridges — Semgrep, Gitleaks and Bandit

GitPR can call three external security tools as SAST bridges: Semgrep (multi-language static analysis), Gitleaks (secret detection) and Bandit (Python security). They are opt-in — none runs until enabled in configuration — and each runs the binary already installed on the machine, found in `PATH`. The bridges live in `src/infrastructure/linter/external/` over the base class `ExternalLinterBridge`. Findings come back as `NormalizedFinding` records and are merged with the regex alerts of the linter engine after deduplication.

---

## 1. The Bridge Base

- **Result contract:** `ExternalLinterResult` carries `tool_name`, `available`, `findings` (a list of `NormalizedFinding`), `raw_output`, `exit_code` and `warnings`.
- **Discovery without execution:** `is_available()` and `resolve_binary_path()` both go through `shutil.which(binary_name)` — probing never runs the tool.
- **Hardened execution:** `_execute_subprocess(argv, cwd=None, timeout=60)` runs a list of arguments with `shell=False`, `stdin=subprocess.DEVNULL`, `capture_output=True`, `text=True`, `encoding="utf-8"`, `errors="replace"` and a strict `timeout`; it returns `(stdout, stderr, returncode, error)` and turns a timeout or a missing binary into an `error` string instead of an exception.
- **Two methods per bridge:** every concrete bridge implements `run(target_files, repo_path=".", diff_only=True, timeout=60)` and `parse_output(raw_output, repo_path=".")`; `parse_output` swallows `json.JSONDecodeError` and returns the findings parsed so far.

---

## 2. The Three Bridges

| Bridge | Binary | Default timeout | Target files | Source / category |
| :--- | :--- | :--- | :--- | :--- |
| `SemgrepBridge` | `semgrep` | 60 s | existing files in `target_files` | `semgrep` / `security/sast` |
| `GitleaksBridge` | `gitleaks` | 30 s | one file per invocation | `gitleaks` / `security/secret` |
| `BanditBridge` | `bandit` | 45 s | existing `.py` files only | `bandit` / `security/python` |

- **Semgrep:** `semgrep --config auto --json --timeout <timeout> <files>` run in `repo_path` with a subprocess timeout of `timeout + 15` seconds; the severity maps `ERROR`/`CRITICAL`/`BLOCKER` to `error`, `WARNING`/`WARN` to `warning`, anything else to `info`; `rule_id` is the Semgrep `check_id`.
- **Gitleaks:** `gitleaks detect --source <file> --no-git --report-format json --report-path <tmp> --exit-code 0`, one invocation per file inside a `tempfile.TemporaryDirectory`; `--no-git --source <file>` keeps the scan to the target file instead of the git history. Every finding is `error`; the message is `"<description> [<masked value>]"`, where `mask_secret_value()` returns `[MASKED]` for an empty secret, `****` for up to 4 characters, and the first 4 characters plus up to 12 `*` otherwise.
- **Bandit:** `bandit -f json <py_files>`; `HIGH` severity with `HIGH` confidence becomes `error`, `HIGH`/`MEDIUM` becomes `warning`, anything else `info`; the message is `"{message} (confidence: {confidence})"`.

---

## 3. Configuration

```yaml
sast:
  semgrep:
    enabled: true
    timeout_seconds: 60
  gitleaks:
    enabled: true
    timeout_seconds: 30
  bandit:
    enabled: true
    timeout_seconds: 45
```

- **Defaults:** all three tools are disabled (`enabled: False`); the default timeouts are 60 s (Semgrep), 30 s (Gitleaks) and 45 s (Bandit), and Bandit also declares `only_if_python_detected: True`.
- **Project file:** `load_sast_config()` reads the `sast` block of `.gitpr.linter.yml`, falling back to `linter.external`; each tool's dict is merged over the defaults.
- **Environment:** `GITPR_SAST_SEMGREP_ENABLED`, `GITPR_SAST_GITLEAKS_ENABLED` and `GITPR_SAST_BANDIT_ENABLED` are truthy only for `true`, `1`, `yes` or `y`; `GITPR_SAST_<TOOL>_TIMEOUT` accepts a positive integer. The three `_ENABLED` keys are registered in `src/config_schema.py` with default `false`.

---

## 4. When the Bridges Run (and When They Do Not)

- **Dispatch:** `_run_sast_bridges()` in `src/linter_engine.py` iterates over `semgrep`, `gitleaks` and `bandit`; a disabled tool is skipped, and an enabled tool whose binary is missing from `PATH` adds the warning `⚠️ SAST tool '{tool}' is enabled in config but was not found in PATH.` and continues.
- **Diff mode:** the targets are the files modified in the diff, with `allowed_lines_by_file` holding the added (`+`) line numbers per normalised path; a finding whose `line_start` is outside those lines is dropped, and bridge warnings are appended to the linter warnings.
- **Full-file mode (`--input`):** the single file is scanned with `diff_only=False` and no line filter.
- **Runs by default:** `gitpr --linter`, the local review flows (`-r`, `-f`, `-i`) and the auto-commit flow call `parse_diff_and_lint()` with `skip_external=False`; `gitpr check` reaches the same engine through `collect_linter_findings()` → `lint_findings()`.
- **Skipped:** `skip_external=True` disables the bridges (and the external linters). The remote PR review (`src/review/remote_pr.py`), the `risk` command (`src/main.py`) and the badge counts (`src/branding/badge_data.py`) pass it — a bridge runs a binary against files on disk and can only speak about the working tree.

---

## 5. Normalizing and Merging Findings

- **Message format:** `format_finding_message()` renders `🚨 [<Source><:rule_id>] <message> (<file_path>, Line <line_start>)`, with the source label capitalised and the `:rule_id` suffix only when the finding has a rule id.
- **Deduplication:** `deduplicate_secret_findings(regex_alerts, sast_findings)` indexes the regex alerts by `(file_path, line)` — path lower-cased with forward slashes — read from the `in <file> (Line N)` pattern; when a Gitleaks finding lands on the same file and line as a regex alert, the regex alert is removed and the finding is rewritten with source `gitleaks+regex` and the suffix `(Confirmed by Gitleaks + Static Regex)`.
- **Baseline identity:** `snippet_hash` and `rule_version` travel with the merged finding, so confirmation by a second tool does not change its identity in the baseline.
- **Structured findings:** when the caller passes `findings_out`, the merged findings are appended to it as `NormalizedFinding` records and the regex finding behind a merged alert is dropped, keeping one entry per alert.

---

## 6. Related Documentation

- [secret-scanning.md](secret-scanning.md) — the embedded regex ruleset that Gitleaks confirms.
- [linter-regras-customizadas.md](linter-regras-customizadas.md) — the linter rules, reports and external linters.
- [check-ci.md](check-ci.md) — the CI kit that runs the linter pipeline.
- [baseline-suppressions.md](baseline-suppressions.md) — how findings are fingerprinted and suppressed in the baseline.
- [ARCHITECTURE.md](ARCHITECTURE.md) — module map and design overview.
