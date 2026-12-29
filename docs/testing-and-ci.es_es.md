# 🧪 Pruebas y CI

GitPR incluye una suite pytest simple en `tests/` y cuatro workflows de GitHub Actions en `.github/workflows/`. La suite es hermética por diseño: `tests/conftest.py` fija el entorno antes de que se importe cualquier módulo del proyecto, fixtures autouse protegen el perfil real del desarrollador, y las áreas con más red añaden sus propias guardas de socket. Esta página cubre cómo ejecutar la suite, qué hacen los pins y fixtures, y qué verifica cada workflow.

---

## 1. Ejecutar la Suite Localmente

- **Comando:** `python -m pytest tests/ -q` — el comando exacto que ejecutan los workflows; instala el paquete primero con `pip install -e . && pip install pytest`. `CLAUDE.md` y `tests/README.md` también listan `pipenv run pytest -v` y muestran cómo ejecutar un archivo, clase o prueba individual.
- **Perfil nuevo:** la suite demo (`tests/demo/test_demo_isolation.py`) verifica que `~/.gitpr` existe, así que una máquina nueva necesita `mkdir -p ~/.gitpr && touch ~/.gitpr/.env` — el mismo paso que ambos workflows ejecutan antes de pytest.
- **Sin código de setup:** una ejecución normal no necesita cambios; los pins de abajo viven en `tests/conftest.py` y se aplican en el import, antes de cargar cualquier módulo del proyecto.

---

## 2. Los Pins de Entorno (`tests/conftest.py`)

El conftest raíz define el entorno en el import. Todo `load_dotenv()` del código se ejecuta con `override=False`, así que una variable que ya esté en el entorno nunca es sobrescrita por el perfil real del desarrollador — eso es lo que hace que estos pins valgan para toda la ejecución.

- `GITPR_SHOW_LOGS=false` — evita que la suite entierre el historial real de `~/.gitpr/logs` bajo cientos de invocaciones de prueba.
- `GITPR_SKIP_UPDATE_CHECK=true` — silencia la puerta obligatoria de actualización; las suites de CLI son clases `unittest.TestCase` que las fixtures autouse nunca alcanzan, así que una variable de entorno es el único gancho que las cubre (`tests/test_updater.py` limpia la variable para ejercitar la puerta en sí).
- `GITPR_SKIP_PROJECT_CONFIG_SEED=true` — impide que `cli()` siembre `.gitpr/conf/gitpr.config.yml` en el checkout durante las pruebas con `CliRunner`.
- `GITPR_LANG=en_us` — fija el idioma en inglés, porque inglés no necesita archivo de traducción y las aserciones nombran las claves en inglés; también cortocircuita `get_translations()` antes de la descarga OTA y de su `set_key(LANG_VERSION)`.
- `LANG_VERSION=__lang_version__` — definido después del import de `src.i18n` para que el marcador ya esté en la versión del código; `get_translations()` entonces omite la descarga para todo idioma que una prueba cambie.
- `GITPR_ISSUE_AUTOCLOSE=true` — definido después del mismo import para que la pantalla de configuración no lo marque como "definido en el shell"; mantiene las pruebas de flujo de PR en el camino de autoclose independientemente del perfil del desarrollador.

---

## 3. Fixtures Autouse y Guardas de Red

- **`english_interface`** (autouse) — reinicia `GITPR_LANG`, `i18n.CURRENT_LANG` e `i18n.TRANSLATIONS` alrededor de cada prueba, porque la pantalla de configuración y el camino de herramientas MCP reaplican el idioma del perfil a mitad de la ejecución y nunca restauran el valor anterior.
- **`no_hook_script_sync`** (autouse) — reemplaza `src.main.check_and_update_hooks_scripts` por un no-op cuando `src.main` ya se importó, así que una prueba de CLI nunca descarga scripts de hook en `.git/hooks` ni relee el perfil real con `override=True`; importar `src.main` aquí arrastraría la pila de IA a ejecuciones no relacionadas, por eso el atributo solo se reemplaza si el módulo ya está cargado.
- **Las guardas de red viven por área:** `tests/demo/conftest.py`, `tests/integration/conftest.py`, `tests/split/conftest.py` y `tests/badge/conftest.py` llevan cada uno una fixture autouse `no_network` que bloquea `socket.socket.connect`, `connect_ex`, `socket.create_connection` y los clientes HTTP, salvo el loopback; `tests/demo/conftest.py` también define `no_api_keys`, y `tests/badge/conftest.py` una fixture `no_linter_metrics` que mantiene la telemetría del linter fuera del perfil real. El conftest raíz no tiene guarda de red propia.

---

## 4. Los Workflows

| Workflow | Archivo | Disparador | Qué hace |
| :--- | :--- | :--- | :--- |
| Tests | `tests.yml` | push a `main`/`develop_natan`; PR a `main`/`master` | `ubuntu-latest`, matriz Python 3.10 y 3.13 con `fail-fast: false`: instala el paquete en modo editable más pytest, crea `~/.gitpr/.env`, ejecuta `python -m pytest tests/ -q` |
| Release | `release.yml` | tag `v*`, PR que cambia el workflow, `workflow_dispatch` | jobs `test` → `build` → `publish-pypi` → `github-release` |
| Editor Extension | `extension.yml` | PR que cambia `extensions/**` o el workflow, tag `ext-v*`, `workflow_dispatch` | Python 3.11 + Node 20: instala el paquete en modo editable, ejecuta `npm install`, `npm test` y `npm run package`, sube el VSIX |
| GitPR Review | `pr-review.yml` | PR a `main`/`master` | hace checkout con `fetch-depth: 0` y ejecuta `natanfiuza/gitpr@main` con el provider `deepseek` |

- **Puertas de release:** `release.yml` ejecuta la suite en Python 3.11 y hace fallar `build` cuando un tag `v*` difiere de `v{__version__}`; luego ejecuta `python -m build` y `twine check --strict dist/*`, publica con `pypa/gh-action-pypi-publish@release/v1` (OIDC `id-token: write`, environment `pypi`) y crea el release de GitHub con `softprops/action-gh-release@v2`.
- **Puertas de la extensión:** `extension.yml` falla cuando un tag `ext-v*` difiere de `ext-v{package.json version}`; el paso de marketplace publica en VS Code y Open VSX de forma independiente, omitiendo el que no tenga `VSCE_PAT`/`OVSX_PAT`, y la entrada manual `dry_run` omite la publicación.
- **Revisión en el forge:** `pr-review.yml` delega la revisión del PR a la propia action publicada de GitPR, con la clave leída del secret `DEEPSEEK_API_KEY`.

---

## 5. La Forma de la Suite

- **Layout:** `tests/` guarda las pruebas de CLI y de funcionalidades (`test_*.py`) y refleja el árbol de origen en paquetes — `tests/unit/`, `tests/domain/`, `tests/infrastructure/`, `tests/application/`, `tests/review/`, `tests/scm/`, `tests/fix/`, `tests/split/`, `tests/badge/`, `tests/demo/`, `tests/integration/` y `tests/issue_autoclose/`; `tests/README.md` describe cómo ejecutar la suite y cómo añadir una prueba.
- **Guardas estructurales:** `tests/unit/test_docs_translation_parity.py` verifica que todo tema de doc de nivel superior tiene sus cuatro traducciones con la misma firma estructural (con una lista de excepciones explícita que debe seguir divergiendo), `TestDocsRelativeLinks` en `tests/test_doc_links.py` verifica que todo enlace relativo en `docs/*.md` resuelve, `TestDisplayedTextUsesI18n` en `tests/test_i18n.py` verifica que el texto mostrado pasa por `__()`, y `tests/unit/test_version_consistency.py` verifica que las cadenas de versión coinciden.
- **Suite de la extensión:** la extensión de VS Code/Cursor mantiene sus propias pruebas Mocha en `extensions/vscode/src/test/mcp_client.test.ts` — compiladas por `npm run compile` y ejecutadas por `npm test` (`tsc && mocha ./out/test/**/*.test.js`); `npm run package` genera el VSIX con `vsce package --no-dependencies`.

---

## 6. Documentación Relacionada

- [check-ci.es_es.md](check-ci.es_es.md) — el kit de CI para ejecutar el linter de GitPR en tus propios pipelines.
- [github-ci-linter.es_es.md](github-ci-linter.es_es.md) — la integración del linter con GitHub Actions.
- [editor-extension.es_es.md](editor-extension.es_es.md) — la extensión de VS Code/Cursor entregada por `extension.yml`.
- [secret-scanning.es_es.md](secret-scanning.es_es.md) — el ruleset que la suite desactiva con `GITPR_LINTER_SECURITY=false`.
- [ARCHITECTURE.es_es.md](ARCHITECTURE.es_es.md) — mapa de módulos y visión general del diseño.
