# 🔐 Escaneo de Secretos Integrado

GitPR trae un conjunto de reglas de seguridad que se ejecutan en **cada** invocación del linter — ya sea lanzada por ti (`gitpr --linter`), por el hook de pre-commit, por el flujo de PR o por la CI — y no necesitan ningún `.gitpr.linter.yml` propio. Las reglas viven en el paquete (`src/security_ruleset.py`), no en una plantilla descargada, porque una barrera de secretos tiene que ser idéntica en cada máquina y en cada ejecución de CI: un proyecto con cero reglas propias sigue siendo escaneado.

---

## 1. Cómo Entra el Ruleset al Motor

- `load_linter_rules(policy=None)` en `src/config.py` construye el catálogo por capas: reglas del `.gitpr.linter.yml` del proyecto, plugins globales del linter, el security ruleset integrado, reglas del Policy Pack y, por último, los overrides de severidad del pack.
- El security ruleset solo se añade mientras `GITPR_LINTER_SECURITY` esté activado; los nombres listados en `GITPR_LINTER_SECURITY_DISABLED_RULES` (separados por `;`) se eliminan antes del append.
- La escalera de precedencia, de menor a mayor: ruleset integrado, Policy Pack, `.gitpr.linter.yml` del repositorio, plugins globales del linter. Un pack o una regla del proyecto con el mismo `name` redefinen la regla `sec-*`; `_merge_rule_layers()` mantiene la posición en la que el nombre apareció primero, así que una regla nunca se reporta dos veces.
- Los overrides de severidad del pack se aplican al final, contra el catálogo definitivo.
- Ambas claves se siembran en `~/.gitpr/.env` en la primera ejecución y aparecen en la pantalla de configuración bajo la categoría `linter` (`src/config_schema.py`).

---

## 2. Las Siete Reglas

| Regla | Nivel | Patrón |
| :--- | :--- | :--- |
| `sec-aws-access-key` | `error` | `(?<![A-Z0-9])(?:AKIA\|ASIA)[0-9A-Z]{16}` |
| `sec-github-token` | `error` | `gh[pousr]_[A-Za-z0-9]{36,}` o `github_pat_[A-Za-z0-9_]{82,}` |
| `sec-slack-token` | `error` | `xox[baprscd]-[A-Za-z0-9-]{10,}` |
| `sec-google-api-key` | `error` | `AIza[0-9A-Za-z\-_]{35}` |
| `sec-private-key-block` | `error` | `-----BEGIN [A-Z ]*PRIVATE KEY-----` |
| `sec-db-connection-string` | `warning` | `(mysql\|postgres\|postgresql\|mongodb(\+srv)?)://[^:\s]+:[^@\s]+@` |
| `sec-generic-credential-assignment` | `warning` | nombres de clave `password`, `senha`, `secret`, `api_key`/`api-key`, `token` asignados con `:` o `=` |

- **Por qué dos niveles:** `error` queda reservado a los cinco patrones que se demuestran por sí mismos — un valor con aspecto de credencial más la cabecera de clave privada. Los dos formatos que también aparecen legítimamente en fixtures, docs y ejemplos son `warning`: reportan sin bloquear. Un tercer nivel entre los dos añadiría una palabra sin añadir comportamiento.
- **Se escanea cada archivo:** las siete reglas usan `extensions: ["*"]`, que es como quedan cubiertos `.env`, `id_rsa`, `Dockerfile` y los lockfiles — los archivos por los que de verdad se filtran los secretos. Sin la clave de extensión, la coincidencia por sufijo dejaría fuera justo esos archivos.
- **Línea a línea:** el motor hace strip de cada línea y aplica el regex sobre ella, así que un patrón nunca cruza líneas; `sec-private-key-block` solo coincide con la línea de cabecera, porque la cabecera ya es definitiva por sí misma y el cuerpo base64 nunca se lee.

---

## 3. La Regla de Credencial Genérica

`sec-generic-credential-assignment` es la única regla con protecciones integradas en el propio regex:

- **Nombres de clave:** `password`, `senha`, `secret`, `api_key` (también `api-key`/`apikey`) y `token`, sin distinguir mayúsculas mediante un `(?i:…)` acotado al grupo; el lookbehind negativo `(?<![a-zA-Z0-9])` da frontera izquierda al nombre, así que `mytoken` se ignora mientras `db_password`, `user_token` y `api-key` siguen inspeccionándose.
- **Asignación:** `:` o `=`, espacios opcionales, después o un valor entre comillas de al menos 6 caracteres (comillas simples o dobles) o un valor sin comillas de al menos 6 caracteres no-espacio hasta `#`, `;` o `,`.
- **Filtro de placeholder:** los valores que coinciden con `changeme`, `xxx+`, `your_key_here`/`your_password_here`/`your_secret_here`/`your_token_here`, `placeholder`, `example`/`examples`, `dummy`, `sample` o `sua_senha` nunca alertan.
- **Filtro de runtime (solo sin comillas):** `true`, `false`, `null`, `none` y los valores que empiezan por `$`, `process.`, `os.` o `env(` se omiten, así que `password = os.getenv("PASSWORD")` no genera nada.

---

## 4. Qué Contiene un Alerta (y Qué Nunca)

- **Ningún valor se repite:** ninguna mensaje de regla interpola el valor coincidente — el motor solo sustituye `{file_name}` y `{line_number}`, así que un alerta nombra la categoría y la ubicación. El mensaje llega al terminal, al informe Markdown y, en el flujo de PR, al cuerpo del pull request; repetir el secreto lo copiaría a todos ellos.
- **La invariante está probada:** `tests/test_security_ruleset.py` (77 pruebas) cubre las siete reglas, sus filtros de placeholder y de runtime, las traducciones de cada mensaje y mantiene la invariante de no repetición.

---

## 5. Desactivarlo

```bash
# Desactiva el ruleset entero
GITPR_LINTER_SECURITY=false

# O quita reglas individuales por nombre, separadas por punto y coma
GITPR_LINTER_SECURITY_DISABLED_RULES=sec-db-connection-string;sec-slack-token
```

- **Interruptor fail-open:** el ruleset viene activado por defecto y solo un valor negativo reconocido (`false`, `0`, `no`, `off`, `n`) lo desactiva — un valor vacío o desconocido lo mantiene funcionando, así que una errata no puede desactivar el escaneo en silencio.
- **Sembradas y editables:** ambas claves están registradas en `src/config_schema.py` bajo la categoría `linter` y se siembran en `~/.gitpr/.env` en la primera ejecución, así que el opt-out es la edición de una línea y se ve en la pantalla de configuración.
- **Suite de pruebas:** `tests/conftest.py` fija `GITPR_LINTER_SECURITY=false` para que tres suites sigan viendo una lista de reglas vacía — el ruleset en sí lo ejercita su propio archivo de pruebas.

---

## 6. Decisiones e Historial de Cobertura

- **[ADR-0008](adr/0008-secret-ruleset-location-and-severity.md)** — el security ruleset está integrado en el paquete y usa solo los niveles `error`/`warning` del motor.
- **[ADR-0017](adr/0017-secret-ruleset-coverage-extension.md)** — cobertura ampliada: asignaciones sin comillas, `ASIA…`, `github_pat_…`, `xoxc-`/`xoxd-`, la frontera izquierda en el nombre de la clave y los filtros de placeholder/runtime.
- **[glossary-gitpr-secret-scanning.md](plans/glossary-gitpr-secret-scanning.md)** — vocabulario canónico de la feature de secret scanning.
- **Docstring del módulo:** `src/security_ruleset.py` cita el ADR-0008 y documenta las claves del esquema, los dos niveles y las salidas de escape.

---

## 7. Documentación Relacionada

- [linter-regras-customizadas.es_es.md](linter-regras-customizadas.es_es.md) — el catálogo de reglas del linter y su sección 7 sobre escaneo de secretos integrado.
- [sast-bridges.es_es.md](sast-bridges.es_es.md) — herramientas SAST externas; Gitleaks confirma alertas de regex en el mismo archivo y línea.
- [check-ci.es_es.md](check-ci.es_es.md) — el kit de CI y cómo corre el linter en pipelines.
- [git-hooks-locais.es_es.md](git-hooks-locais.es_es.md) — el hook de pre-commit que bloquea las cinco reglas `error`.
- [ARCHITECTURE.es_es.md](ARCHITECTURE.es_es.md) — mapa de módulos y visión general del diseño.
