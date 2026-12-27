# **🚀 GitPR - Revisión Inteligente de Código y Automatización de Pull Requests**

El **GitPR** es una herramienta de Interfaz de Línea de Comandos (CLI) desarrollada en Python que actúa como un asistente de ingeniería de software directamente en la terminal. Combina la velocidad de las validaciones estáticas locales con el poder analítico de Inteligencias Artificiales (**Google Gemini**, **DeepSeek** y **Ollama** — local) para automatizar y elevar la calidad de Commits, Code Reviews, Issues y Pull Requests.

Además de la CLI, el GitPR también opera como **servidor MCP (Model Context Protocol)** — exponiendo todas sus capacidades de IA a editores como VS Code, Cursor, Claude Desktop, Zed y Claude Code — y ofrece interfaces TUI (Textual) para publicación de PR, creación de Issues, chat de pair-programming, demo guiada y dashboard de métricas.

## **🎯 ¿Para qué sirve?**

El objetivo principal de GitPR es eliminar el trabajo repetitivo y garantizar un estándar elevado de calidad (*Quality Gate*) en el ciclo de vida del desarrollo de software. Resuelve tres problemas principales:

1. **Historial Git Contaminado:** Impone *Conventional Commits* y genera mensajes semánticos automáticamente — incluso mediante git hooks instalados en el repositorio.  
2. **Pull Requests Vacíos o Pobres:** Escribe descripciones detalladas basadas en el diff, separando los cambios técnicos del impacto de negocio, y publica el PR directamente en GitHub vía TUI.  
3. **Deuda Técnica y Bugs:** Realiza Code Reviews semánticos y validaciones por reglas (Regex) incluso antes de que el código salga de la máquina del desarrollador (enfoque *Shift-Left*), además de arqueología de código con `git blame` para rastrear el origen de las reglas de negocio.

---

## **✨ Funcionalidades Principales**

* **📝 Auto-Commit (`-c` / `--commit`):** Lee los cambios en stage (git diff) y genera un mensaje de commit conciso en formato imperativo (Conventional Commits). En modo hook (`--hook`), inyecta el mensaje directamente en el archivo temporal de Git; ignora merges, squashes y amends. Los commits llevan un trailer `Co-Authored-By`, añadido solo en tiempo de ejecución — las pantallas de edición de la TUI nunca lo muestran.
* **📖 Generación de Pull Request → Publicador de PR (Predeterminado):** Analiza el diff entre la rama actual y la principal, generando un .md con resumen, impacto y detalles técnicos. Después abre una TUI (Textual) para revisar, editar y publicar el PR directamente en el forge configurado — GitHub por defecto, con GitLab, Bitbucket Cloud y Azure DevOps soportados por la abstracción `ScmProvider`. Incluye auto-commit validado por el linter, push automático, actualización de PR existente y merge opcional. Modificadores: `--no-publish` (guarda solo localmente), `--no-edit` (publica directo, sin TUI) y `--base <branch>` (rama de destino).
* **🕵️ Code Review Inteligente (`-r` / `--review`):** Inspecciona el código modificado buscando malas prácticas de arquitectura, violaciones de SOLID y vulnerabilidades de seguridad.
* **🔬 Auditoría de Archivo Completo (`-i` / `--input`):** Apunta GitPR a un archivo específico (p. ej. código legado) para que la IA realice un análisis arquitectónico de arriba abajo, sugiriendo refactorizaciones para todo el archivo.
* **⚡ Linter Estático Local (`-l` / `--linter`):** Motor ultrarrápido de Expresiones Regulares (Regex) que se ejecuta localmente para detectar errores obvios (p. ej. console.log, claves hardcoded) sin gastar tokens de IA. Incluye el ruleset embebido de escaneo de secretos (`security_ruleset.py`) y soporta **linters externos** (ESLint, PHPCS, Stylelint como bridges Checkstyle, además de Semgrep, Gitleaks y Bandit) — configurados por un asistente interactivo (`--linter-setup`).
* **🪝 Integración con Git Hooks (`-ih` / `--installhooks`):** Inyecta GitPR en el ciclo natural de Git, ejecutando el Linter en pre-commit o sugiriendo mensajes en prepare-commit-msg. Instala **5 hooks** (pre-commit, prepare-commit-msg, pre-push, post-checkout, post-merge) con **auto-sync versionado y localizado** (EN, PT-BR, PT-PT, ES, FR).
* **🗿 Arqueología de Código (`-b` / `--blame`):** Rastrea el origen de una regla de negocio con `git blame` + IA (profundidad máxima de 4 commits padre), clasificando cada commit como **ORIGIN** o **REFACTORING** y generando una línea de tiempo con resumen ejecutivo.
* **📋 Issues Estandarizadas (`-is` / `--issue`):** Genera un borrador de Issue en el formato **What / Why / Where / How** y abre una TUI para edición o publicación vía API del forge configurado (GitHub, GitLab, Bitbucket; Azure DevOps no tiene endpoint universal de issues — guarda localmente). Tiene **4 motores de contexto**: diff (predeterminado), historial de la rama (`-ht`), blame (`-b file:lines`) y Pull Requests existentes (`--pr`).
* **🔗 Sub-issues Nativas de GitHub y Limpieza de Proyectos (`-is --parent N|#N|URL --remove-from-projects`):** Vincula la issue creada como sub-issue nativa de GitHub (mutación GraphQL `addSubIssue`) de una issue padre indicada como número, `#number` o URL de issue de GitHub (incluida una issue de otro repositorio), y opcionalmente la elimina de todos los tableros GitHub Projects v2 en los que fue añadida automáticamente (tras esperar la automatización de GitHub Projects). La pregunta de sub-issue en el formulario es opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`; `--parent` la fuerza activada); ambas etapas son operaciones independientes con degradación elegante en forges no soportados.
* **🔁 Issue Retroactiva de un Pull Request (`-is --pr [number]`):** Documenta un Pull Request existente como Issue retroactiva estandarizada (metadatos, descripción y diff), con un selector interactivo de PR cuando se omite el número.
* **📦 Transferencia de Issue entre Repositorios:** Tras crear una issue con `gitpr -is`, abre opcionalmente un selector para transferirla a otro repositorio del mismo proveedor (GitHub y GitLab), habilitado mediante `.gitpr/conf/gitpr.config.yml`.
* **📌 Cierre Automático de Issue (`--close-issue` / `--no-close-issue`):** Recuerda la issue creada por `gitpr -is` y ofrece añadir `close #N` en la descripción del próximo Pull Request, multi-forge, con registro auditable por repositorio.
* **🔧 Hallazgos de Revisión como Parches (`gitpr fix`):** Convierte los hallazgos de la última revisión de código en diffs unificados revisables, con clasificación de seguridad (`safe`, `review_required`, `experimental`), dry run por defecto, lote `--all-safe`, validación `--force` y `--rollback <patch-id>`.
* **🛰️ Revisión Remota de Pull Request (`gitpr review-pr`):** Obtiene y revisa un pull request abierto directamente en el forge (GitHub, GitLab, Bitbucket, Azure DevOps) sin hacer checkout de la rama localmente, con `--post-comment` opcional.
* **🧩 Split de Commits Atómicos (`gitpr split`):** Lee cambios no confirmados, agrupa hunks por intención usando IA y propone commits atómicos ordenados sin tocar los archivos del working tree; escribe solo con `--apply`.
* **🚀 Release y Changelog (`gitpr release`):** Recorre los commits desde la sección anterior del changelog, los clasifica por Conventional Commits, sugiere un bump de versión semántica, escribe la sección del `CHANGELOG.md` con resumen de IA, enlaces de PR/commit y contribuidores, y opcionalmente publica el release en el forge (`--publish`).
* **🚦 Verificación Unificada de CI (`gitpr check`):** Consolida linter, escaneo de secretos, bridges externos (Semgrep, Gitleaks, Bandit), revisión de IA opcional, riesgo y baseline en un único comando de pipeline de CI, emitiendo artefactos **SARIF 2.1.0**, JSON o **JUnit XML** con códigos de salida deterministas.
* **🎯 Puntuación Local de Riesgo (`gitpr risk`):** Calcula una puntuación de riesgo determinista y explicable (0.0 a 100.0) y badge (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) a partir de señales locales del repositorio — rutas críticas, tests ausentes, migraciones, historial de bugs y hallazgos estáticos.
* **📜 Policy Packs (`gitpr policy`):** Adopta un **Policy Pack** YAML versionado (skills de revisión, reglas de linter, sobrescrituras de severidad, rutas críticas, pesos de riesgo, convenciones de PR/commit) registrado en `.gitpr/policy.lock.yml`, con packs embebidos (`laravel-quality`, `node-quality`, `php-security`, `vue-quality`).
* **📊 Baseline y Supresiones Auditables (`gitpr baseline`):** Registra hallazgos existentes en `.gitpr/baseline.json` para que cada ejecución los clasifique como `new`, `existing`, `resolved`, `ignored` o `accepted_debt` — solo `new` bloquea; toda supresión lleva un motivo y la deuda aceptada lleva responsable y fecha límite opcional.
* **🎓 Mentor Pedagógico (`gitpr mentor`):** Detalla los hallazgos de la revisión con contexto educativo — por qué importa, analogía del mundo real, preguntas guiadas y lección clave. También disponible dentro de las revisiones mediante `--mentor`.
* **🧭 Guía para Revisores (`gitpr explain`):** Genera un resumen conciso de qué cambió, por qué, dónde deben enfocarse los revisores y posibles riesgos de regresión; también disponible en las descripciones de PR mediante `--explain`.
* **🧪 Generación de Tests con IA (`gitpr tests generate`):** Analiza el diff, un archivo objetivo (`--file`) o un hallazgo de revisión (`--finding`) y genera suites de test ejecutables (pytest, jest, vitest, phpunit, pest); `--apply` las escribe en disco.
* **🎬 Demo Guiada (`gitpr demo`):** Ejecuta el pipeline real sobre un ejemplo grabado embebido (mensaje de commit, code review, descripción de PR) con un proveedor de IA falso — sin API key, sin repositorio Git y sin red.
* **🏅 Badge de Adopción (`gitpr badge`):** Imprime un badge Markdown de BadgeForge para el README del proyecto; los Pull Requests publicados llevan un badge con los conteos del linter del diff (`GITPR_BADGE=false` lo desactiva).
* **🧩 Extensión de Editor y GitHub Action:** Incluye una extensión VS Code fina (`extensions/vscode/`) que habla con el servidor `gitpr-mcp`, y una GitHub Action compuesta (`action.yml`) que envuelve `gitpr check` con subida de SARIF/JSON/JUnit.
* **💬 Chat de Pair-Programming (`-ch` / `--chat`):** TUI interactiva donde la IA ve el diff actual y mantiene una conversación contextual, con memoria por rama, comandos slash (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patch y exportación de sesión.
* **🔌 Servidor MCP (`--mcp` / `gitpr-mcp`):** Expone todas las capacidades de IA como **18 herramientas**, **19 recursos** y **7 prompts** para editores compatibles con MCP (VS Code, Cursor, Claude Desktop, Zed, Claude Code). Instalación automática mediante `gitpr-mcp --install <editor|auto>`. Invocación directa sin servidor persistente: `gitpr-mcp --tool <name> --tool-args '{...}'` — JSON en stdout, diagnósticos en stderr (seguro para pipes, scripts y CI).
* **📊 Métricas y Telemetría Local (`gitpr metrics`):** Ledger offline de uso — una fila SQLite por comando ejecutado (comando, estado, proveedor, modelo, tokens, duración, autor, módulos) — con exportación CSV/JSON, merge de bundles, dashboard TUI con gráficos ASCII y ventanas de tiempo configurables, todo con alcance por repositorio.
* **🧙 Asistente de Setup (`--install`):** Configuración guiada en 5 pasos — configuración local del proyecto, plantillas de skill y linter, git hooks, configuración MCP en los editores detectados y verificación de la API key del proveedor de IA.
* **🌱 Semilla de Configuración del Proyecto (`gitpr seed` / `--seed`):** Crea `.gitpr/conf/gitpr.config.yml` y `.gitpr/conf/gitpr.smart-excludes.json` sin recorrer el asistente de setup interactivo.
* **🪄 Asistente de Forge SCM (`--init`):** Detecta el forge del repositorio desde el remote origin (GitHub, GitLab, Bitbucket Cloud, Azure DevOps), recoge extras del proveedor y el token de acceso, lo valida contra la API del forge y persiste la configuración — solo si tiene éxito: el token cifrado en el slot del propio forge (`GITLAB_TOKEN_ENCRYPTED`, …), más un override `scm.provider` en el archivo del proyecto solo cuando el forge elegido no es el detectado.
* **🔎 Estado de Archivos (`--status`):** Lista archivos no confirmados categorizados (nuevos / modificados / eliminados) — rápido, sin IA y sin red.
* **🧩 Sistema de Plugins (`--plugins`):** Packs globales de reglas de linter (`~/.gitpr/plugins/linter/*.yml`) y prompts MCP (`~/.gitpr/plugins/prompts/*.md`) aplicados de forma aditiva en todos los proyectos.
* **🔄 Multi-Modelo (Agnóstico de IA):** Elige entre **Google Gemini**, **DeepSeek** u **Ollama** (local, sin red) como motor de razonamiento, alternando dinámicamente vía .env o flag `--provider`, con fallback automático entre proveedores.
* **🌐 Internacionalización (`--lang`):** Interfaz en 5 idiomas con detección automática del SO, fallback a inglés y override temporal por flag.
* **🗜️ Optimización de Tokens (Map-Reduce + Smart Excludes):** Los diffs superiores a ~90k tokens se dividen en chunks por archivo (con particionado de tokens por proveedor) y se resumen (Map) antes de la consolidación final (Reduce). Lockfiles, archivos minificados y documentación se excluyen automáticamente del diff (listas remotas + configuración local por proyecto).
* **🔄 Auto-Update (`-u` / `--update`):** Consulta PyPI por una versión más nueva y bloquea la ejecución hasta que la herramienta se actualice con `pip install --upgrade gitpr-cli`.

---

## **🛠️ Detalles de Desarrollo y Arquitectura**

GitPR fue arquitectado con foco en **Rendimiento**, **Seguridad** y **Extensibilidad**.

### **1. Facade/Mediator (core.py)**

El módulo `core.py` orquesta todo: operaciones git, montaje de prompts, caché, skills, hooks, smart excludes y salida a archivo. La CLI (`main.py`) solo enruta flags; los módulos especializados (IA, linter, blame, issues, MCP, métricas, TUI) son coordinados por el core. Los componentes visuales quedan aislados en el subpaquete `src/ui/`.

### **2. Sistema de Skills (Prompt Engineering Desacoplado)**

En lugar de fijar los *prompts* de la IA en el código Python, GitPR usa un sistema de archivos .md locales (Skills) que actúan como *System Instructions*.

* `.gitpr.commit.md`
* `.gitpr.pr.md`
* `.gitpr.review.md`
* `.gitpr.filereview.md`
* `.gitpr.issue.md`
* `.gitpr.blame.md`
* `.gitpr.release.md` (con front matter YAML `language:` leído por `skill_frontmatter.py`)
* `.gitpr.fix.md`
* `.gitpr.tests.md`
* `.gitpr.explain.md`
* `.gitpr.mentor.md`
* `gitpr.linter.yml` — no es una skill: es el catálogo de reglas del linter
* `.gitpr.risk.yml` — no es una skill: es la configuración de reglas de puntuación de riesgo

Esto permite que cada equipo adapte la "personalidad" y las reglas de negocio de la IA sin cambiar una sola línea del código fuente de la herramienta. Los archivos viven en `.gitpr/skill/` (con migración automática de las rutas heredadas de la raíz del proyecto).

### **3. Strategy Pattern para Proveedores de IA**

El módulo `ai_providers.py` aísla la comunicación con las APIs externas. El motor (Core) solo pide JSON, y este módulo decide cómo montar la petición usando el SDK de Google (Gemini) o el SDK de OpenAI (DeepSeek y Ollama — 100% compatibles con la API de OpenAI). Características:

* **Retry Automático** (3 intentos, intervalo de 2s) para inestabilidad de red.
* **Fallback automático** al otro proveedor cuando el configurado falla.
* **JSON estructurado obligatorio** y temperatura 0.0 para salida determinista.
* **Tiering de modelos por complejidad:** tareas simples (commit) usan el modelo secundario/barato; tareas avanzadas (review, PR, issue) usan el modelo primario.

### **4. Seguridad de las Claves (Criptografía)**

Las API keys (API_KEYS) nunca se guardan en texto plano. El módulo `security.py` usa la biblioteca cryptography (Fernet) para generar una clave maestra local y almacenar las credenciales cifradas en el archivo `~/.gitpr/.env`. Cada forge tiene su propio slot de token cifrado (`GITHUB_TOKEN_ENCRYPTED`, `GITLAB_TOKEN_ENCRYPTED`, `BITBUCKET_TOKEN_ENCRYPTED`, `AZURE_DEVOPS_TOKEN_ENCRYPTED`), validado contra la API del forge antes de usarlo, con bucle de reautenticación (máx. 3 intentos) cuando caduca.

### **5. Sistema de Caché MD5**

Para ahorrar consumo de tokens de IA (dinero) y tiempo (latencia), GitPR crea un hash MD5 del *prompt* generado a partir del *diff*. Si el desarrollador pide un Code Review del mismo código dos veces, el sistema recupera la respuesta del directorio `~/.gitpr/cache/prompts/` al instante. Cada entrada almacena **repo + branch** — el doble filtro evita colisiones entre proyectos con el mismo nombre de rama, y el historial de PR en caché alimenta el contexto de issue por historial (`-ht`) y el backfill de métricas.

### **6. Triple "Quality Gate" (Rendimiento)**

La herramienta fue diseñada para equilibrar el consumo de recursos:

* **Capa 1 (Linter Local):** Rápida (<100ms), offline, enfocada en sintaxis (vía `linter_engine.py`, `.gitpr.linter.yml`, el ruleset embebido de escaneo de secretos `security_ruleset.py` y plugins globales de linter).
* **Capa 2 (Bridges Externos):** Bridge Checkstyle para ESLint/PHPCS/Stylelint más bridges SAST para Semgrep, Gitleaks y Bandit (`src/infrastructure/linter/external/`) — los hallazgos se filtran por las líneas modificadas en el diff.
* **Capa 3 (IA en la Nube):** Profunda (2s-8s), online, enfocada en semántica e intención.

### **7. Map-Reduce para Diffs Gigantes**

Cuando el diff supera ~90k tokens estimados, GitPR lo divide en chunks por archivo (preservando las cabeceras `diff --git`), pide a la IA un resumen técnico de cada parte (Map) y unifica todo en el mensaje final de commit, review, PR o issue (Reduce). Los archivos únicos grandes se trocean además según los límites de tokens por proveedor (ADR-0035). Activación automática, sin flags — con progreso en consola y métrica propia.

### **8. Smart Excludes (Optimización de Tokens)**

Los archivos que no son código se eliminan del diff antes de ir a la IA, en dos capas controladas remotamente: lockfiles/generados (`.lock`, `*.min.js`, `*.map`, `*.svg`…) y prosa de documentación (`*.md`, `*.txt`, `*.rst`…). La documentación modificada aún se comunica a la IA como **metadatos** (solo rutas, sin contenido). Cada proyecto puede añadir exclusiones locales en `.gitpr/conf/gitpr.smart-excludes.json`, fusionadas con la lista global en tiempo de ejecución. Overrides vía env: `GITPR_SKIP_SMART_EXCLUDES`.

### **9. Comprobación de Archivos Unstaged**

Antes de cualquier comando de IA, GitPR lista los archivos no confirmados (nuevos/modificados/eliminados) y ofrece una TUI de selección de staging — o hace auto-stage cuando `GITPR_AUTO_STAGE=true`. El comportamiento se adapta por comando (PR/issue exigen staging, review solo informa) y puede desactivarse con `--no-unstaged-check`.

### **10. Salida Centralizada (.gitpr/reports/)**

Todos los artefactos generados (PR, review, full review, file review, blame, issue, linter, release, generator, fix y tests) se guardan en `.gitpr/reports/<type>/` vía `resolve_output_path()`. Las rutas personalizadas en `.env` (con separador de directorio) se respetan — solo los nombres "simples" de archivo se redirigen (retrocompatible). El informe del linter solo se genera cuando hay violaciones.

### **11. Ledger Local de Uso (ledger.py + metrics.py)**

La telemetría de uso es un ledger **SQLite** local en `~/.gitpr/metrics/telemetry.db` (WAL, clave primaria UUID, `PRAGMA user_version`), escrito de forma **síncrona** — una fila por comando ejecutado — para que un proceso hook nunca sobreviva a su propia escritura de telemetría.

* `src/ledger.py` es el único escritor; `log_command_metric()` resuelve el contexto git una vez por proceso y registra comando, estado, proveedor, modelo, tokens, duración, autor, módulos y coste.
* `src/metrics.py` mantiene las superficies de lectura; `gitpr metrics` es un grupo que expone `export`, `bundle`, `merge`, `migrate`, `prune`, `purge`, `dashboard` y el oculto `hook-event`; cada métrica se calcula una vez y se renderiza una vez para CLI y TUI.
* El coste usa una tabla USD embebida para los modelos distribuidos, sobrescrita por modelo vía `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`; ambas tarifas son obligatorias, y `GITPR_METRICS_CURRENCY` distinta de USD descarta la tabla.
* `bundle` exporta la ventana como un `.db` autónomo que `merge` importa por UUID, rechazando esquemas más nuevos antes del `ATTACH`; las filas `cache_backfill` reconstruidas desde la caché de IA quedan fuera de los agregados de ejecución, y el dashboard dibuja gráficos ASCII (`ascii_chart.py`).

### **12. Sistema de Plugins Global**

`~/.gitpr/plugins/` guarda packs de reglas de linter (`linter/*.yml`) y plantillas de prompts MCP (`prompts/*.md`). Las reglas se fusionan **aditivamente** con el `.gitpr.linter.yml` del proyecto; los prompts se convierten en resources y prompts dinámicos del MCP mediante closures de fábrica (evitando late-binding en bucles). Los plugins malformados generan un aviso, nunca rompen la ejecución.

### **13. Servidor MCP (Aislamiento de stdout)**

El `mcp_server.py` corre sobre stdio y expone **18 herramientas anotadas** (`get_git_context`, `analyze_diff`, `list_unstaged_files`, `analyze_unstaged_diff`, `get_full_diff`, `generate_commit_message`, `review_code`, `full_review`, `generate_pr_description`, `run_linter`, `analyze_blame`, `generate_issue`, `list_fix_candidates`, `review_remote_pr`, `get_baseline_status`, `get_usage_metrics`, `run_check`, `publish_pull_request`), **19 recursos** (skills, linter, resumen de baseline y prompts) y **7 prompts** preconstruidos. La arquitectura aísla el JSON-RPC mediante **monkey-patching de stdout** (todo print se redirige a stderr, exponiendo solo el buffer real al transporte MCP) — aplicado antes de cualquier import interno. El modo `--tool` invoca cualquier herramienta directamente desde la línea de comandos sin servidor persistente. Como el SDK MCP ejecuta handlers sync inline en el event loop, todos los handlers van envueltos en un decorador `_offload` (hilos worker anyio) para que el trabajo bloqueante (subprocess de git, descargas, llamadas de IA) nunca congele el servidor stdio.

### **14. Ecosistema TUI (Textual)**

Las interfaces visuales viven en `src/ui/` y siguen patrones comunes: estado devuelto vía `final_action`/`final_message` (permitiendo bucles de reautenticación en main), llamadas de IA en hilos de fondo, modales de ayuda (F1) con URLs localizadas, y el wrapper `_with_real_stdout()` que sortea el conflicto Textual×click en Windows. Aplicaciones: `PrPublishApp` (publicación de PR con staging, commit, linter y pantallas de error), `IssueApp`, `PrPickerApp`, `TransferIssueScreen`, `CommitApp`, `ChatApp`, `ConfigApp`, `MetricsApp`, `MetricsMigrationApp`, `LinterApp` y las apps en `src/ui/demo/`.

### **15. Motor de Internacionalización (__())**

`src/i18n.py` implementa un motor inspirado en el helper `__()` de Laravel: claves en inglés en el código, traducciones en JSON (`~/.gitpr/langs/{lang}.json`) descargadas OTA cuando cambia el idioma, fallback al propio texto en inglés y soporte de placeholders con nombre. Idiomas: EN, PT-BR, PT-PT, ES, FR. Todas las cadenas orientadas al usuario — CLI, TUI, errores de proveedor y ayuda contextual — pasan por `__()`. El invariante lo impone la guarda AST `TestDisplayedTextUsesI18n` en `tests/test_i18n.py`: toda clave pasada a `__()` debe ser un literal de cadena y los literales en los puntos de visualización de CLI/TUI/SCM/MCP deben envolverse en `__()` (solo una pequeña allowlist de fragmentos de formato está exenta). Los seis catálogos en `langs/` (`pt_br`, `pt_pt`, `es_es`, `es`, `fr_fr`, `fr`) se mantienen con conjuntos de claves idénticos por `tests/sync_i18n.py` (`es` refleja `es_es`, `fr` refleja `fr_fr`). Los términos técnicos de estado `ORIGIN`/`REFACTORING` en `blame_engine.py` permanecen sin traducir a propósito.

### **16. Version Markers (Recursos OTA)**

Los recursos remotos (traducciones, thinking words, smart excludes, presets de linter, scripts de hook) se vuelven a descargar en lote cuando cambian los marcadores de versión (`__lang_version__`, `__scripts_version__` en `updater.py`). Los hooks instalados se comparan con `SCRIPTS_VERSION` + `SCRIPTS_INSTALLED_LANG` en `.env` y **se sincronizan automáticamente en silencio** en cada ejecución (respetando `SCRIPTS_LANG`, el idioma elegido por el usuario, o el idioma de la interfaz cuando está vacío).

Los cinco marcadores (`LANG_VERSION`, `SMART_EXCLUDES_VERSION`, `THINKING_WORDS_VERSION`, `LINTER_PRESETS_VERSION`, `SCRIPTS_VERSION`), qué almacena cada uno en caché y el orden correcto para publicar un cambio están documentados en **[version-markers.md](version-markers.md)**.

### **17. Sistema de Auto-Update**

GitPR se distribuye exclusivamente vía PyPI, y el módulo `updater.py` consulta la API JSON de PyPI (`pypi.org/pypi/gitpr-cli/json`) como fuente única de verdad de la versión publicada. La comprobación se guarda diariamente en caché (`~/.gitpr/update_cache.json`) y está protegida por una verificación de conexión (socket `8.8.8.8:53`) antes de cualquier operación de red.

Cuando la versión publicada es más nueva que `__version__`, el gate de arranque **bloquea la ejecución**, imprime el comando de upgrade y sale con código distinto de cero — no hay fallback que mantenga una versión desactualizada ejecutándose. El gate se omite en los modos `--quiet`, `--hook` y `--mcp`, en `-u`/`--update` (el comando que explica cómo actualizar) y en la ayuda contextual; cuando no se puede determinar la versión publicada (offline), la herramienta corre con normalidad.

### **18. Spinner Adaptativo**

Durante las llamadas de IA, `spinner.py` corre en un hilo de fondo con caracteres braille, "thinking words" descubiertas letra a letra (lista controlada remotamente, cacheada por versión) y velocidad adaptativa a la longitud de la frase.

### **19. SCM Multi-Forge (ScmProvider)**

La publicación de PR e issues no es exclusiva de GitHub: `src/infrastructure/scm/` abstrae los forges de alojamiento de código tras un contrato (GitHub, GitLab, Bitbucket Cloud y Azure DevOps están totalmente soportados):

* **`base.py`** — ABC `ScmProvider` (PR, diff, comment, issues, sub-issues, limpieza de proyectos, revisores, test de conexión, parsing de repo), las dataclasses `RepoRef`/`PullRequestRequest`/`PullRequestResult`/`IssueRequest`/`IssueResult` y la jerarquía `ScmProviderError` / `ScmNotSupportedError`.
* **Providers** — un módulo por forge (`github_provider.py`, `gitlab_provider.py`, `bitbucket_provider.py`, `azure_devops_provider.py`), cada uno implementando los mismos verbos con auth y payloads específicos; `list_pull_requests(repo, state, since, until)` está paginado en los cuatro y `supports_reviewable_diff` / `supports_merged_dates` declaran capacidades antes de cualquier llamada de red. Los providers **lanzan** `ScmProviderError` (`http_status` 0 = red) — las antiguas tuplas silenciosas `(ok, data, status)` solo sobreviven en la frontera de la UI (`src/github_api.py` es ahora un shim obsoleto).
* **`factory.py`** — `resolve_scm_provider()` construye el provider a partir de la configuración plana que `src/scm_settings.py` resuelve por repositorio (override del proyecto → remote origin → `github`); `detect_provider_from_remote()` adivina el forge por la URL del remote origin y, con `default=None`, informa "desconocido" en lugar de asumir GitHub.
* **Asistente `--init`** — `core.run_scm_init_wizard()` detecta el forge, recoge extras del proveedor (organización/proyecto Azure, usuario Bitbucket) y el token de acceso, valida vía `test_connection()` (3 intentos, re-prompt en 401) y persiste **solo si tiene éxito**: el token en el slot del forge (Fernet) más la base URL y extras en `~/.gitpr/.env`, y el override del proyecto cuando difiere del forge detectado.
* **Notas de diseño** — vea [scm-multiforge.md](scm-multiforge.md) y el [glosario y ADR Multi-Forge](plans/glossary-scm-multiforge.md) en `docs/plans/` para particularidades por forge (`api-version` de Azure, `iid` vs `id` en GitLab, App Password en Bitbucket, diff textual de Azure), desviaciones aprobadas y aprovisionamiento por repositorio (ADR-0028 / ADR-0033).

### **20. Objetivo de PR Local al Proyecto (project_config.py)**

La rama contra la que se abre un pull request ya no es solo una flag o un default de la máquina. `src/project_config.py` posee un **archivo versionado en la raíz del repositorio** — `.gitpr/conf/gitpr.config.yml` — para que el objetivo viaje con el proyecto en lugar de vivir en el `~/.gitpr/.env` de cada desarrollador:

```yaml
# Project configuration for GitPR — versioned with the repository.
pull_request:
  base_branch: develop
```

* **Cadena de resolución** — `resolve_pull_request_base()` aplica `--base` → archivo del proyecto → `PR_DEFAULT_BASE` → `origin/HEAD` detectado → `main`. Todo consumidor (flujo estándar de PR, `--no-edit`, `PrPublishApp`, MCP `publish_pull_request`) pasa por este único resolvedor; un YAML roto se informa y la resolución sigue bajando la cadena, nunca reparado.
* **Sembrado** — el archivo se crea en la primera invocación dentro de un repositorio y por `--install`, y nunca se sobrescribe. `GITPR_SKIP_PROJECT_CONFIG_SEED` desactiva ese comportamiento (suite de tests).
* **Validación** — `verify_remote_base()` rechaza un objetivo ausente en `origin` (con el comando `git fetch` a ejecutar) y, antes de eso, un objetivo igual a la rama en checkout, lanzando `CurrentBranchError` — un `BaseBranchError` más estrecho, para que la CLI y el mapeo de errores del MCP sigan funcionando sin cambios.
* **Reparación** — una publicación interactiva (sin `--base`, stdin tty, sin `--quiet`) cuyo objetivo del proyecto es la rama actual abre `src/ui/pr_base_app.py::BaseBranchPromptApp`, guarda la rama elegida en el archivo del proyecto y resuelve de nuevo. `--quiet`, stdin no interactivo y `--base` explícito mantienen el error en lugar de reescribir el repositorio.
* **TUI de configuración** — `gitpr config` ganó una categoría **Project** respaldada por `ConfigField.store` (`STORE_ENV` / `STORE_PROJECT`). La fila de la rama es un picker sobre `list_branches()` (ramas locales más `origin/*`, `origin/HEAD` excluido) que nunca ofrece la rama actual, etiqueta un valor actual almacenado como **(current branch)** y rechaza una edición que lo escribiría. Cada campo también puede llevar un enlace de documentación propio: `ConfigField.doc` alimenta el botón `📚 Documentation` y la fila de enlace renderizada por `FieldRow` con una URL sensible al idioma (`config-tui.md` §1.5).
* El archivo del proyecto controla **solo el objetivo del PR**: la base del diff de la IA sigue siendo la rama por defecto detectada. Esa división es deuda conocida, registrada en [ADR-0016](adr/0016-project-local-pr-base.md).

### **21. Subpaquete Fix (src/fix/, gitpr fix)**

Los hallazgos de revisión se convierten en diffs unificados revisables dentro del subpaquete `src/fix/` (ADR-0005). El flujo es solo lectura hasta `--apply`:

* **Extracción y clasificación** — `patch_extractor.py` transforma bloques de código cercados de la revisión en caché en diffs unificados validados; `patch_safety_classifier.py` es puro (sin I/O) y clasifica cada parche como `SAFE`, `REVIEW_REQUIRED` o `EXPERIMENTAL` a partir de límites de tamaño y rutas excluidas (`GITPR_FIX_SAFE_MAX_LINES_CHANGED`, `GITPR_FIX_SAFE_EXCLUDED_PATHS`).
* **Aplicación e historial** — `apply_fix.py` ejecuta `git apply --check` a través de `src/infrastructure/git/patch_applier.py` antes de tocar el árbol; cada parche aplicado se registra en `.gitpr/fix_history.json` (`fix_history.py`).
* **Rollback** — `rollback_fix.py` revierte un parche registrado con `git apply --reverse`; `patch_provenance.py` contiene el contrato de datos compartido por los módulos.

### **22. Revisión Remota de PR (src/review/, gitpr review-pr)**

`gitpr review-pr` revisa un pull request ya abierto en el forge sin hacer checkout de la rama (ADR-0006):

* **Fuente de diff fuera del motor** — `diff_source.py` modela `DiffOrigin`/`DiffSource` (procedencia y alcance de caché) y `diff_normalizer.py` valida el diff y aplica smart excludes en Python.
* **Metadatos del forge y gate** — `remote_pr.py` orquesta la obtención en el forge vía `ScmProvider.get_pull_request()` y `get_pull_request_diff()`; `supports_reviewable_diff` bloquea el flujo antes de cualquier llamada de red (Azure DevOps devuelve una lista de archivos, no un diff unificado).
* **Renderizado compartido** — `render.py` compone el artefacto de revisión para los flujos local y remoto; `--post-comment` publica el resultado de vuelta en el PR mediante el provider.

### **23. Split de Commits Atómicos (src/split/, gitpr split)**

`gitpr split` propone un commit por grupo lógico de hunks sin alterar el working tree hasta `--apply` (ADR-0007):

* **Parsing puro** — `hunk_parser.py` convierte texto de diff en modelos `Hunk`/`OpaqueSection`/`ChangeUnit` y reconstruye parches (`build_patch`), sin ejecutar git nunca; `split_plan.py` define el contrato de datos.
* **Agrupación por IA y prevalidación** — `hunk_grouper.py` monta el prompt dentro de un presupuesto, llama a la IA una vez y valida la agrupación; `generate_split_plan.py` ejecuta la prevalidación de conflictos y permanece solo lectura.
* **Aplicación selectiva** — solo `apply_split_plan.py` modifica: hace stage de hunks vía `src/infrastructure/git/selective_stager.py`, los verifica en `HEAD` y confirma un grupo cada vez.

### **24. Motor de Release (release_engine.py, gitpr release)**

El subcomando `gitpr release` (ADR-0003 / ADR-0004) ancla el rango de commits en **la sección de versión anterior del changelog**, no en `git describe`:

* **Rango y clasificación** — `release_engine.py` lee la sección anterior, descarta commits cuyo hash corto ya aparece en otra sección (`_drop_released`) y aborta cuando no sobrevive nada; `commit_classifier.py` clasifica Conventional Commits y `version_bump.py` sugiere el bump semántico.
* **Changelog y enlaces** — `changelog_builder.py` escribe bullets en el formato `- subject ([hash](url)) — scope · [#n](url) · date`; una segunda pasada sobre commits de merge recupera números de PR y `src/infrastructure/scm/web_links.py` construye URLs de commit/PR/usuario.
* **Resumen y publicación** — `upsert_changelog(force=True)` sustituye solo la sección `## [x.y.z]` del `CHANGELOG.md`; se genera un resumen ejecutivo de IA y `--publish` crea el release en el forge.

### **25. Suite de Issues (--pr, Transferencia, Sub-issues, Auto-close)**

El comando `-is` ganó una familia de funcionalidades que comparten la TUI `IssueApp` y el contrato de issues del `ScmProvider`:

* **Issues retroactivas de PRs (`--pr`)** — `src/ui/pr_picker_app.py` lista pull requests vía `list_pull_requests()` paginado; los metadatos, la descripción y el diff del PR alimentan el motor de contexto de issue (`issue-by-pr.md`).
* **Transferencia entre repositorios** — `src/ui/transfer_issue_screen.py` y los métodos de transferencia del provider mueven una issue recién creada a otro repositorio del mismo forge (GitHub y GitLab), rastreada por la configuración de proyecto `issue.transfer_enabled` con fallback global `GITPR_ISSUE_TRANSFER` (`issue-transfer.md`).
* **Sub-issues nativas de GitHub (`--parent`, `--remove-from-projects`)** — `parse_issue_url()` (exportado por `src/infrastructure/scm/`) acepta un número, `#number` o URL de issue de GitHub (incluida de otro repositorio); `GitHubProvider.add_sub_issue(parent_repo=...)` resuelve el node ID de la issue padre en ese repositorio y ejecuta `addSubIssue`. El switch `#create_sub_issue` del formulario es opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`) y revela el campo `#parent_issue`; una URL de issue padre de otro repositorio omite la `TransferIssueScreen`, manteniendo la issue en el repositorio actual. `remove_issue_from_projects()` pagina `projectItems` y llama a `deleteProjectV2Item`, esperando la automatización de GitHub Projects (`project_cleanup_delay`, 2,5 s, 2 pasadas); enlace y limpieza corren como **operaciones independientes** con degradación elegante (`sub-issues.md`).
* **Cierre automático de issue** — `src/issue_autoclose/` mantiene un registro por repositorio, resuelve la issue a cerrar e inserta la línea de cierre en la próxima descripción de PR (ADR-0020 a ADR-0027, multi-forge por ADR-0027).
* **Invariantes compartidas** — los forges no-GitHub lanzan `ScmNotSupportedError` en lugar de fallar el flujo; `--parent` fuerza la activación del switch de sub-issue, y una issue padre ausente o inválida solo avisa — la issue se crea igualmente; `--parent` y `--remove-from-projects` son modificadores de `--issue` y generan error de uso cuando se usan solos.

### **26. Pipeline de Calidad y Arquitectura en Capas**

Las funcionalidades de calidad (check, risk, policy, baseline, mentor, explain, tests) siguen una separación en capas que mantiene las reglas de dominio puras y el I/O en los bordes:

* **Use cases de aplicación (`src/application/use_cases/`)** — 15 use cases orquestan los flujos: `activate_policy_pack`, `baseline_gate`, `baseline_summary`, `calculate_risk`, `compare_against_baseline`, `create_baseline`, `generate_mentor_explanation`, `generate_pr_explanation`, `generate_test_file`, `install_policy_pack`, `publish_pull_request`, `resolve_effective_policy`, `run_check`, `suppress_finding` y `validate_policy_pack`.
* **Dominio (`src/domain/`)** — subpaquetes puros `baseline`, `check`, `finding`, `linter`, `mentor`, `policy`, `pr`, `risk` y `tests_generation` contienen hallazgos con fingerprint, comparación, resolución de policy, reglas de riesgo y constructores de scaffold.
* **Infraestructura (`src/infrastructure/`)** — `baseline` (`local_baseline_repository.py`), `policy` (`local_policy_repository.py`, `policy_pack_loader.py`), `ci` (`sarif_builder.py`, `junit_builder.py`, `masking.py`), `git` (`identity.py`, `risk_history_reader.py`, `test_matcher.py`, `patch_applier.py`, `selective_stager.py`) y `linter/external` hacen de puente con el filesystem y las herramientas.
* **Check unificado (`gitpr check`)** — `src/application/use_cases/run_check.py` ejecuta linter, secretos, bridges externos, revisión de IA opcional, riesgo y baseline, y luego `src/infrastructure/ci/` emite SARIF 2.1.0, JSON o JUnit XML con códigos de salida `0` (ok), `1` (violaciones) y `2` (error); `action.yml` envuelve este comando (ADR-0014, ADR-0029).
* **Comandos policy, risk y baseline** — `gitpr policy` resuelve y bloquea policy packs (`src/policy_packs/`: laravel-quality, node-quality, php-security, vue-quality); `gitpr risk` puntúa diffs (`domain/risk/risk_calculator.py`); `gitpr baseline` clasifica hallazgos contra `.gitpr/baseline.json`, mientras que `mentor` y `explain` enriquecen revisiones y descripciones de PR (ADR-0010 a ADR-0013, ADR-0018).

### **27. Usage Log, Demo Guiada y Badge de Adopción**

Tres superficies de apoyo ayudan a la adopción y observabilidad sin tocar el pipeline principal:

* **Usage log** — `src/usage_log.py` registra cada invocación con versión, idioma y comando en un archivo local para diagnóstico y soporte (`usage-log.md`).
* **Demo guiada** — `src/demo/` incluye `demo_runner.py`, `fake_ai_provider.py` y escenarios grabados (`laravel_bug_fix`, `security_issue`); `gitpr demo` ejecuta el pipeline real sin API key, sin repositorio y sin red, renderizando con las apps Textual en `src/ui/demo/` (`demo.md`).
* **Badge de adopción** — `src/branding/badge_builder.py` y `badge_data.py` renderizan badges de BadgeForge para fragmentos de README y pull requests publicados (`badge.md`).

### **28. Extensión de Editor y GitHub Action**

GitPR se integra con editores y CI mediante superficies finas que delegan todo el trabajo a la CLI o al servidor MCP:

* **Extensión VS Code** — `extensions/vscode/` es un **thin client** MCP que inicia `gitpr-mcp` y expone sus herramientas, recursos y prompts dentro del editor (ADR-0015).
* **GitHub Action compuesta** — `action.yml` ejecuta el pipeline unificado `gitpr check`, acepta proveedor, API key y formato de artefacto (`sarif`, `json`, `junit`) y sube los informes (ADR-0029).
* **Sitio de documentación** — la documentación de la extensión y la guía de marketplace (`editor-extension.md`, `marketplace-publishing-guide.md`) siguen el contrato de fallback multilingüe del sitio de docs (ADR-0030).

---

## **💻 Stack Tecnológico**

| Componente | Tecnología |
| --- | --- |
| Framework CLI | click >= 8.0.0 |
| TUI (issues, PRs, chat, dashboard, demo) | Textual (ModalScreen, App, bindings) |
| IA (Gemini) | SDK `google-genai` |
| IA (DeepSeek / Ollama) | SDK `openai` (compatible con la API) |
| Servidor MCP | `mcp` (SDK oficial Python) |
| APIs de Forge | `requests` (REST + GraphQL, PAT vía header) |
| Ledger local | SQLite (WAL, `PRAGMA user_version`) |
| Artefactos de CI | SARIF 2.1.0, JUnit XML, JSON |
| i18n | Motor `__()` propio inspirado en Laravel |
| Config/Build | `pyproject.toml` + setuptools >= 61 |
| Criptografía | `cryptography.fernet` (simétrico) |
| Linter | `pyyaml` (reglas) + regex |
| Tests | pytest + unittest.mock |
| Empaquetado | Paquete PyPI (wheel + sdist, `build`/`twine`) |

---

## **🗂️ Estructura del Proyecto**

```text
src/
├── main.py                 # CLI (Click) — enrutamiento de comandos y flags
├── core.py                 # Orquestación — ops git, prompts de IA, caché, skills, hooks
├── config.py               # Configuración, .env, API keys, modelos, plugins
├── config_schema.py        # Esquema declarativo de `gitpr config` (campos, categorías, stores, enlaces de documentación por campo)
├── project_config.py       # Config del proyecto (.gitpr/conf/gitpr.config.yml): seed, resolver, validar
├── scm_settings.py         # Resolución de forge por repositorio y slots de credencial
├── security.py             # Cifrado Fernet (API keys en reposo)
├── security_ruleset.py     # Ruleset embebido de escaneo de secretos
├── cache.py                # Caché local de respuestas de IA (MD5, repo+branch)
├── ai_providers.py         # Capa unificada de llamada de IA (Gemini + DeepSeek + Ollama)
├── spinner.py              # Spinner braille animado con thinking words
├── i18n.py                 # Motor de internacionalización (__())
├── doc_links.py            # Constructor de URLs de documentación por idioma
├── net.py                  # Guarda de conectividad de red
├── skill_frontmatter.py    # Lector de front matter YAML de las skills (idioma del release)
├── linter_engine.py        # Análisis estático con regex (reglas YAML) + linters externos
├── linter_wizard.py        # Asistente de linters externos (bridge Checkstyle)
├── blame_engine.py         # Arqueología de código con git blame + IA
├── issue_engine.py         # Generación de issue con IA (4 motores de contexto)
├── diff_parser.py          # Helpers de parsing de diff
├── chat_memory.py          # Persistencia de sesiones de chat (repo+branch, historial de diff)
├── tui_issue.py            # Validación de token SCM + punto de entrada de la TUI
├── ledger.py               # Ledger SQLite de uso (escritor síncrono)
├── metrics.py              # Superficies de lectura de métricas, tabla de coste y sección de ciclo
├── ascii_chart.py          # Gráficos ASCII del dashboard de métricas
├── usage_log.py            # Log local de invocaciones
├── reviewer_resolution.py  # Resolución de login de revisores
├── reviewer_suggestion.py  # Cálculo de revisores sugeridos
├── suggest_reviewers.py    # Integración de revisores sugeridos en el PR
├── release_engine.py       # Orquestación de `gitpr release`
├── changelog_builder.py    # Constructor de sección de changelog
├── commit_classifier.py    # Clasificador de Conventional Commits
├── version_bump.py         # Sugerencia de bump semántico de versión
├── github_api.py           # SHIM OBSOLETO → src/infrastructure/scm/github_provider.py
├── application/            # Use cases de aplicación
│   └── use_cases/          # 15 use cases (check, risk, policy, baseline, mentor, explain, tests...)
├── domain/                 # Reglas de dominio puras
│   ├── baseline/           # Fingerprints, comparación, manifiesto, supresiones
│   ├── check/              # Config, salida y tipos de check
│   ├── finding/            # Tipos de hallazgos normalizados
│   ├── linter/             # Mapeador de hallazgos SAST
│   ├── mentor/             # Constructor de explicaciones del mentor
│   ├── policy/             # Resolver, checksum, manifiesto, compatibilidad de policy
│   ├── pr/                 # Constructor de la sección explain del PR
│   ├── risk/               # Calculadora, explicación, reglas y tipos de riesgo
│   └── tests_generation/   # Detector de framework y constructor de scaffold
├── fix/                    # `gitpr fix` — parches a partir de hallazgos de revisión
├── review/                 # `gitpr review-pr` — revisión remota de PR
├── split/                  # `gitpr split` — split de commits atómicos
├── issue_autoclose/        # Registro y línea de cierre automático de issue
├── branding/               # Constructor y datos del badge de adopción
├── demo/                   # Runner de la demo guiada, proveedor de IA falso, escenarios
├── policy_packs/           # Policy packs embebidos (laravel, node, php-security, vue)
├── infrastructure/         # Código de frontera compartido por las features
│   ├── scm/                # SCM multi-forge: base, providers, factory, web_links
│   ├── git/                # patch_applier, selective_stager, identity, risk_history_reader, test_matcher
│   ├── baseline/           # Repositorio local de baseline
│   ├── policy/             # Repositorio local de policy y cargador de packs
│   ├── ci/                 # Builders SARIF/JUnit y masking
│   └── linter/external/    # Bridges Checkstyle/SAST (semgrep, gitleaks, bandit)
├── mcp_server.py           # Servidor MCP (stdio) + 18 tools / 19 resources / 7 prompts + modo --tool
├── updater.py              # Comprobación de versión (PyPI), bloqueo de update obligatorio y version markers
└── ui/                     # Subpaquete: componentes TUI (Textual)
    ├── config_app.py       # TUI de `gitpr config` (stores env + proyecto)
    ├── issue_app.py        # TUI de edición y publicación de issue (switch de sub-issue condicionado a la config, campo de issue padre por número/URL)
    ├── pr_picker_app.py    # Selector de PR para issue retroactiva
    ├── transfer_issue_screen.py # Pantalla de transferencia de issue entre repositorios
    ├── commit_app.py       # TUI de mensaje de commit
    ├── pr_base_app.py      # Modal de reparación de la rama base en la publicación
    ├── pr_publish_app.py   # TUI del publicador de PR + selección de staging + pantallas de commit
    ├── chat_app.py         # TUI de chat de pair-programming
    ├── metrics_app.py      # TUI del dashboard de métricas (gráficos ASCII)
    ├── metrics_migration_app.py # Pantalla de migración del ledger de métricas
    ├── linter_app.py       # Visualización de violaciones del linter
    ├── help_screen.py      # Modal de ayuda (F1) — atajos e instrucciones
    ├── pr_publish_help.py  # Modal de ayuda del publicador de PR
    └── demo/               # Apps TUI de la demo guiada

scripts/            # Plantillas de git hooks localizadas (5 idiomas)
templates/          # Plantillas remotas servidas desde GitHub (--skill)
langs/              # Archivos de traducción (pt_br, pt_pt, es, es_es, fr, fr_fr)
extensions/vscode/  # Extensión VS Code thin client MCP
action.yml          # GitHub Action compuesta (gitpr check)
tests/              # Tests unitarios (unittest + mock)
docs/               # Documentación técnica (EN canónico + sufijos de idioma)
docs/adr/           # Architecture Decision Records (0001..0035)
```

---

## **📜 Registros de Decisión de Arquitectura**

Las decisiones arquitectónicas se registran como ADRs numeradas en [docs/adr/](adr/):

| ADR | Título |
| --- | --- |
| [ADR-0001](adr/0001-scm-abstraction.md) | Abstracción SCM Multi-Forge (`ScmProvider`) |
| [ADR-0002](adr/0002-reviewer-suggestion.md) | Sugerencia de Revisores para Pull Requests (`suggest_reviewers`) |
| [ADR-0003](adr/0003-gitpr-release-subcommand.md) | Primer subcomando del CLI (`gitpr release` vía `click.group`) |
| [ADR-0004](adr/0004-gitpr-release-flat-modules.md) | `gitpr release` en módulos flat (sin capas DDD) |
| [ADR-0005](adr/0005-fix-subcommand-package.md) | `gitpr fix` en subpaquete `src/fix/` |
| [ADR-0006](adr/0006-review-pr-subcommand.md) | Review de PR remoto como `gitpr review-pr`, con `DiffSource` fuera del motor |
| [ADR-0007](adr/0007-split-apply-safety.md) | Split usa captura de diff propia, exige índice limpio y no aplica smart excludes |
| [ADR-0008](adr/0008-secret-ruleset-location-and-severity.md) | Security ruleset embebido en el paquete, solo `error`/`warning` |
| [ADR-0009](adr/0009-metrics-ledger.md) | Ledger de uso es SQLite, una fila por ejecución, escritura síncrona |
| [ADR-0010](adr/0010-mentor-domain-package.md) | Estructura de Dominio y Acoplamiento de `gitpr mentor` |
| [ADR-0011](adr/0011-risk-scoring-domain-structure.md) | Arquitectura de Dominio e Ingesta de `gitpr risk` |
| [ADR-0012](adr/0012-policy-packs.md) | Policy Packs: manifiesto declarativo sobre skills fijas |
| [ADR-0013](adr/0013-baseline-suppressions.md) | Baseline de hallazgos: fingerprint sin contenido, decisiones auditables y capas |
| [ADR-0014](adr/0014-check-ci-command.md) | `gitpr check`: comando unificado de CI |
| [ADR-0015](adr/0015-editor-extension-thin-client.md) | Extensión de editor como thin client MCP |
| [ADR-0016](adr/0016-project-local-pr-base.md) | Base del pull request definida en el proyecto |
| [ADR-0017](adr/0017-secret-ruleset-coverage-extension.md) | Extensión de cobertura del security ruleset embebido |
| [ADR-0018](adr/0018-reviewer-attach-returns-read-back.md) | `request_pull_request_reviewers` devuelve el read-back |
| [ADR-0019](adr/0019-canonical-package-version-ssot.md) | SSOT canónico de la versión del paquete y sincronía de la documentación de agentes |
| [ADR-0020](adr/0020-local-formato-registro.md) | Registro de issue: local, formato y versionado |
| [ADR-0021](adr/0021-sem-chave-de-usuario.md) | Registro único por repositorio, sin clave de usuario |
| [ADR-0022](adr/0022-verificacao-de-estado.md) | Verificación de estado y política de fallo |
| [ADR-0023](adr/0023-insercao-e-idempotencia.md) | Inserción en la descripción e idempotencia |
| [ADR-0024](adr/0024-momento-da-pergunta-e-modos.md) | Momento de la pregunta y modos de ejecución |
| [ADR-0025](adr/0025-uso-do-scmprovider.md) | Uso del ScmProvider y alcance GitHub |
| [ADR-0026](adr/0026-ciclo-de-vida-do-registro.md) | Ciclo de vida del registro |
| [ADR-0027](adr/0027-multiforge-issue-autoclose.md) | Cierre automático de issue multi-forge (GitLab, Bitbucket, Azure) |
| [ADR-0028](adr/0028-per-provider-scm-settings.md) | Forge por repositorio y credencial por provider |
| [ADR-0029](adr/0029-action-unified-check-migration.md) | Ruptura de contrato en la composite action (`action.yml`) con `gitpr check` |
| [ADR-0030](adr/0030-documentation-site-language-fallback.md) | Contrato de fallback multilingüe en el sitio de documentación |
| [ADR-0031](adr/0031-dashboard-ascii-charts-and-tabbed-navigation.md) | Gráficos 2D en ASCII y navegación por pestañas en el dashboard de métricas |
| [ADR-0032](adr/0032-project-configuration-seed-segregation.md) | Segregación entre auto-seed de runtime y aprovisionamiento explícito de configuraciones de proyecto |
| [ADR-0033](adr/0033-per-repo-scm-provisioning-migration.md) | Nota de migración de SCM por repositorio y aprovisionamiento automatizado |
| [ADR-0034](adr/0034-strict-boolean-update-check-migration.md) | Semántica de evaluación estricta del switch `GITPR_SKIP_UPDATE_CHECK` |
| [ADR-0035](adr/0035-map-reduce-per-provider-token-partitioning.md) | Troceado intra-archivo y límites de tokens por provider en el map-reduce |

---

## **📚 Documentación Detallada**

Cada funcionalidad tiene una guía dedicada en `docs/` (inglés canónico + `.pt_br` / `.pt_pt` / `.es_es` / `.fr_fr`):

* [pull-request-publication.md](pull-request-publication.md) — Publicador de PR (TUI, auto-commit, merge)
* [config-tui.md](config-tui.md) — `gitpr config`: categorías, stores env + proyecto, base del PR
* [pr-descricao-padrao.md](pr-descricao-padrao.md) — Modo estándar de descripción de PR
* [understanding_chat_functionality.md](understanding_chat_functionality.md) — Chat de pair-programming
* [mcp-integration.md](mcp-integration.md) — Integración MCP con editores
* [mcp-annotations.md](mcp-annotations.md) — Anotaciones de las herramientas MCP
* [mcp-prompts.md](mcp-prompts.md) — Prompts MCP predefinidos
* [metricas-telemetria.md](metricas-telemetria.md) — Métricas y telemetría local
* [plugins-system.md](plugins-system.md) — Sistema de plugins global
* [map-reduce-diff.md](map-reduce-diff.md) — Map-reduce para diffs gigantes
* [smart-excludes.md](smart-excludes.md) — Optimización de tokens
* [hooks-versioning.md](hooks-versioning.md) — Versionado y auto-sync de hooks
* [git-hooks-locais.md](git-hooks-locais.md) — Guía de git hooks locales
* [linter-regras-customizadas.md](linter-regras-customizadas.md) — Reglas del linter y linters externos
* [guia-regex-gitpr.md](guia-regex-gitpr.md) — Guía de regex para reglas del linter
* [github-ci-linter.md](github-ci-linter.md) — Integración en CI del linter
* [blame-arqueologo.md](blame-arqueologo.md) — Arqueología de código (git blame)
* [issue-tui-help.md](issue-tui-help.md) — Issues estandarizadas y TUI
* [gitpr-issue-option.md](gitpr-issue-option.md) — Opciones de generación de issue
* [issue-by-pr.md](issue-by-pr.md) — Issues retroactivas de Pull Requests existentes (`--pr`)
* [issue-transfer.md](issue-transfer.md) — Transferencia de issue entre repositorios
* [sub-issues.md](sub-issues.md) — Sub-issues nativas de GitHub y limpieza de Project boards
* [issue-autoclose.md](issue-autoclose.md) — Cierre automático de issue (`--close-issue`)
* [commit-message-ia.md](commit-message-ia.md) — Mensajes de commit con IA
* [code-review-ia.md](code-review-ia.md) — Code review con IA
* [review-pr.md](review-pr.md) — Revisión remota de pull request (`gitpr review-pr`)
* [fix-command.md](fix-command.md) — Hallazgos de revisión como parches revisables (`gitpr fix`)
* [split-command.md](split-command.md) — Split de commits atómicos (`gitpr split`)
* [release-notes.md](release-notes.md) — Changelog y notas de release (`gitpr release`)
* [check-ci.md](check-ci.md) — Check unificado de CI (`gitpr check`)
* [risk-scoring.md](risk-scoring.md) — Puntuación local de riesgo (`gitpr risk`)
* [policy-packs.md](policy-packs.md) — Policy packs de calidad compartidos (`gitpr policy`)
* [baseline-suppressions.md](baseline-suppressions.md) — Baseline y supresiones auditables (`gitpr baseline`)
* [mentor-mode.md](mentor-mode.md) — Explicaciones pedagógicas del mentor (`gitpr mentor`)
* [explain-pr.md](explain-pr.md) — Generador de guía para revisores (`gitpr explain`)
* [tests-generate.md](tests-generate.md) — Generación de suites de test con IA (`gitpr tests generate`)
* [suggested-reviewers.md](suggested-reviewers.md) — Revisores sugeridos para pull requests
* [scm-multiforge.md](scm-multiforge.md) — Soporte SCM multi-forge
* [demo.md](demo.md) — Demo guiada (`gitpr demo`)
* [badge.md](badge.md) — Badge de adopción (`gitpr badge`)
* [editor-extension.md](editor-extension.md) — Extensión de editor VS Code
* [marketplace-publishing-guide.md](marketplace-publishing-guide.md) — Publicación de la extensión en el marketplace
* [usage-log.md](usage-log.md) — Log local de uso
* [install-wizard.md](install-wizard.md) — Asistente de setup
* [i18n_explanation.md](i18n_explanation.md) — Motor de i18n
* [github-pat-integration.md](github-pat-integration.md) — Seguridad del GitHub PAT
* [git-status.md](git-status.md) — Listado de estado de archivos no confirmados
* [untracked-files.md](untracked-files.md) — Explicación de archivos no rastreados
* [auto-update.md](auto-update.md) — Auto-updater y bloqueo de update obligatorio
* [version-markers.md](version-markers.md) — Version markers y recursos OTA
* [tutorial/install-from-source.md](tutorial/install-from-source.md) — Instalación desde el código fuente y desbloqueo del gate de update
* [providers-ia.md](providers-ia.md) — Proveedores de IA (Gemini, DeepSeek, Ollama)
* [skill-template.md](skill-template.md) — Sistema de skills y plantillas
* [animated-spinner.md](animated-spinner.md) — Spinner animado y palabras de pensamiento
* [smart-cache.md](smart-cache.md) — Caché local MD5 de prompts
* [secret-scanning.md](secret-scanning.md) — Ruleset de escaneo de secretos integrado
* [sast-bridges.md](sast-bridges.md) — Bridges SAST (Semgrep, Gitleaks, Bandit)
* [testing-and-ci.md](testing-and-ci.md) — Suite de pruebas y workflows de CI

Tutoriales (solo en portugués):

* [github-issue-prompt-com-gh.md](extra/github-issue-prompt-com-gh.md) — Formateo y actualización de issues vía gh CLI
* [como_reverter_commit_git_localmente.md](extra/como_reverter_commit_git_localmente.md) — Reversión de commits localmente
* [testar_sem_usar_pypi.md](extra/testar_sem_usar_pypi.md) — Probar sin gastar una versión en PyPI
* [otimizacao-de-tokens.md](otimizacao-de-tokens.md) — Optimización de tokens en archivos de contexto (.gitpr.*.md)

---
