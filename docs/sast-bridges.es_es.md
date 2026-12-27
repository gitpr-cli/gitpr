# 🛡️ Bridges SAST — Semgrep, Gitleaks y Bandit

GitPR puede llamar a tres herramientas de seguridad externas como bridges SAST: Semgrep (análisis estático multilenguaje), Gitleaks (detección de secretos) y Bandit (seguridad en Python). Son opt-in — ninguna corre hasta activarse en la configuración — y cada una ejecuta el binario ya instalado en la máquina, encontrado en el `PATH`. Los bridges viven en `src/infrastructure/linter/external/` sobre la clase base `ExternalLinterBridge`. Los hallazgos vuelven como registros `NormalizedFinding` y se fusionan con los alertas de regex del motor de linter tras la deduplicación.

---

## 1. La Clase Base de los Bridges

- **Contrato del resultado:** `ExternalLinterResult` lleva `tool_name`, `available`, `findings` (una lista de `NormalizedFinding`), `raw_output`, `exit_code` y `warnings`.
- **Descubrimiento sin ejecución:** `is_available()` y `resolve_binary_path()` pasan por `shutil.which(binary_name)` — probar la presencia nunca ejecuta la herramienta.
- **Ejecución reforzada:** `_execute_subprocess(argv, cwd=None, timeout=60)` ejecuta una lista de argumentos con `shell=False`, `stdin=subprocess.DEVNULL`, `capture_output=True`, `text=True`, `encoding="utf-8"`, `errors="replace"` y un `timeout` estricto; devuelve `(stdout, stderr, returncode, error)` y convierte un timeout o un binario ausente en una cadena de `error` en vez de una excepción.
- **Dos métodos por bridge:** cada bridge concreta implementa `run(target_files, repo_path=".", diff_only=True, timeout=60)` y `parse_output(raw_output, repo_path=".")`; `parse_output` se traga `json.JSONDecodeError` y devuelve los hallazgos ya interpretados.

---

## 2. Los Tres Bridges

| Bridge | Binario | Timeout por defecto | Archivos objetivo | Source / categoría |
| :--- | :--- | :--- | :--- | :--- |
| `SemgrepBridge` | `semgrep` | 60 s | archivos existentes en `target_files` | `semgrep` / `security/sast` |
| `GitleaksBridge` | `gitleaks` | 30 s | un archivo por invocación | `gitleaks` / `security/secret` |
| `BanditBridge` | `bandit` | 45 s | solo archivos `.py` existentes | `bandit` / `security/python` |

- **Semgrep:** `semgrep --config auto --json --timeout <timeout> <files>` ejecutándose en `repo_path` con timeout del subproceso de `timeout + 15` segundos; la severidad mapea `ERROR`/`CRITICAL`/`BLOCKER` a `error`, `WARNING`/`WARN` a `warning`, el resto a `info`; el `rule_id` es el `check_id` de Semgrep.
- **Gitleaks:** `gitleaks detect --source <file> --no-git --report-format json --report-path <tmp> --exit-code 0`, una invocación por archivo dentro de un `tempfile.TemporaryDirectory`; `--no-git --source <file>` mantiene el escaneo en el archivo objetivo en vez del historial git. Todo hallazgo es `error`; el mensaje es `"<descripción> [<valor enmascarado>]"`, donde `mask_secret_value()` devuelve `[MASKED]` para secreto vacío, `****` para hasta 4 caracteres, y los 4 primeros caracteres más hasta 12 `*` en el resto.
- **Bandit:** `bandit -f json <py_files>`; severidad `HIGH` con confianza `HIGH` se vuelve `error`, `HIGH`/`MEDIUM` se vuelve `warning`, el resto `info`; el mensaje es `"{message} (confidence: {confidence})"`.

---

## 3. Configuración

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

- **Valores por defecto:** las tres herramientas vienen desactivadas (`enabled: False`); los timeouts por defecto son 60 s (Semgrep), 30 s (Gitleaks) y 45 s (Bandit), y Bandit también declara `only_if_python_detected: True`.
- **Archivo del proyecto:** `load_sast_config()` lee el bloque `sast` del `.gitpr.linter.yml`, con `linter.external` como fallback; el dict de cada herramienta se fusiona sobre los valores por defecto.
- **Entorno:** `GITPR_SAST_SEMGREP_ENABLED`, `GITPR_SAST_GITLEAKS_ENABLED` y `GITPR_SAST_BANDIT_ENABLED` solo son verdaderos para `true`, `1`, `yes` o `y`; `GITPR_SAST_<TOOL>_TIMEOUT` acepta un entero positivo. Las tres claves `_ENABLED` están registradas en `src/config_schema.py` con valor por defecto `false`.

---

## 4. Cuándo Corren los Bridges (y Cuándo No)

- **Despacho:** `_run_sast_bridges()` en `src/linter_engine.py` itera sobre `semgrep`, `gitleaks` y `bandit`; una herramienta desactivada se omite, y una herramienta activada cuyo binario no está en el `PATH` añade el aviso `⚠️ SAST tool '{tool}' is enabled in config but was not found in PATH.` y continúa.
- **Modo diff:** los objetivos son los archivos modificados en el diff, con `allowed_lines_by_file` guardando los números de línea añadidos (`+`) por ruta normalizada; un hallazgo cuyo `line_start` queda fuera de esas líneas se descarta, y los avisos de los bridges se añaden a los avisos del linter.
- **Modo archivo completo (`--input`):** el único archivo se escanea con `diff_only=False` y sin filtro de líneas.
- **Corre por defecto:** `gitpr --linter`, los flujos de revisión locales (`-r`, `-f`, `-i`) y el flujo de auto-commit llaman a `parse_diff_and_lint()` con `skip_external=False`; `gitpr check` llega al mismo motor mediante `collect_linter_findings()` → `lint_findings()`.
- **Se omiten:** `skip_external=True` desactiva los bridges (y los linters externos). La revisión de PR remoto (`src/review/remote_pr.py`), el comando `risk` (`src/main.py`) y el conteo del badge (`src/branding/badge_data.py`) lo pasan — un bridge ejecuta un binario contra archivos en disco y solo puede hablar del árbol de trabajo.

---

## 5. Normalizar y Fusionar Hallazgos

- **Formato del mensaje:** `format_finding_message()` renderiza `🚨 [<Source><:rule_id>] <message> (<file_path>, Line <line_start>)`, con la etiqueta del origen capitalizada y el sufijo `:rule_id` solo cuando el hallazgo tiene id de regla.
- **Deduplicación:** `deduplicate_secret_findings(regex_alerts, sast_findings)` indexa los alertas de regex por `(file_path, line)` — ruta en minúsculas con barras normales — leído del patrón `in <file> (Line N)`; cuando un hallazgo de Gitleaks cae en el mismo archivo y línea que un alerta de regex, el alerta de regex se elimina y el hallazgo se reescribe con source `gitleaks+regex` y el sufijo `(Confirmed by Gitleaks + Static Regex)`.
- **Identidad en el baseline:** `snippet_hash` y `rule_version` viajan con el hallazgo fusionado, así que la confirmación por una segunda herramienta no cambia su identidad en el baseline.
- **Hallazgos estructurados:** cuando el llamador pasa `findings_out`, los hallazgos fusionados se añaden como registros `NormalizedFinding` y el hallazgo de regex detrás de un alerta fusionado se elimina, manteniendo una entrada por alerta.

---

## 6. Documentación Relacionada

- [secret-scanning.es_es.md](secret-scanning.es_es.md) — el ruleset de regex integrado que Gitleaks confirma.
- [linter-regras-customizadas.es_es.md](linter-regras-customizadas.es_es.md) — las reglas del linter, informes y linters externos.
- [check-ci.es_es.md](check-ci.es_es.md) — el kit de CI que corre el pipeline del linter.
- [baseline-suppressions.es_es.md](baseline-suppressions.es_es.md) — cómo se fingerprintan y suprimen los hallazgos en el baseline.
- [ARCHITECTURE.es_es.md](ARCHITECTURE.es_es.md) — mapa de módulos y visión general del diseño.
