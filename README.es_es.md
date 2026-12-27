# **GitPR CLI 🚀** — Español

<p align="center">
  <img src="https://raw.githubusercontent.com/natanfiuza/gitpr/main/docs/logo.png" alt="GitPR Logo" width="150">
</p>

<p align="center">
  <a href="https://gitpr.natanfiuza.dev.br/"><img src="https://img.shields.io/badge/GitPR-quality--checked-blue" alt="GitPR"></a>
</p>

GitPR CLI es una herramienta de automatización por línea de comandos que utiliza inteligencia artificial de **Google Gemini**, **DeepSeek** y **Ollama** para analizar tus cambios de código (git diff) o archivos completos. La herramienta genera automáticamente mensajes de commit en el estándar *Conventional Commits*, descripciones detalladas de Pull Request y revisiones profundas de código enfocadas en reducir la deuda técnica.

🌐 **Sitio web:** [gitpr.natanfiuza.dev.br](https://gitpr.natanfiuza.dev.br/) · 📂 **Repositorio:** [https://github.com/gitpr-cli/gitpr.git](https://github.com/gitpr-cli/gitpr.git)

----

## ⚡ **Inicio Rápido**

### **1. Instalación vía PyPI**

Instala GitPR CLI usando `pip`:

```bash
pip install gitpr-cli
```

### **2. Verlo Funcionar (Sin Configuración)**

GitPR incluye un tour guiado sobre un diff de ejemplo. No necesita clave de API, ni repositorio Git, ni conexión:

```bash
gitpr demo
```

> **Tour Guiado:** Seis pantallas recorriendo un ejemplo real — el diff, el mensaje de commit, la revisión de código y la descripción del pull request — con las respuestas grabadas una vez y reproducidas. Usa `--no-tui` para texto plano y `--scenario security-issue` para el otro ejemplo.  
> 📖 **Documentación completa:** [https://gitpr.natanfiuza.dev.br/docs/demo?lang=es](https://gitpr.natanfiuza.dev.br/docs/demo?lang=es)

### **3. Inicialización en un Nuevo Repositorio**

Para inicializar GitPR en la carpeta de un nuevo repositorio, ejecuta:

```bash
gitpr --install
```

> **Configuración Guiada:** Configuración guiada que descarga plantillas de skill, instala Git Hooks, configura MCP para tus editores y verifica la clave de API de tu proveedor de IA.  
> 📖 **Documentación completa:** [https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=es](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=es)

## **🛠️ Tecnologías y Librerías Utilizadas**

Este proyecto fue desarrollado en Python y utiliza las siguientes librerías principales:

* [**Click**](https://click.palletsprojects.com/): Para crear una interfaz de línea de comandos (CLI) robusta y amigable.
* [**Google GenAI**](https://pypi.org/project/google-genai/): SDK oficial para integración directa con la API de Gemini.
* [**OpenAI**](https://pypi.org/project/openai/): Librería utilizada debido a su total compatibilidad con la potente API de **DeepSeek**.
* [**Python-dotenv**](https://pypi.org/project/python-dotenv/): Para la gestión segura de variables de entorno.
* [**Pytest**](https://docs.pytest.org/): Para ejecutar pruebas unitarias de forma simple, colorida y legible en la consola.
* [**Cryptography**](https://cryptography.io/): Para garantizar que tu `GEMINI_API_KEY` se almacene de forma encriptada y segura en disco.
* [**PyYAML**](https://pyyaml.org/): Usado para leer y procesar las reglas personalizadas de análisis estático del archivo `.gitpr.linter.yml`.
* [**Textual**](https://textual.textualize.io/): Potente librería para crear Interfaces Gráficas de Terminal (TUI), usada en el panel interactivo de generación y edición de issues.
* [**Requests**](https://pypi.org/project/requests/): Librería elegante y robusta para peticiones HTTP, usada para comunicarse con la API REST de GitHub.
* [**MCP**](https://pypi.org/project/mcp/): SDK oficial de Python para el Model Context Protocol, permitiendo que GitPR se integre directamente con editores e IDEs con tecnología de IA.

----

## 🧪 Ejecutando Pruebas

Para garantizar que la lógica de captura de Git y la integración con la IA funcionan correctamente, utilizamos pruebas unitarias.

1. Instala las dependencias de prueba (si aún no lo has hecho):
   ```bash
   pipenv install --dev pytest
   ```

2. Ejecuta las pruebas con el comando:
   ```bash
   pipenv run pytest -v
   ```
Pytest detectará automáticamente los archivos dentro de la carpeta `tests/` y mostrará un informe detallado de la ejecución.

----
## **⚙️ Instalación y Configuración**

### **Instalando desde PyPI (Recomendado)**

1. Instala el paquete con pip:
   ```bash
   pip install gitpr-cli
   ```
2. En la primera ejecución, el asistente te guiará:
   ```bash
   $ gitpr
   ```
```bash
🚀 Intelligent PR Automation with AI

🔧 First run detected! Let's configure GitPR CLI.

🔑 Enter your GEMINI_API_KEY:

📄 Default output filename pattern [{branch}_{datetime}_PR_DESC.md]:
```
*Nota: Tu configuración se guardará de forma segura en el archivo `~/.gitpr/.env`.*

*Nota (actualizaciones): GitPR se distribuye exclusivamente a través de PyPI. En cada ejecución comprueba si se ha publicado una versión más nueva y, cuando existe, **bloquea la ejecución** y pide ejecutar `pip install --upgrade gitpr-cli`. Consulta [gitpr.natanfiuza.dev.br/docs/auto-update](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=es).*

> **🔒 Nota de Seguridad:** GitPR CLI usa encriptación simétrica (Fernet). Tu clave API se almacena como un hash en el archivo `.env`, y la clave maestra para desencriptación se genera automáticamente en `~/.gitpr/secret.key`. **Nunca compartas tu archivo secret.key.**

### A Partir del Código Fuente

1. Clona el repositorio: `git clone https://github.com/gitpr-cli/gitpr.git`

2. Entra en la carpeta: `cd gitpr`

3. Instala en modo editable:
```bash
pip install -e .
```
4. Ejecuta: `gitpr`

> ¿Prefieres un entorno aislado? Instala las dependencias con `pipenv install google-genai openai python-dotenv click cryptography` y ejecuta `pipenv run python src/main.py`.
>
> **Nota sobre el portero de actualización:** una instalación desde el código fuente reporta la versión que está en tu checkout, así que un árbol por detrás de la release publicada se detiene al arrancar. Consulta [Instalar GitPR desde el código fuente](docs/tutorial/install-from-source.es_es.md).

## **💻 Cómo Usar**

GitPR tiene un comportamiento predeterminado potente y varias opciones avanzadas para ayudarte en tu día a día como desarrollador.

### **Comportamiento Predeterminado (Pull Request)**
Simplemente ejecuta el comando sin flags en tu terminal:
```bash
gitpr
```
La herramienta se sincronizará con el remoto (`git fetch`), comparará tus cambios con la rama principal remota (ej.: `origin/main`) y generará un archivo Markdown (ej.: `feature-login_20260421110134_PR_DESC.md`) en la raíz de tu proyecto con la sugerencia completa para tu Pull Request.

### **Opciones y Comandos Avanzados**
Puedes pasar las siguientes *flags* para acciones específicas:

* `gitpr demo`: **Tour guiado** sobre un diff de ejemplo que acompaña a la herramienta — el mensaje de commit, la revisión de código y la descripción del pull request, producidos por el pipeline real sobre un ejemplo grabado. No necesita clave de API, ni repositorio Git, ni conexión, lo que lo convierte en lo primero que ejecutar en una máquina nueva. Usa `--scenario <name>` para otro ejemplo, `--lang <code>` para otro idioma, `--no-tui` para texto plano. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/demo?lang=es)
* `gitpr badge`: **Insignia de adopción para tu README.** Imprime el snippet Markdown — `--readme` imprime solo la línea, `--style` elige el estilo de shields.io (`flat`, `flat-square`, `for-the-badge`). No se escribe nada en tu README. Los pull requests publicados llevan una insignia propia, con los recuentos del linter del diff; `GITPR_BADGE=false` la desactiva. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/badge?lang=es)
* `gitpr config`: **Pantalla interactiva de configuración.** Abre una TUI master-detail para ver, editar, buscar y validar todas las configuraciones guardadas en `~/.gitpr/.env` (con cifrado de secretos y validación en tiempo real). 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=es)
* `gitpr release`: **Generador de Changelog y Notas de la Versión.** Analiza los commits desde la versión anterior, los clasifica según Conventional Commits, sugiere un bump semántico de versión, genera un resumen ejecutivo con IA y opcionalmente publica la release en tu forge. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=es)
* `gitpr fix [<finding_id>]`: **Aplicación de parches de revisión y rollback.** Convierte los hallazgos de la última revisión de código (`gitpr -r`) en parches unificados seguros y auditables. Incluye clasificación de seguridad (`safe`, `review_required`, `experimental`), aplicación por lotes con `--all-safe`, confirmación con `--force` y rollback con `--rollback <patch-id>`. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=es)
* `gitpr split`: **Divisor de commits atómicos.** Lee cambios no commiteados en el árbol de trabajo, agrupa hunks por intención usando IA y propone commits atómicos ordenados sin alterar el contenido de tus archivos (`--dry-run`, `--apply`). 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=es)
* `gitpr tests generate`: **Generación de suite de pruebas con IA.** Analiza tu diff, un archivo objetivo (`--file`) o un hallazgo de revisión (`--finding`) y genera suites de pruebas completas y ejecutables (soporta pytest, jest, vitest, phpunit, pest). Usa `--apply` para guardar en disco. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/tests-generate?lang=es)
* `gitpr mentor [<finding_id>]`: **Explicaciones Pedagógicas (Modo Mentor Júnior).** Desglosa los hallazgos de la revisión de código con contexto educativo ("por qué importa esto", analogía del mundo real, preguntas guiadas y conclusión clave) para fomentar el aprendizaje y la mentoría de desarrolladores. Funciona de forma independiente sobre la última revisión o con `--finding <id>`. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=es)
* `gitpr explain`: **Generador de la Guía del Revisor.** Genera un resumen conciso que explica qué cambió, por qué cambió, dónde deben enfocarse los revisores y riesgos potenciales de regresión. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=es)
* `gitpr review-pr <pr_number>`: **Revisión de Pull Request Remoto.** Obtiene y revisa un pull request abierto directamente en la forge (GitHub, GitLab, Bitbucket, Azure DevOps) sin necesidad de checkout local de la rama. Usa `--post-comment` para publicar la revisión como comentario en la PR. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=es)
* `gitpr risk`: **Puntuación de Riesgo Local para Diffs.** Calcula una puntuación de riesgo determinista y explicable (0.0 a 100.0) e insignia (`LOW 🟢`, `MEDIUM 🟡`, `HIGH 🟠`, `CRITICAL 🔴`) mediante señales locales del repositorio (rutas críticas, pruebas faltantes, migraciones, historial de bugs y hallazgos estáticos). Usa `--file <ruta>`, `--format json`, `--base <ref>` o `--no-history`. Automáticamente incluido en revisiones de código (`GITPR_RISK_INCLUDE_IN_REVIEW=true`). 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=es)
* `gitpr policy`: **Política de calidad compartida por el repositorio.** Adopta un **Policy Pack** YAML versionable — skills de revisión, reglas de linter, overrides de severidad, rutas críticas, pesos de riesgo y convenciones de PR/commit — y registra la elección en `.gitpr/policy.lock.yml`, así que la revisión, el linter y la puntuación de riesgo pasan a ejecutarse bajo la misma política, con un checksum por pack. `list`, `validate`, `show`, `use`, `init`, `install`, `off`. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=es)
* `gitpr baseline`: **Baseline y supresiones auditables para la adopción en legado.** Registra en `.gitpr/baseline.json` los hallazgos que el repositorio ya tiene, así que cada ejecución clasifica cada hallazgo como `new`, `existing`, `resolved`, `ignored` o `accepted_debt` — y **solo `new` bloquea**. Toda supresión lleva un motivo, y la deuda aceptada lleva un responsable y un plazo opcional. `create`, `show`, `validate`, `update`, `suppress`, `unsuppress`. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=es)
* `gitpr check`: **Comando unificado de verificación para CI.** Consolida linter estático, detección de secretos, puentes SAST externos (Semgrep, Gitleaks, Bandit), revisión de código con IA opcional, puntuación de riesgo y baseline en un único comando de pipeline. Genera artefactos en **SARIF 2.1.0**, **JSON** o **JUnit XML** con códigos de salida deterministas (`0`, `1`, `2`). 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/check-ci?lang=es)
* `gitpr metrics`: **Registro local de uso y panel de métricas.** Registra una fila por comando ejecutado en un registro SQLite local y lo lee de vuelta: `export` (CSV/JSON), `bundle`, `merge`, `dashboard` (TUI con gráficos ASCII), `migrate`, `prune`, `purge`. Los costes usan una tabla USD integrada, sobrescribible por modelo vía `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=es)
* `-c` o `--commit`: Ejecuta un `git diff` local y muestra **solo el mensaje de commit sugerido**.
* `-r` o `--review`: Realiza un **Code Review** detallado de los cambios locales.
* `-f` o `--fullreview`: Realiza un **Code Review Completo** analizando todos los cambios desde la rama remota.
* `-i <archivo>` o `--input <archivo>`: **Auditoria Completa de Archivo.** Debe usarse junto con `-r` o `-f`; ignora el historial git y hace un Code Review del archivo completo. Excelente para actuar como consultor en refactorización de código legacy.
* `--provider <gemini|deepseek|ollama>`: Fuerza el uso de una IA específica solo para esta ejecución, ignorando la predeterminada guardada en `.env`.
* `--lang <código>`: Fuerza el idioma de la interfaz para esta ejecución (ej.: `en_us`, `es_es`). Sobrescribe el `GITPR_LANG` del `.env` sin persistir el cambio.
* `-ch` o `--chat`: Abre el **Chat Interactivo de Pair Programming** — un terminal TUI donde la IA ve tu diff actual y mantiene una conversación contextual. Dispone de memoria por rama, comandos slash (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patching (F5), actualización de diff (F2) y exportación de sesión (F6).
* `-l` o `--linter`: Ejecuta **solo el linter estático local** (sin llamadas a IA). Ideal para usar en pipelines de CI/CD para bloquear código no conforme.
* `--status`: Lista cambios de archivos no commiteados categorizados como **nuevos**, **modificados** y **eliminados** — rápido, sin IA, sin red. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=es)
* `--no-unstaged-check`: Omite la verificación de archivos unstaged antes del procesamiento de IA para una sola ejecución. Equivalente a `GITPR_SKIP_UNSTAGED_CHECK=true` para una ejecución. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=es)
* `--no-suggest-reviewers`: Desactiva el cálculo de sugerencia automática de revisores en el publicador de PR (predeterminado ACTIVADO). 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=es)
* `--explain`: Incluye la sección Guía del Revisor ("Explain my PR") en la descripción del Pull Request. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=es)
* `--init`: **Asistente interactivo de forges SCM.** Detecta la forge del repositorio (GitHub, GitLab, Bitbucket Cloud, Azure DevOps), configura el proveedor y guarda el token de acceso de forma cifrada. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=es)
* `--linter-setup`: **Asistente interactivo de linters externos.** Guía la instalación y configuración de linters externos (ESLint, PHPCS, Stylelint) como bridge vía Checkstyle XML. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=es)
* `--mcp`: Inicia GitPR como un **servidor MCP** (Model Context Protocol) en transporte stdio. Permite la integración con VS Code, Cursor, Claude Desktop y otros editores compatibles con MCP — exponiendo todas las capacidades de IA de GitPR como herramientas directamente dentro de tu IDE. También disponible como comando independiente `gitpr-mcp`.
* `--plugins`: Lista todos los **plugins instalados globalmente** — paquetes de linter personalizados de `~/.gitpr/plugins/linter/` y plantillas de prompt MCP de `~/.gitpr/plugins/prompts/`. Estos plugins se aplican a todos tus proyectos sin duplicación. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/plugins-system?lang=es)
* `--install`: **Asistente de Configuración Interactivo.** Ejecuta una configuración guiada en 4 pasos: descarga skill templates, instala Git Hooks, configura MCP para los editores detectados y verifica/solicita tu clave de API del proveedor de IA. Cada paso pide confirmación antes de continuar.
* `-ih` o `--installhooks`: Instala automáticamente **Git Hooks locales** (`pre-commit` y `prepare-commit-msg`) en tu repositorio.
* `-s` o `--skill`: Crea los archivos de plantilla de contexto de IA (`.gitpr.commit.md`, `.gitpr.pr.md`, `.gitpr.review.md`, `.gitpr.filereview.md`, `.gitpr.issue.md`, `.gitpr.blame.md`) y el Linter (`.gitpr.linter.yml`) en `.gitpr/skill/`.
* `-is` o `--issue`: Genera automáticamente un borrador de una **Issue estandarizada** y abre una interfaz interactiva (TUI) para edición o envío directo vía API REST. Esta funcionalidad tiene **4 motores de contexto** según la combinación de comandos:
  * **Issue de Código Nuevo (`gitpr -is`):** Lee el `git diff` actual. **Por qué usar:** Ideal para documentar rápidamente la tarea que acabas de programar, antes de hacer commit.
  * **Issue de Épico/Release (`gitpr -is -ht`):** Lee el historial completo de la rama actual (Git Log + Caché de PR). **Por qué usar:** Ideal para generar documentación consolidada de un release completo o de una *feature* grande que llevó varios días/commits completar.
  * **Issue de Deuda Técnica/Arqueológica (`gitpr -is -b archivo:líneas`):** Lee la línea de tiempo de una regla de negocio específica. **Por qué usar:** Ideal para documentar deuda técnica, explicando cómo un bloque de código legacy evolucionó y por qué necesita ser refactorizado.
  * **Issue Retroactiva de Pull Request (`gitpr -is --pr [número]`):** Lee un pull request existente (metadatos, descripción y diff), con selector interactivo cuando se omite el número. **Por qué usar:** Ideal para documentar retroactivamente un pull request que ya está abierto o fusionado. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=es)
* `-is --parent <N|URL>` / `--remove-from-projects`: **Sub-issues nativas de GitHub y limpieza de tableros de proyectos.** Modificadores de `--issue` (no pueden usarse solos): `--parent` (número de la issue, `#N`, o URL de issue de GitHub — incluida una issue de otro repositorio, en cuyo caso la pregunta de transferencia se omite) vincula la issue creada como sub-issue nativa de GitHub vía GraphQL `addSubIssue`; `--remove-from-projects` la elimina de todos los tableros GitHub Projects v2 donde se añadió automáticamente. Ambos pasos se ejecutan de forma independiente y degradan de forma controlada en las demás forges. Activa la pregunta en el formulario con el interruptor **Preguntar si Crear como Sub-issue** en `gitpr config` → **Issue** (`issue.sub_issue_enabled` en `.gitpr/conf/gitpr.config.yml`, fallback global `GITPR_ISSUE_SUBISSUE`). 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=es)
* **Transferencia de Issue entre Repositorios:** Después de crear una issue con `gitpr -is`, ofrece opcionalmente transferirla a otro repositorio de la misma forge (GitHub y GitLab). Opt-in por repositorio vía `issue.transfer_enabled` en `.gitpr/conf/gitpr.config.yml` (o `gitpr config` → **Issue**), con `GITPR_ISSUE_TRANSFER` como fallback global. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=es)
* `--close-issue` / `--no-close-issue`: Controlan el **cierre automático de la issue**. Después de que `gitpr -is` cree una issue en GitHub, la siguiente ejecución de `gitpr` ofrece añadir `close #N` a la descripción del Pull Request — el registro se guarda en `.gitpr/conf/github.yml`, que GitPR añade a `.gitignore` automáticamente. `--close-issue` acepta sin preguntar, `--no-close-issue` omite la comprobación en esa ejecución y `GITPR_ISSUE_AUTOCLOSE=false` desactiva la funcionalidad. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=es)
* **Publicador de PR (predeterminado):** Ejecutar `gitpr` genera la descripción del PR con IA, guarda el archivo `.md` en `.gitpr/reports/pr_desc/` y abre una interfaz interactiva en el terminal (TUI) para revisar, editar y publicar el Pull Request directamente en GitHub, GitLab, Bitbucket o Azure DevOps vía REST API. Antes de la generación, detecta archivos sin commitear (*unstaged*), calcula revisores sugeridos y ofrece un modal para gestionarlos. Usa `--no-publish` para guardar solo el archivo del PR localmente sin abrir el publicador, o `--no-edit` para hacer auto-commit de los cambios pendientes (con validación de lint), auto-push y publicar inmediatamente — con manejo de actualizaciones de PR existentes, auto-merge opcional y retroalimentación clara de error cuando ocurren conflictos de merge. Usa `--base <branch>` para cambiar la rama de destino. 📖 [Documentación completa](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=es)
* `-h` o `--help`: Muestra la ayuda general con todas las opciones. Úsalo junto con otra flag para **ayuda contextual** (ej.: `gitpr -h --issue`, `gitpr -h --linter`) con un enlace directo a la documentación detallada de cada funcionalidad.
* `-u` o `--update`: Comprueba en PyPI la versión más reciente de GitPR y muestra cómo actualizarla (Auto-Updater).

> **⚙️ Nota Técnica (--hook):** GitPR tiene una flag oculta `--hook <archivo>` que se activa exclusivamente por el sistema de Git Hooks en segundo plano. Permite que la IA inyecte el mensaje sugerido directamente en el archivo temporal de Git, sin contaminar tu terminal.
>
> **⚙️ Nota Técnica (--pre-save):** GitPR tiene una flag oculta de debug `--pre-save` que puede combinarse con cualquier comando de IA (ej.: `gitpr -c --pre-save`). Antes de cada llamada a la IA, guarda el payload completo que se enviará al modelo (system instruction + prompt + contadores de caracteres) en un archivo `_{accion}-{fechahora}.json` en la carpeta actual, y luego continúa normalmente. Útil para inspeccionar prompts muy grandes. Nota: cuando la respuesta proviene de la caché local, no se realiza ninguna llamada y no se genera ningún archivo.

### 📦 Diffs Enormes (Map-Reduce)

Cuando el diff es demasiado grande para una sola llamada a la IA (por encima de ~90 mil tokens estimados), GitPR lo divide automáticamente en lotes por archivo, pide a la IA un resumen técnico de cada parte (Map) y unifica todo en el mensaje de commit, review o descripción de PR final (Reduce). Sin flags — se activa bajo demanda y muestra el progreso en la consola.

📚 Documentación completa: [gitpr.natanfiuza.dev.br/docs/map-reduce-diff](https://gitpr.natanfiuza.dev.br/docs/map-reduce-diff?lang=es)

## 🛡️ Linter Local (Análisis Estático y Seguridad)

GitPR CLI te permite definir reglas estrictas que se validarán instantáneamente durante `--review` o `--fullreview`, sin depender de IA. Esto es ideal para evitar que errores comunes (como `console.log` o IPs de prueba) lleguen al repositorio.

### Cómo configurar `.gitpr.linter.yml`:
Al ejecutar `gitpr --skill`, se generará una plantilla. Puedes configurar reglas usando Expresiones Regulares (Regex):

```yaml
rules:
  - name: "check-localhost"
    extensions: ["js", "php"] # Extensiones a validar
    regex: 'http(s)?://(localhost|127\.0\.0\.1)' # Qué buscar
    message: "🚨 Localhost usage detected in file {file_name}"
    ignore_comments: true # Ignora si la línea está comentada
    ignore_paths: # Carpetas o archivos ignorados (acepta *)
      - "vendor/*"
      - "node_modules/*"
```

El Linter analiza solo las **líneas añadidas** en tu `git diff`, garantizando una ejecución enfocada y extremadamente rápida. Si hay violaciones, aparecerán resaltadas en la parte superior de tu archivo de review.

### Linters Externos y Bridges SAST (Bridge vía Checkstyle)

Si tu proyecto ya usa herramientas como ESLint, PHP_CodeSniffer, Stylelint, Semgrep, Gitleaks o Bandit, GitPR puede actuar como bridge — ejecutándolas en segundo plano y filtrando errores **solo de las líneas que cambiaste** en tu diff actual. Cualquier linter o escáner SAST que emita informes en formato `checkstyle` es compatible. Además, GitPR incluye reglas integradas de escaneo de secretos (secret scanning) para detectar claves de API, tokens y credenciales filtradas antes de que salgan de tu equipo.

En lugar de configurar el YAML manualmente, usa el asistente interactivo:

```bash
gitpr --linter-setup
```

El asistente muestra presets preconfigurados (PHPCS, ESLint, Stylelint — controlados remotamente vía `templates/gitpr.linter-presets.json`), te guía con el comando de instalación nativa (ej.: `npm install --save-dev eslint`) e inyecta el bloque `external_linters` correcto en tu `.gitpr.linter.yml`.

Cada ejecución — manual vía `--linter` o automática antes de los commits — consolida las Reglas Regex, Reglas de Seguridad Integradas y Linters Externos en un único informe Markdown guardado en `.gitpr/reports/linter/` (personalizable vía `OUTPUT_FILE_NAME_LINTER`). El informe se genera solo cuando hay infracciones — las ejecuciones limpias no crean archivos.

## ⚡ Puntuación de Riesgo Local (gitpr risk)

GitPR calcula una puntuación de riesgo local, determinista y explicable (de `0.0` a `100.0`) para archivos modificados individualmente y para el pull request en su conjunto. No requiere llamadas de red, consume cero tokens de IA y evalúa señales del repositorio y de Git sin conexión:

* **Rutas Críticas y Seguridad (`+25`):** Autenticación, facturación, credenciales y módulos operativos sensibles.
* **Base de Datos e Infraestructura (`+20`):** Migraciones, definiciones de esquema, flujos de CI/CD, Docker y configuraciones Kubernetes.
* **Pruebas Faltantes (`+15`):** Código de producción ejecutable modificado sin cambios correspondientes en pruebas en el diff.
* **Señales de Historial (`+10` a `+20`):** Archivos asociados con correcciones de bugs recientes, reversiones o alta rotación de commits.
* **Hallazgos:** Hallazgos bloqueantes (`+25`) o críticos (`+15`) reportados por linters estáticos o escáneres de secretos.
* **Presencia de Pruebas (`-10`):** Crédito mitigante cuando se añaden o modifican archivos de prueba junto con el código.

### Niveles de Riesgo e Insignias

| Nivel | Rango de Puntuación | Insignia | Significado |
|---|---|---|---|
| **LOW** | 0.0 – 24.0 | `LOW 🟢` | Cambios rutinarios con baja probabilidad de regresión |
| **MEDIUM** | 25.0 – 49.0 | `MEDIUM 🟡` | Cambios moderados que requieren vigilancia normal en revisión |
| **HIGH** | 50.0 – 79.0 | `HIGH 🟠` | Cambios significativos en áreas críticas o sin pruebas suficientes |
| **CRITICAL** | 80.0 – 100.0 | `CRITICAL 🔴` | Alta exposición a regresiones, bloqueadores o impacto arquitectónico sensible |

### Fórmula de Agregación (50 / 30 / 20)

La puntuación agregada de la PR combina:
* **50%**: Puntuación máxima del archivo individual
* **30%**: Promedio ponderado de puntuaciones por líneas modificadas
* **20%**: Puntuación de evidencias críticas agregadas

### Integración con Revisiones

Cuando está habilitado (`GITPR_RISK_INCLUDE_IN_REVIEW=true` en `~/.gitpr/.env`), GitPR adjunta automáticamente una sección `## ⚡ Evaluación de Riesgo` a los informes de revisión generados (`-r`, `-f`, `gitpr review-pr`) y enfoca el prompt de revisión de la IA hacia las áreas críticas.

```bash
gitpr risk                        # Calcula el riesgo para el diff actual
gitpr risk --file src/auth.py     # Descompone el riesgo de un archivo específico
gitpr risk --format json          # Salida JSON para pipelines de CI/CD
gitpr risk --base main            # Evalúa respecto a una referencia git explícita
```

📖 **Documentación completa:** [gitpr.natanfiuza.dev.br/docs/risk-scoring](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=es)

## 🧾 Adopción en legado: baseline y supresiones auditables (gitpr baseline)

Adoptar GitPR en un repositorio que ya carga cientos de hallazgos es el momento en que la herramienta resulta menos útil: el portón falla en problemas que nadie introdujo en este cambio, y las alternativas son apagarlo o gastar un sprint corrigiendo código que nadie está tocando. Un **baseline** es el registro de lo que el repositorio ya tiene, commiteado en Git, para que cada ejecución clasifique lo que encuentra en lugar de partir de cero.

```bash
gitpr baseline create                    # Registra los hallazgos del diff actual
gitpr baseline show                      # Los hallazgos, las decisiones y los recuentos
gitpr baseline validate                  # Todo defecto del archivo — exit 1 en cualquiera
gitpr baseline update                    # Registra el diff de hoy de nuevo, conservando decisiones
gitpr baseline suppress <id> --reason "…"    # Una decisión sobre un hallazgo
gitpr baseline unsuppress <id>           # Deshace una decisión
```

Una supresión no es un filtro silencioso: lleva un **motivo**, un autor y una fecha, y la deuda aceptada lleva un **responsable** y un **plazo** opcional. `--scope finding|line|file|rule` amplía una decisión más allá de un hallazgo, y todo lo más amplio que un hallazgo vive en `.gitpr/baseline.overrides.yml`, donde se revisa junto con el código. Un checksum sobre el registro detecta una edición hecha fuera de GitPR — `gitpr baseline validate` nombra la divergencia en lugar de aplicar el archivo. Un **Policy Pack** puede llevar un bloque `baseline:` propio, aplicado en memoria y atribuido al pack.

Cuatro variables en `~/.gitpr/.env`, también editables desde `gitpr config` en la sección **Baseline**:

| Clave | Por defecto | Efecto |
|---|---|---|
| `GITPR_BASELINE_ENABLED` | `true` | `false` → ninguna ejecución lee el baseline: el comportamiento de todas las versiones anteriores, byte a byte |
| `GITPR_BASELINE_PATH` | *(vacío)* | `.gitpr/baseline.json`; una ruta relativa se resuelve desde la raíz del repositorio |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` | Un checksum divergente vuelve el registro inutilizable: los flujos que bloquean lo rechazan y salen con código distinto de cero |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` | `false` → `.gitpr/baseline.overrides.yml` no se lee |

Solo un hallazgo de nivel `error` con status `new` sale con código distinto de cero, y solo los hallazgos `new` puntúan en el riesgo — todo lo demás llega al informe de riesgo como evidencia de cero puntos con su status. El baseline nunca se envía a la IA, y ninguna entrada guarda código ni secreto: el archivo se commitea, así que solo se conserva un digest de la línea ofensora.

📖 **Documentación completa:** [gitpr.natanfiuza.dev.br/docs/baseline-suppressions](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=es)

## 🤝 Firma de Coautoría

Todos los mensajes de commit generados por GitPR incluyen automáticamente el trailer de coautoría:

```text
Co-Authored-By: Gitpr-cli <gitpr@natanfiuza.dev.br>
```

El trailer se añade programáticamente (nunca por la IA) en todos los flujos: sugerencia en consola (`gitpr -c`), hook `prepare-commit-msg`, auto-commit (`--no-edit`), TUI de publicación de PR y la herramienta MCP `generate_commit_message`. Es idempotente — nunca se duplica cuando el mensaje ya lo contiene — y permanece oculto en la pantalla de edición de la TUI, inyectándose solo al ejecutar el commit.

📖 **Documentación completa:** [gitpr.natanfiuza.dev.br/docs/commit-message-ia](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=es)

## 🏷️ Insignia de Pull Request

Todo pull request que GitPR publica lleva una insignia al pie del cuerpo, con lo que el linter local contó en ese diff:

```text
GitPR | 0 errors · 2 warnings
```

Se arma con una medición real, nunca con una afirmación: rojo cuando hay un hallazgo bloqueante, amarillo para el aviso, verde cuando las reglas no encontraron nada — y **ninguna insignia cuando no hay reglas de linter configuradas**, porque una insignia verde sobre un diff que nadie revisó diría algo que GitPR no puede sostener. Viene activada por defecto; `GITPR_BADGE=false` la desactiva, y `gitpr --skill` es lo que le da reglas que contar.

Para tu propio README hay una insignia estática. `gitpr badge --readme` imprime la línea y no escribe nada — pegarla es decisión tuya:

[![GitPR](https://img.shields.io/badge/GitPR-quality--checked-blue)](https://gitpr.natanfiuza.dev.br/)

📖 **Documentación completa:** [gitpr.natanfiuza.dev.br/docs/badge](https://gitpr.natanfiuza.dev.br/docs/badge?lang=es)

## 🔗 Cierre Automático de la Issue (--close-issue)

`gitpr -is` crea una issue, y el Pull Request es donde se cierra. Esta funcionalidad lleva el número de un punto al otro: cuando `F3` crea la issue en GitHub, GitPR la registra en `.gitpr/conf/github.yml` (añadido a `.gitignore` automáticamente) — una issue a la vez, la última gana.

En la siguiente ejecución de `gitpr`, antes de generar la descripción, GitPR comprueba la issue registrada en GitHub. Mientras siga abierta, ofrece añadir `close #N` al cuerpo del Pull Request; la línea pasa a ser un párrafo propio al final y nunca se duplica. El merge del Pull Request cierra entonces la issue automáticamente.

| Flag / configuración | Efecto |
|---|---|
| `--close-issue` | Añade la línea sin preguntar (la issue se sigue comprobando) |
| `--no-close-issue` | Omite la comprobación en esta ejecución — no se lee ningún registro ni se hace ninguna llamada al forge |
| `GITPR_ISSUE_AUTOCLOSE=false` | Desactiva la funcionalidad en todas las ejecuciones; `--close-issue` no la reactiva |
| `GITPR_ISSUE_AUTOCLOSE_TIMEOUT` | Segundos de espera del forge al comprobar la issue (predeterminado `5`) |

Solo GitHub; los otros forges omiten la funcionalidad en silencio. Una ejecución sin terminal no pregunta — usa `--close-issue` para participar. El registro sobrevive a una publicación fallida o cancelada y solo se borra después de que el cuerpo llegue al forge; una issue cerrada, eliminada o un número de pull request se olvidan solos, y un registro de otro repositorio se ignora y se conserva.

📖 **Documentación completa:** [gitpr.natanfiuza.dev.br/docs/issue-autoclose](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=es)

## 🧠 Arquitectura Multi-Modelo (IA Agnóstica)

GitPR no está atado a una única Inteligencia Artificial. Durante la configuración inicial, el usuario puede elegir su motor predeterminado. Actualmente ofrecemos soporte para:
* **Google Gemini** (Predeterminado: `gemini-pro-latest`)
* **DeepSeek** (Predeterminado: `deepseek-v4-pro`)
* **Ollama** (Local) — ejecuta modelos localmente sin internet, totalmente compatible con el formato de la API OpenAI

Puedes alternar dinámicamente los modelos configurando las variables `GEMINI_API_MODEL_PRIMARY` o `DEEPSEEK_API_MODEL_PRIMARY` en tu archivo `~/.gitpr/.env`, o alternar en tiempo real usando la flag `--provider`.

## 🎯 Sistema de "Skills" Personalizables (Prompt Engineering)

En lugar de ocultar instrucciones de IA en el código fuente, GitPR usa archivos Markdown locales que actúan como *System Instructions*. Al ejecutar `gitpr -s`, se generan los siguientes archivos en `.gitpr/skill/` para personalizar la "persona" de la IA según las reglas de negocio de tu empresa:

* `.gitpr.commit.md`: Reglas para generar mensajes de commit cortos.
* `.gitpr.pr.md`: Estructura de temas obligatoria para la descripción del Pull Request.
* `.gitpr.review.md`: Define el enfoque arquitectónico (ej.: SOLID, Clean Code) para el análisis del diff.
* `.gitpr.filereview.md`: Define reglas estrictas de cohesión y acoplamiento para la auditoría completa de archivos (usado con `--input`).
* `.gitpr.issue.md`: Define la estructura y el nivel de detalle necesarios para generar Issues estandarizadas (usado con `--issue`).
* `.gitpr.blame.md`: Define el enfoque del análisis arqueológico para el rastreo de código legacy (usado con `--blame`).

## 🌐 Internacionalización (i18n)

GitPR detecta automáticamente el idioma de tu sistema y muestra los mensajes en tu idioma nativo. El sistema i18n está inspirado en el **helper `__()` de Laravel**:

* **Detección automática:** En la primera ejecución, GitPR detecta el idioma del SO y lo guarda en `~/.gitpr/.env` (`GITPR_LANG`).
* **Archivos de traducción:** Los paquetes de idioma se descargan automáticamente del repositorio oficial a `~/.gitpr/langs/`.
* **5 idiomas:** Inglés, Portugués (Brasil), Portugués (Portugal), Español y Francés. Los paquetes están versionados (`__lang_version__`) y se actualizan automáticamente (OTA) cuando se publica una nueva versión de traducciones.
* **Fallback en inglés:** Si falta una traducción, el texto en inglés se muestra directamente.
* **API del desarrollador:** Usa `from src.i18n import __` y envuelve todas las cadenas de interfaz con `__("Tu texto aquí")`.
* **Placeholders:** Soporta parámetros con nombre — `__("Descargando {file}...", file="template.md")`.

Para forzar un idioma específico, define `GITPR_LANG=es_es` o `GITPR_LANG=en` en `~/.gitpr/.env`.

> 📖 **Guía completa del desarrollador:** [gitpr.natanfiuza.dev.br/docs/i18n_explanation](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=es) — arquitectura, patrones de uso, precauciones con import circular y cómo añadir nuevos idiomas.

## 🔄 Versionado y Sincronización Automática de Scripts de Hooks

GitPR incluye un sistema automático de versionado para scripts de Git hooks (`pre-commit`, `prepare-commit-msg`, `pre-push`, `post-checkout`, `post-merge`). Cada vez que ejecutas `gitpr`, el sistema verifica silenciosamente si tus hooks instalados coinciden con la última versión y los actualiza automáticamente si es necesario — todo respetando tu preferencia de idioma.

**Cómo funciona:**
1. Lee `SCRIPTS_VERSION` y `SCRIPTS_INSTALLED_LANG` desde `~/.gitpr/.env`
2. Compara con la última versión (`__scripts_version__`) incluida en tu release de GitPR, y con el idioma que pediste (`SCRIPTS_LANG`, vacío = seguir el idioma de la interfaz)
3. Si las versiones o el idioma difieren → descarga y actualiza los hooks automáticamente
4. Si todo coincide → omite completamente (lectura única del `.env`, cero E/S de red)

**Ejemplo:**
```bash
# Primera ejecución — sin hooks instalados aún
$ gitpr --installhooks
📥 Descargando pre-commit...
📥 Descargando prepare-commit-msg...
✅ ¡Scripts sincronizados con éxito!

# Ejecuciones siguientes — verificaciones silenciosas
$ gitpr  # (sin salida = hooks están actualizados)
```

El sistema soporta **5 idiomas**: Inglés (predeterminado), Portugués (Brasil), Portugués (Portugal), Francés y Español. Los scripts son thin shims — la lógica real reside en el CLI, por lo que incluso hooks ligeramente desactualizados siguen funcionando correctamente.

📚 [Documentación Completa](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=es)

## 🔌 Integración MCP (Model Context Protocol)

GitPR puede ejecutarse como un **servidor MCP**, exponiendo sus capacidades con IA como herramientas que el asistente de IA de tu editor puede invocar directamente — sin necesidad de terminal. Esto permite un flujo de trabajo totalmente integrado donde puedes generar mensajes de commit, revisar código, ejecutar linters, rastrear orígenes de código y crear issues sin salir de tu IDE.

### Editores Compatibles

| Editor | Archivo de Configuración |
| ------ | ------------------------ |
| **VS Code** | `.vscode/mcp.json` |
| **Cursor** | `.cursor/mcp.json` |
| **Claude Code** | `.mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Zed** | `settings.json` |

### Configuración Rápida

Usa el instalador integrado para configurar tu editor automáticamente:

```bash
gitpr-mcp --install vscode    # Crea .vscode/mcp.json
gitpr-mcp --install cursor      # Crea .cursor/mcp.json
gitpr-mcp --install claude-code # Crea .mcp.json
gitpr-mcp --install claude      # Actualiza config de Claude Desktop
gitpr-mcp --install zed         # Actualiza config de Zed
gitpr-mcp --install auto      # Auto-detectar e instalar para todos
```

El instalador crea el directorio de config si es necesario, fusiona con cualquier
config existente (nunca sobrescribe otros servidores) y es seguro ejecutarlo
múltiples veces.

> La configuración manual también está soportada — consulta [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=es)
> para el formato JSON de cada editor.

Una vez configurado, usa lenguaje natural en el chat de IA de tu editor:

   * *"Revisa mis cambios actuales"* → llama a `review_code`
   * *"Genera un mensaje de commit"* → llama a `generate_commit_message`
   * *"Crea una descripción de PR"* → llama a `generate_pr_description`
   * *"Ejecuta el linter en mi diff"* → llama a `run_linter`

### Herramientas MCP Disponibles

| Herramienta | Descripción |
| ----------- | ----------- |
| `get_git_context` | Rama actual, nombre del repositorio y URL del remote |
| `analyze_diff` | Diff git de los cambios no commiteados |
| `get_full_diff` | Diff completo contra origin/main |
| `generate_commit_message` | Mensaje Conventional Commits generado por IA |
| `review_code` | Code review con IA de los cambios locales |
| `full_review` | Code review con IA de todos los cambios desde origin/main |
| `generate_pr_description` | Descripción completa de PR (título + cuerpo) |
| `run_linter` | Linter estático basado en `.gitpr.linter.yml` |
| `analyze_blame` | Git blame + clasificación por IA |
| `generate_issue` | Issue estructurada a partir de diff, historial o blame |
| `list_unstaged_files` | Cambios no commiteados categorizados (nuevos/modificados/eliminados) |
| `analyze_unstaged_diff` | Diff solo unstaged (working tree vs index) |
| `list_fix_candidates` | Candidatos de corrección de la última revisión: patch, clasificación, id (solo lectura) |
| `review_remote_pr` | Revisión con IA de un pull request ya abierto en la forge, obtenido por número (solo lectura) |
| `run_check` | Puerta de calidad estructurada para CI/Editor devolviendo hallazgos normalizados y estado |
| `publish_pull_request` | Publica o actualiza un Pull Request en la forge remota a partir de título y cuerpo |
| `get_baseline_status` | Resumen de la baseline técnica: recuentos por estado, reglas principales, deuda suprimida y aceptada con responsables y plazos, deuda atrasada y estado del checksum (solo lectura) |
| `get_usage_metrics` | Registro local de uso en una ventana: ejecuciones, coste por modelo, módulos tocados, proveedores y tasas de calidad (solo lectura) |

### Invocación Directa por CLI

Todas las herramientas MCP de GitPR pueden invocarse directamente desde el terminal sin iniciar el servidor stdio:

```bash
# Listar todas las herramientas disponibles con sus firmas
gitpr-mcp --tool

# Invocar una herramienta específica
gitpr-mcp --tool get_git_context
gitpr-mcp --tool review_code
gitpr-mcp --tool generate_commit_message --tool-args '{"diff_text":"..."}'
gitpr-mcp --tool analyze_blame --tool-args '{"file_path":"src/main.py","start_line":"270","end_line":"284"}'
```

Ideal para scripts, pipelines de CI/CD y consultas puntuales donde no necesitas un servidor MCP persistente. La salida JSON va a stdout; todos los mensajes de diagnóstico van a stderr — seguro para pipe.

📖 **Documentación completa:** [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=es) — disponible en 5 idiomas (EN, PT-BR, PT-PT, ES, FR).

> 🧩 **Extensión Oficial para VS Code y Cursor** — ¿Prefieres comandos nativos en el editor, botones en la barra de Source Control y diagnósticos inline en la pestaña `Problems`? Instala la extensión thin-client en [`extensions/vscode/`](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=es), impulsada por `gitpr-mcp`.

> 💬 **MCP Prompts** — GitPR también expone 7 plantillas de mensaje predefinidas (prompts) para flujos comunes como "Revisar PR", "Generar Mensaje de Commit" y "Crear Issue desde el Diff". Consulta la [guía de MCP Prompts](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=es) para la lista completa.

## 🎯 Smart Excludes (Optimización de Tokens)

GitPR elimina automáticamente los archivos que no son código de tu `git diff` antes de enviarlos a la IA — reduciendo el consumo de tokens y los costes de API sin necesidad de configuración.

**Dos capas de exclusiones:**
- **Lockfiles y archivos generados:** `package-lock.json`, `*.min.js`, `*.map`, `*.pyc`, `*.svg` y más de 30 otros patrones definidos en [`gitpr.smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.smart-excludes.json)
- **Documentación en prosa:** `*.md`, `*.txt`, `*.rst`, `*.adoc`, `*.tex` y más de 20 otras extensiones definidas en [`gitpr.docs-smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.docs-smart-excludes.json)

**Seguimiento de documentación:** Aunque el contenido de la documentación se excluye del diff, GitPR sigue informando a la IA sobre _qué_ archivos de documentación se modificaron, inyectando sus rutas como metadatos en las instrucciones del sistema. La IA tiene contexto completo sobre las actualizaciones de documentación sin consumir tokens con su contenido.

**Beneficios:**
- ✅ Hasta un **98% de reducción de tokens** en ramas con mucha documentación
- ✅ **Respuestas más rápidas de la IA** — menos texto que procesar por llamada
- ✅ **Análisis de mayor calidad** — la IA se centra en los cambios de código, no en el markup
- ✅ **Configuración cero** — funciona automáticamente en cada ejecución, gestionado remotamente

**Configuración local del proyecto:** Cada proyecto puede definir exclusiones adicionales en `.gitpr/conf/gitpr.smart-excludes.json`. El archivo se crea automáticamente en la primera ejecución y se fusiona con la lista global en tiempo de ejecución:

```json
{
  "_comment": "Exclusiones específicas del proyecto.",
  "excludes": [
    "dist/",
    "*.pyc",
    "build/",
    "node_modules/"
  ]
}
```

Añade artefactos de compilación de frameworks específicos, carpetas generadas o cualquier patrón que solo se aplique a este proyecto. El archivo se puede versionar — tu equipo recibe las mismas exclusiones.

> 📖 **Documentación completa:** [gitpr.natanfiuza.dev.br/docs/smart-excludes](https://gitpr.natanfiuza.dev.br/docs/smart-excludes?lang=es) — disponible en 5 idiomas (EN, PT-BR, PT-PT, FR, ES).

## 📁 Estructura de Directorios de Salida

Por defecto, GitPR guarda todos los archivos generados en el directorio `.gitpr/reports/`, organizados por tipo de artefacto:

| Artefacto | Ubicación Predeterminada |
| --------- | ------------------------- |
| Descripción de PR | `.gitpr/reports/pr_desc/` |
| Code Review | `.gitpr/reports/review/` |
| Full Review | `.gitpr/reports/full_review/` |
| File Review | `.gitpr/reports/file_review/` |
| Informe de Blame | `.gitpr/reports/blame/` |
| Borrador de Issue | `.gitpr/reports/issue/` |
| Informe del Linter | `.gitpr/reports/linter/` |

Los directorios se crean automáticamente en el primer uso. **Retrocompatible:** si tu `.env` ya contiene rutas personalizadas con separadores de directorio (ej.: `OUTPUT_FILE_NAME=/home/usuario/prs/mi_pr.md`), se respetan tal cual — GitPR solo redirige nombres de archivo simples a `.gitpr/reports/`.

## 📚 Documentación Técnica y Guías Avanzadas

Para mantener este README conciso, detallamos las implementaciones más avanzadas enfocadas en **DevOps** e **Integración Continua** en documentos separados.

Si deseas implementar GitPR como una barrera de calidad automatizada en tu equipo, consulta las guías a continuación.

> 🌐 Cada guía está disponible en **5 idiomas** — añade `.pt_br`, `.pt_pt`, `.fr_fr` o `.es_es` antes de la extensión `.md` para versiones traducidas (ej.: `docs/understanding_chat_functionality.es_es.md`). El inglés es el predeterminado sin sufijo.

### Chat y Funcionalidades Interactivas

* [**🧠 Chat Interactivo (Pair Programming)**](https://gitpr.natanfiuza.dev.br/docs/understanding_chat_functionality?lang=es) — Cómo usar el chat con IA con memoria, comandos slash, auto-patch y exportación de sesión.

### DevOps & CI/CD

* [**Git Hooks Locales (Shift-Left)**](https://gitpr.natanfiuza.dev.br/docs/git-hooks-locais?lang=es) — Cómo usar `gitpr --installhooks` para crear barreras de calidad en la máquina del desarrollador y usar IA para generar mensajes de commit automáticamente.
* [**Versionado y Sincronización de Scripts de Hooks**](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=es) — Cómo el sistema de versionado automático y sincronización con soporte i18n mantiene tus Git hooks siempre actualizados.
* [**Linter Estático Personalizable**](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=es) — Cómo crear reglas de validación en `.gitpr.linter.yml`, integrar linters externos (ESLint, PHPCS, Stylelint) y generar informes Markdown para CI/CD y hooks de pre-commit.
* [**Guía Práctica de Expresiones Regulares**](https://gitpr.natanfiuza.dev.br/docs/guia-regex-gitpr?lang=es) — Cómo escribir reglas regex eficientes en `.gitpr.linter.yml` evitando *catastrophic backtracking*.
* [**Integración CI/CD (GitHub Actions)**](https://gitpr.natanfiuza.dev.br/docs/github-ci-linter?lang=es) — Cómo ejecutar GitPR en el pipeline para bloquear "Merge" de PRs con violaciones.
* [**Escaneo de Secretos Integrado**](https://gitpr.natanfiuza.dev.br/docs/secret-scanning?lang=es) — Las siete reglas regex integradas que acompañan al linter (claves AWS, GitHub, Slack y Google, claves privadas, URLs de base de datos y credenciales genéricas), cómo se apila el ruleset y cómo desactivarlo con `GITPR_LINTER_SECURITY`.
* [**Bridges SAST (Semgrep, Gitleaks, Bandit)**](https://gitpr.natanfiuza.dev.br/docs/sast-bridges?lang=es) — Cómo los bridges opt-in ejecutan herramientas externas de seguridad sobre los archivos modificados, normalizan sus hallazgos y fusionan los secretos confirmados con el ruleset regex.
* [**Pruebas y CI**](https://gitpr.natanfiuza.dev.br/docs/testing-and-ci?lang=es) — Cómo ejecutar la suite pytest, los pins de entorno y las guardas de red de `tests/conftest.py`, y qué verifica cada workflow de GitHub Actions.

### Funcionalidades Principales

* [**Tour Guiado (gitpr demo)**](https://gitpr.natanfiuza.dev.br/docs/demo?lang=es) — Cómo el subcomando `gitpr demo` recorre el mensaje de commit, la revisión de código y la descripción del pull request sobre un ejemplo grabado, sin clave de API, sin repositorio y sin red.
* [**Insignia de Pull Request**](https://gitpr.natanfiuza.dev.br/docs/badge?lang=es) — Qué dice la insignia que GitPR añade a los pull requests publicados, dónde se añade, cuándo se omite y cómo imprimir la estática para tu propio README.
* [**Spinner Animado**](https://gitpr.natanfiuza.dev.br/docs/animated-spinner?lang=es) — Cómo se cargan el spinner en braille y sus palabras de pensamiento, cómo se muestra durante las llamadas de IA y cómo se mantiene sincronizado por OTA.
* [**Smart Cache (MD5)**](https://gitpr.natanfiuza.dev.br/docs/smart-cache?lang=es) — Cómo las respuestas de la IA se guardan localmente por prompt, origen del diff y alcance de policy para que las reejecuciones no gasten tokens dos veces.
* [**Pull Request (Modo Predeterminado)**](https://gitpr.natanfiuza.dev.br/docs/pr-descricao-padrao?lang=es) — Flujo completo para generar descripciones de PR sin flags.
* [**Publicador de Pull Request (TUI)**](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=es) — Cómo revisar y publicar Pull Requests directamente en GitHub desde el terminal.
* [**Code Review con IA**](https://gitpr.natanfiuza.dev.br/docs/code-review-ia?lang=es) — Guía de los modos de review (`--review`, `--fullreview`), auditoría de archivos (`--input`) y revisión remota de pull request (`gitpr review-pr`).
* [**Revisión de Pull Request Remoto (gitpr review-pr)**](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=es) — Cómo el subcomando `gitpr review-pr` revisa un pull request ya abierto en la forge, obteniendo su diff por la API sin hacer checkout de su rama.
* [**Mensajes de Commit con IA**](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=es) — Cómo generar mensajes en el estándar Conventional Commits e integrar con Git Hooks.
* [**Generación de Issues e Interfaz TUI**](https://gitpr.natanfiuza.dev.br/docs/issue-tui-help?lang=es) — Cómo usar la interfaz gráfica de terminal (TUI) y los 3 motores de contexto para gestionar Issues estructuradas.
* [**Opciones de Generación de Issues (gitpr -is)**](https://gitpr.natanfiuza.dev.br/docs/gitpr-issue-option?lang=es) — Cómo el motor de contexto triple (`gitpr -is`, `-is -ht`, `-is -b`) genera issues estandarizadas en el formato Qué/Por qué/Dónde/Cómo.
* [**Cierre Automático de la Issue (--close-issue)**](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=es) — Cómo se registra en `.gitpr/conf/github.yml` la issue creada por `gitpr -is`, el orden de las compuertas que decide cuándo el siguiente Pull Request ofrece `close #N`, por qué el registro sobrevive a una publicación fallida y cómo se evita duplicar la línea.
* [**Issues desde Pull Requests (gitpr -is --pr)**](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=es) — Cómo generar issues retroactivas a partir de un pull request existente por número o mediante el selector TUI interactivo sin escribir en el registro local de cierre automático.
* [**Sub-issues Nativas de GitHub (gitpr -is --parent)**](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=es) — Cómo vincular las issues creadas como sub-issues nativas de GitHub y eliminarlas de los tableros de GitHub Projects v2.
* [**Transferencia de Issue entre Repositorios**](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=es) — Cómo `gitpr -is` ofrece transferir una issue recién creada a otro repositorio de la misma forge, cómo se activa el recurso por repositorio, qué proveedores admiten la transferencia nativa y cómo el cierre automático acompaña a la issue transferida.
* [**Arqueólogo de Código (Git Blame)**](https://gitpr.natanfiuza.dev.br/docs/blame-arqueologo?lang=es) — Cómo rastrear el origen de reglas de negocio con `git blame` e IA.
* [**Sistema de Skills y Plantillas**](https://gitpr.natanfiuza.dev.br/docs/skill-template?lang=es) — Cómo personalizar el comportamiento de la IA con archivos `.gitpr.*.md`.
* [**Notas de la Versión y Changelog (gitpr release)**](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=es) — Cómo el subcomando `gitpr release` genera el changelog / las notas de la versión de un repositorio, sugiere la próxima versión semántica y publica releases en la forge.
* [**Comando Fix (gitpr fix)**](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=es) — Cómo el subcomando `gitpr fix` convierte los hallazgos de la última revisión en parches que lees antes de que toquen tu árbol, clasifica cada uno por seguridad y deshace un parche aplicado cuando lo pidas.
* [**Modo Mentor Júnior (gitpr mentor)**](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=es) — Explicaciones pedagógicas aditivas y opcionales (`--mentor` o `gitpr mentor`) con analogías y conceptos clave de ingeniería.
* [**Comando Split (gitpr split)**](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=es) — Cómo el subcomando `gitpr split` lee un árbol de trabajo con varias preocupaciones, agrupa los hunks por intención con IA y los convierte en commits atómicos ordenados, sin escribir nunca en tus archivos.
* [**Puntuación de Riesgo Local (gitpr risk)**](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=es) — Cómo el comando `gitpr risk` evalúa riesgos de regresión, descompone señales (fórmula 50/30/20) y resalta áreas de alto riesgo en revisiones de código offline.
* [**Policy Packs (gitpr policy)**](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=es) — Cómo un repositorio adopta un Policy Pack versionable que transporta skills, reglas de linter, overrides de severidad, rutas críticas y pesos de riesgo en conjunto, la escalera de precedencia que combina los packs, el lockfile que el equipo commitea y los tres fallos que abortan en lugar de degradar en silencio.
* [**Baseline y Supresiones Auditables (gitpr baseline)**](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=es) — Cómo un repositorio legado registra los hallazgos que ya tiene, cómo cada ejecución los clasifica como `new`, `existing`, `resolved`, `ignored` o `accepted_debt`, por qué solo `new` bloquea, qué hashea el fingerprint y qué deja fuera a propósito, los cuatro escopos de una supresión, el checksum que detecta una edición manual y el bloque `baseline:` que un Policy Pack puede llevar.
* [**Comportamiento con Archivos Untracked**](https://gitpr.natanfiuza.dev.br/docs/untracked-files?lang=es) — Por qué GitPR ignora los archivos sin seguimiento por defecto por seguridad, economía de tokens y alineación con el ciclo de vida de Git.

### Configuración e Infraestructura

* [**Extensión para Editores (VS Code y Cursor)**](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=es) — Extensión VSIX thin-client que invoca `gitpr-mcp` por stdio para generación de commits en Source Control, code reviews en Markdown, publicación de PR en dos pasos y diagnósticos inline en la pestaña `Problems`.
* [**Guía de Publicación en el Marketplace**](https://gitpr.natanfiuza.dev.br/docs/marketplace-publishing-guide?lang=es) — Automatización de release paso a paso para publicar la extensión de editor de GitPR en Visual Studio Marketplace y Open VSX Registry.
* [**Pantalla de Configuración Interactiva (gitpr config)**](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=es) — Interfaz de terminal master-detail para ver, editar y validar configuraciones en `~/.gitpr/.env`.
* [**Integración Multi-Forge SCM**](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=es) — Capa unificada de proveedores SCM para GitHub, GitLab, Bitbucket Cloud y Azure DevOps con asistente `--init`.
* [**Revisores Sugeridos**](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=es) — Sugerencia automática de revisores vía Git blame de las líneas añadidas mapeadas a usuarios de la forge.
* [**Telemetría de Uso y Registro de Auditoría**](https://gitpr.natanfiuza.dev.br/docs/usage-log?lang=es) — Registro local de invocaciones e historial de auditoría para rastrear ejecuciones de la CLI.
* [**Asistente de Instalación**](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=es) — Configuración guiada paso a paso para instalar GitPR en un nuevo proyecto.
* [**Proveedores de IA**](https://gitpr.natanfiuza.dev.br/docs/providers-ia?lang=es) — Configuración y selección entre Google Gemini, DeepSeek y Ollama.
* [**Auto-Updater**](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=es) — Cómo funcionan la actualización automática y el bloqueo obligatorio de actualización de GitPR.
* [**Marcadores de Versión (Recursos OTA)**](https://gitpr.natanfiuza.dev.br/docs/version-markers?lang=es) — Cómo los marcadores de versión en `~/.gitpr/.env` rastrean y actualizan traducciones OTA, palabras del spinner, smart excludes, presets del linter y scripts de hooks.
* [**Optimización de Tokens en Archivos de Contexto**](https://gitpr.natanfiuza.dev.br/docs/otimizacao-de-tokens?lang=es) — Estándares para mantener las instrucciones `.gitpr.*.md` por debajo de 150 tokens, reduciendo la latencia y las alucinaciones.
* [**Arquitectura**](https://gitpr.natanfiuza.dev.br/docs/ARCHITECTURE?lang=es) — Arquitectura del proyecto, patrones de diseño y visión general del stack técnico.
* [**Token GitHub (PAT) — Integración y Seguridad**](https://gitpr.natanfiuza.dev.br/docs/github-pat-integration?lang=es) — Entiende cómo GitPR crea issues directamente en el repositorio con autenticación.
* [**Internacionalización (i18n)**](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=es) — Arquitectura, patrones de uso y cómo añadir nuevos idiomas.
* [**Integración MCP**](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=es) — Conecta GitPR a VS Code, Cursor y Claude Desktop vía Model Context Protocol.
* [**MCP Prompts**](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=es) — Plantillas de mensaje predefinidas (7 prompts, 35 variantes de idioma) para flujos comunes en el chat de IA de tu editor.
* [**MCP Tool Annotations**](https://gitpr.natanfiuza.dev.br/docs/mcp-annotations?lang=es) — Sugerencias de integración con IDEs (`readOnlyHint`, `destructiveHint`) para un comportamiento de UI más inteligente y ejecución segura de herramientas.
* [**Métricas y Telemetría**](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=es) — Analytics local offline para métricas de uso del equipo, informes CSV exportables y dashboard TUI interactivo.

## ⚡ Sistema de Caché Local (Ahorro de Cuota)

GitPR tiene un motor de caché inteligente basado en **MD5**. Cada vez que ejecutas un comando (`--review`, `--commit`, etc.), la herramienta genera un hash exacto de tu código actual (diff) y de las instrucciones.
¡Si ejecutas el mismo comando nuevamente sin alterar el código, GitPR intercepta la solicitud y devuelve el resultado instantáneamente (en milisegundos) desde la carpeta `~/.gitpr/cache/prompts/`, ahorrándote tiempo y tus cuotas de la API de Gemini!

## 🔄 Auto-Updater (Actualización Over-The-Air)

Nunca más te preocupes por descargar nuevas versiones manualmente. GitPR tiene un Guardián de Conexión y un actualizador integrado:
* Verifica la disponibilidad de red antes de iniciar para no bloquear tu flujo de trabajo offline.
* En cada ejecución, comprueba en PyPI si se ha publicado una versión más nueva (con caché de 24 horas).
* Cuando existe una versión más nueva, **bloquea la ejecución** y pide ejecutar `pip install --upgrade gitpr-cli`.
* Puedes forzar la comprobación en cualquier momento con `gitpr --update` o `gitpr -u` — muestra el comando de actualización sin instalar nada.
* Los scripts, Git hooks, el servidor MCP y la ayuda contextual nunca se bloquean.

## Publicación en PyPI

```bash
pipenv run python -m build
pipenv run twine upload dist/*
```
## **🤝 Cómo Contribuir**

¡Las contribuciones son muy bienvenidas! Para contribuir:

1. Haz un fork del proyecto.
2. Crea una rama para tu *feature* (git checkout -b feature/NuevaFuncionalidad).
3. Haz commit de tus cambios (git commit -m 'feat: añade nueva funcionalidad'). Consejo: ¡Usa el propio GitPR para generar este mensaje! 😄
4. Haz push a la rama (git push origin feature/NuevaFuncionalidad).
5. Abre un Pull Request.

## **✨ Agradecimientos y Autoría**

Proyecto ideado y desarrollado por:

**Natan Fiuza** - [contato@natanfiuza.dev.br](mailto:contato@natanfiuza.dev.br)

## **📄 Licencia**

Este proyecto está licenciado bajo la **GNU Lesser General Public License v2.1 (LGPL-2.1)**. Consulta el archivo LICENSE para más detalles.
