# 🛡️ Bridges SAST — Semgrep, Gitleaks e Bandit

O GitPR pode chamar três ferramentas de segurança externas como bridges SAST: Semgrep (análise estática multilingua), Gitleaks (deteção de segredos) e Bandit (segurança em Python). São opt-in — nenhuma corre até ser ativada na configuração — e cada uma executa o binário já instalado na máquina, encontrado no `PATH`. As bridges vivem em `src/infrastructure/linter/external/` sobre a classe base `ExternalLinterBridge`. Os achados voltam como registos `NormalizedFinding` e são fundidos com os alertas de regex do motor de linter depois da deduplicação.

---

## 1. A Classe Base das Bridges

- **Contrato do resultado:** `ExternalLinterResult` transporta `tool_name`, `available`, `findings` (uma lista de `NormalizedFinding`), `raw_output`, `exit_code` e `warnings`.
- **Descoberta sem execução:** `is_available()` e `resolve_binary_path()` passam por `shutil.which(binary_name)` — testar a presença nunca executa a ferramenta.
- **Execução reforçada:** `_execute_subprocess(argv, cwd=None, timeout=60)` corre uma lista de argumentos com `shell=False`, `stdin=subprocess.DEVNULL`, `capture_output=True`, `text=True`, `encoding="utf-8"`, `errors="replace"` e um `timeout` estrito; devolve `(stdout, stderr, returncode, error)` e transforma um timeout ou um binário em falta numa string de `error` em vez de exceção.
- **Dois métodos por bridge:** toda bridge concreta implementa `run(target_files, repo_path=".", diff_only=True, timeout=60)` e `parse_output(raw_output, repo_path=".")`; `parse_output` engole `json.JSONDecodeError` e devolve os achados já interpretados.

---

## 2. As Três Bridges

| Bridge | Binário | Timeout padrão | Ficheiros-alvo | Source / categoria |
| :--- | :--- | :--- | :--- | :--- |
| `SemgrepBridge` | `semgrep` | 60 s | ficheiros existentes em `target_files` | `semgrep` / `security/sast` |
| `GitleaksBridge` | `gitleaks` | 30 s | um ficheiro por invocação | `gitleaks` / `security/secret` |
| `BanditBridge` | `bandit` | 45 s | só ficheiros `.py` existentes | `bandit` / `security/python` |

- **Semgrep:** `semgrep --config auto --json --timeout <timeout> <files>` a correr em `repo_path` com timeout do subprocesso de `timeout + 15` segundos; a severidade mapeia `ERROR`/`CRITICAL`/`BLOCKER` para `error`, `WARNING`/`WARN` para `warning`, o resto para `info`; o `rule_id` é o `check_id` do Semgrep.
- **Gitleaks:** `gitleaks detect --source <file> --no-git --report-format json --report-path <tmp> --exit-code 0`, uma invocação por ficheiro dentro de um `tempfile.TemporaryDirectory`; `--no-git --source <file>` mantém a varredura no ficheiro-alvo em vez do histórico git. Todo achado é `error`; a mensagem é `"<descrição> [<valor mascarado>]"`, onde `mask_secret_value()` devolve `[MASKED]` para segredo vazio, `****` para até 4 caracteres, e os 4 primeiros caracteres mais até 12 `*` no resto.
- **Bandit:** `bandit -f json <py_files>`; severidade `HIGH` com confiança `HIGH` vira `error`, `HIGH`/`MEDIUM` vira `warning`, o resto `info`; a mensagem é `"{message} (confidence: {confidence})"`.

---

## 3. Configuração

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

- **Padrões:** as três ferramentas vêm desligadas (`enabled: False`); os timeouts padrão são 60 s (Semgrep), 30 s (Gitleaks) e 45 s (Bandit), e o Bandit também declara `only_if_python_detected: True`.
- **Ficheiro do projeto:** `load_sast_config()` lê o bloco `sast` do `.gitpr.linter.yml`, com `linter.external` como fallback; o dict de cada ferramenta é fundido sobre os padrões.
- **Ambiente:** `GITPR_SAST_SEMGREP_ENABLED`, `GITPR_SAST_GITLEAKS_ENABLED` e `GITPR_SAST_BANDIT_ENABLED` só são verdadeiros para `true`, `1`, `yes` ou `y`; `GITPR_SAST_<TOOL>_TIMEOUT` aceita um inteiro positivo. As três chaves `_ENABLED` estão registadas em `src/config_schema.py` com padrão `false`.

---

## 4. Quando as Bridges Correm (e Quando Não Correm)

- **Despacho:** `_run_sast_bridges()` em `src/linter_engine.py` itera sobre `semgrep`, `gitleaks` e `bandit`; ferramenta desligada é saltada, e ferramenta ligada cujo binário não está no `PATH` acrescenta o aviso `⚠️ SAST tool '{tool}' is enabled in config but was not found in PATH.` e continua.
- **Modo diff:** os alvos são os ficheiros modificados no diff, com `allowed_lines_by_file` a guardar os números de linha adicionados (`+`) por caminho normalizado; um achado cujo `line_start` está fora dessas linhas é descartado, e os avisos das bridges são anexados aos avisos do linter.
- **Modo ficheiro inteiro (`--input`):** o único ficheiro é varrido com `diff_only=False` e sem filtro de linhas.
- **Corre por padrão:** `gitpr --linter`, os fluxos de revisão locais (`-r`, `-f`, `-i`) e o fluxo de auto-commit chamam `parse_diff_and_lint()` com `skip_external=False`; o `gitpr check` chega ao mesmo motor por `collect_linter_findings()` → `lint_findings()`.
- **Saltadas:** `skip_external=True` desliga as bridges (e os linters externos). A revisão de PR remoto (`src/review/remote_pr.py`), o comando `risk` (`src/main.py`) e a contagem do badge (`src/branding/badge_data.py`) passam isso — uma bridge executa um binário contra ficheiros em disco e só consegue falar da árvore de trabalho.

---

## 5. Normalizar e Fundir Findings

- **Formato da mensagem:** `format_finding_message()` renderiza `🚨 [<Source><:rule_id>] <message> (<file_path>, Line <line_start>)`, com o rótulo da origem capitalizado e o sufixo `:rule_id` só quando o achado tem id de regra.
- **Deduplicação:** `deduplicate_secret_findings(regex_alerts, sast_findings)` indexa os alertas de regex por `(file_path, line)` — caminho em minúsculas com barras normais — lido do padrão `in <file> (Line N)`; quando um achado do Gitleaks cai no mesmo ficheiro e linha de um alerta de regex, o alerta de regex é removido e o achado é reescrito com source `gitleaks+regex` e o sufixo `(Confirmed by Gitleaks + Static Regex)`.
- **Identidade no baseline:** `snippet_hash` e `rule_version` viajam com o achado fundido, por isso a confirmação por uma segunda ferramenta não muda a identidade dele no baseline.
- **Findings estruturados:** quando o chamador passa `findings_out`, os achados fundidos são anexados a ele como registos `NormalizedFinding` e o achado de regex por trás de um alerta fundido é removido, mantendo uma entrada por alerta.

---

## 6. Documentação Relacionada

- [secret-scanning.pt_pt.md](secret-scanning.pt_pt.md) — o ruleset de regex embutido que o Gitleaks confirma.
- [linter-regras-customizadas.pt_pt.md](linter-regras-customizadas.pt_pt.md) — as regras do linter, relatórios e linters externos.
- [check-ci.pt_pt.md](check-ci.pt_pt.md) — o kit de CI que corre o pipeline do linter.
- [baseline-suppressions.pt_pt.md](baseline-suppressions.pt_pt.md) — como os achados são fingerprintados e suprimidos no baseline.
- [ARCHITECTURE.pt_pt.md](ARCHITECTURE.pt_pt.md) — mapa de módulos e visão geral do design.
