# Integración MCP — GitPR

GitPR soporta el **Model Context Protocol (MCP)**, permitiendo la integración directa
con editores y herramientas de IA compatibles con MCP como **VS Code**, **Cursor** y
**Claude Desktop**.

Al conectarse, GitPR expone sus capacidades con IA como herramientas que el
asistente de IA de su editor puede invocar — sin salir del editor ni abrir una terminal.

## Instalación Rápida

La forma más fácil de configurar MCP es con el instalador integrado:

```bash
# Instalar para un editor específico
gitpr-mcp --install vscode      # Crea .vscode/mcp.json
gitpr-mcp --install cursor      # Crea .cursor/mcp.json
gitpr-mcp --install claude-code # Crea .mcp.json
gitpr-mcp --install claude      # Actualiza config de Claude Desktop
gitpr-mcp --install zed         # Actualiza config de Zed

# Auto-detectar editores e instalar para todos los encontrados
gitpr-mcp --install auto
gitpr-mcp --install              # Igual que --install auto
```

El instalador:

* Crea el directorio de config del editor si no existe
* Fusiona con la config existente — nunca sobrescribe otros servidores
* Muestra qué editores fueron configurados
* Es idempotente — seguro ejecutar múltiples veces

## Punto de Entrada Alternativo (`gitpr --mcp`)

El CLI principal `gitpr` también expone un **alias oculto `--mcp`** que inicia
el servidor MCP directamente:

```bash
gitpr --mcp    # Inicia el servidor MCP (igual que gitpr-mcp)
```

Este alias siempre inicia el servidor — no soporta los modos `--list`,
`--describe`, `--install` ni `--tool` (use `gitpr-mcp` para ellos). El banner de inicio se
suprime automáticamente para que stdout quede limpio para el transporte
JSON-RPC.

## Invocación Directa por CLI

Puede invocar cualquier herramienta MCP directamente desde la terminal sin iniciar el servidor.
Esto es útil para depuración, scripting y prueba de herramientas sin un cliente MCP.

```bash
# Herramientas sin parámetros
gitpr-mcp --tool get_git_context
gitpr-mcp --tool analyze_diff
gitpr-mcp --tool run_linter

# Herramientas con parámetros (JSON)
gitpr-mcp --tool analyze_blame --tool-args '{"file_path":"src/main.py","start_line":"10","end_line":"20"}'
gitpr-mcp --tool generate_commit_message --tool-args '{"provider":"gemini"}'
gitpr-mcp --tool generate_issue --tool-args '{"context_type":"history"}'

# Listar todas las herramientas disponibles y sus parámetros
gitpr-mcp --tool
```

En el modo CLI `--tool`, el JSON es la única salida: stdout solo lleva el payload —
todos los mensajes de diagnóstico (spinners, banners, logs) se suprimen, por lo que
stderr permanece vacío. En el modo servidor (MCP), los mensajes van a stderr como
siempre. La configuración de `.env` se carga automáticamente, por lo que las claves
de API funcionan sin prompts interactivos.

> **Nota:** En Windows Command Prompt, use comillas dobles para `--tool-args` y
> escape las comillas internas: `"{\"file_path\":\"src/main.py\",\"start_line\":\"10\"}"`.
> PowerShell y shells Unix aceptan comillas simples como se muestra arriba.

### Inspeccionar los argumentos de una herramienta (`--describe`)

```bash
gitpr-mcp --describe generate_issue
```

Imprime un único objeto JSON con `name`, `description`, `parameters` (`type`,
`required`, `default`, `enum`, `description`), `annotations` y un `example` listo
para ejecutar. `type`, `required` y `default` provienen de la firma Python del
handler; las descripciones y los valores de `enum` vienen del catálogo (los mismos
`parameters` enriquecidos que `--list` trae para todas las herramientas).

```json
{
  "name": "generate_issue",
  "parameters": {
    "context_type": {
      "type": "string",
      "required": false,
      "description": "Context source: 'diff' (default), 'history', or 'blame'.",
      "default": "diff",
      "enum": ["diff", "history", "blame"]
    }
  },
  "annotations": {"readOnlyHint": false, "destructiveHint": false, "idempotentHint": false},
  "example": "gitpr-mcp --tool generate_issue --tool-args '{\"context_type\": \"diff\"}'"
}
```

Una herramienta desconocida imprime `{"status": "error", "message": ..., "available_tools": [...]}`
y termina con exit 1.

## Herramientas Disponibles

| Herramienta | Descripción |
|-------------|-------------|
| `get_git_context` | Rama actual, nombre del repositorio y URL del remote |
| `analyze_diff` | Diff git de cambios no commiteados (`git diff HEAD`) |
| `list_unstaged_files` | Archivos no commiteados agrupados como nuevos, modificados o eliminados (JSON estructurado) |
| `analyze_unstaged_diff` | Solo cambios sin staged (`git diff` — índice vs árbol de trabajo) |
| `get_full_diff` | Diff completo contra origin/main (`git fetch` + diff) |
| `generate_commit_message` | Mensaje de commit en formato Conventional Commits generado por IA |
| `review_code` | Code review con IA de cambios locales (no commiteados) |
| `full_review` | Code review con IA de todos los cambios desde origin/main |
| `generate_pr_description` | Descripción completa de PR (título + cuerpo) |
| `run_linter` | Linter estático basado en reglas de `.gitpr.linter.yml` |
| `analyze_blame` | Git blame + clasificación IA (ORIGIN vs REFACTORING) |
| `generate_issue` | Issue estructurada a partir de diff, historial o contexto de blame |
| `list_fix_candidates` | Candidatos de corrección de la última revisión de código: cada hallazgo con el patch que lo corrige, su clasificación de seguridad y su id (solo lectura — no se aplica ningún patch) |
| `review_remote_pr` | Revisión con IA de un pull request ya abierto en el forge, obtenido por su número sin hacer checkout de la rama (solo lectura — nada se publica) |
| `get_baseline_status` | Resumen del baseline técnico: entradas por estado, reglas más ruidosas, deuda aceptada y vencida, estado del checksum (solo lectura — nunca ejecuta el linter, nunca escribe) |
| `get_usage_metrics` | Ledger local de uso sobre una ventana: ejecuciones, coste por modelo, módulos tocados, proveedores y tasas de calidad (solo lectura) |
| `run_check` | Pipeline unificado `gitpr check` (linter, bridges externos, escaneo de secretos, puntuación de riesgo, baseline, revisión de IA opcional) en JSON estructurado |
| `publish_pull_request` | Publica un Pull Request en el forge SCM configurado con título y cuerpo explícitos (nunca hace commit ni push automáticamente) |

## Recursos Disponibles

| URI | Contenido |
|-----|-----------|
| `skill://list` | Lista de todos los URIs de plantillas de skill disponibles |
| `skill://pr` | Instrucciones de IA personalizadas para descripciones de PR |
| `skill://commit` | Instrucciones de IA personalizadas para mensajes de commit |
| `skill://review` | Instrucciones de IA personalizadas para code reviews |
| `skill://filereview` | Instrucciones de IA personalizadas para auditorías de archivos |
| `skill://issue` | Instrucciones de IA personalizadas para generación de issues |
| `skill://blame` | Instrucciones de IA personalizadas para análisis de blame |
| `skill://release` | Instrucciones de IA personalizadas para notas de release |
| `skill://fix` | Instrucciones de IA personalizadas para patches de corrección |
| `linter://config` | Reglas YAML del linter (`.gitpr.linter.yml`) |
| `baseline://summary` | El resumen del baseline en JSON — la misma respuesta que devuelve la tool `get_baseline_status` |

### Plantillas de Prompt

Las plantillas de prompt también se exponen como recursos — y como prompts
seleccionables en el chat de IA de su editor:

| URI | Contenido |
|-----|-----------|
| `prompt://list` | Lista de todos los URIs de plantillas de prompt disponibles |
| `prompt://review` | Code review completo de la rama actual |
| `prompt://commit` | Generación de mensajes Conventional Commits |
| `prompt://pr` | Generación de descripciones de Pull Request |
| `prompt://linter` | Ejecución del linter estático en los cambios |
| `prompt://issue` | Generación de issues estructuradas a partir de los cambios |
| `prompt://blame` | Rastreo del origen del código con git blame + IA |
| `prompt://explore` | Exploración del contexto del proyecto y skills disponibles |

Los prompts personalizados instalados en `~/.gitpr/plugins/` se registran
automáticamente como `prompt://plugin/<nombre>`.

El servidor también expone estos **prompts** integrados (mensajes iniciales
seleccionables en el chat de IA del editor): *Review PR*, *Generate Commit
Message*, *Create PR Description*, *Run Code Linter*, *Create Issue from Diff*,
*Trace Code Origin* y *Explore Project Context*.

## Configuración en Editores

### VS Code

Cree `.vscode/mcp.json` en la raíz de su proyecto:

```json
{
  "servers": {
    "gitpr": {
      "type": "stdio",
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

O instale globalmente a través de la configuración de VS Code.

### Cursor

Cree `.cursor/mcp.json` en la raíz de su proyecto:

```json
{
  "mcpServers": {
    "gitpr": {
      "type": "stdio",
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

### Claude Code

Cree `.mcp.json` en la raíz de su proyecto:

```json
{
  "mcpServers": {
    "gitpr": {
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

### Claude Desktop

Agregue a `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "gitpr": {
      "command": "gitpr-mcp",
      "args": []
    }
  }
}
```

### Zed

Agregue a `settings.json`:

```json
{
  "context_servers": {
    "gitpr": {
      "command": {
        "path": "gitpr-mcp",
        "args": []
      }
    }
  }
}
```

## Ejemplos de Uso

Después de conectar GitPR vía MCP, puede usar lenguaje natural en el chat de IA
de su editor:

- **"Revisa mis cambios actuales"** → llama a `review_code`
- **"Genera un mensaje de commit para estos cambios"** → llama a `generate_commit_message`
- **"Crea una descripción de PR de mi rama"** → llama a `generate_pr_description`
- **"Ejecuta el linter en mi diff"** → llama a `run_linter`
- **"Rastrea el origen de las líneas 10-20 en src/main.py"** → llama a `analyze_blame`
- **"Genera una issue a partir de mis cambios"** → llama a `generate_issue`
- **"¿En qué rama estoy?"** → llama a `get_git_context`

## Requisitos Previos

1. **GitPR instalado:** `pip install gitpr-cli`
2. **Claves de API configuradas:** Ejecute `gitpr` una vez de forma interactiva para
   configurar las claves de API, o cree `~/.gitpr/.env` manualmente con sus claves encriptadas
3. **Un editor compatible con MCP:** VS Code, Cursor, Zed, Claude Desktop, etc.

## Cómo Funciona

El comando `gitpr-mcp` inicia un servidor MCP mediante **transporte stdio** (entrada/salida
estándar). El editor lo ejecuta como un proceso hijo y se comunica a través de mensajes
JSON-RPC 2.0.

Para mantener el canal JSON-RPC limpio, la salida de terminal de GitPR (banners, spinners,
mensajes coloreados) se redirige automáticamente a stderr al ejecutarse en
modo MCP. Esto no requiere ninguna configuración — ocurre de forma transparente.

## Solución de Problemas

### El editor no descubre las herramientas de GitPR
- Verifique que `gitpr-mcp` esté en su PATH: `which gitpr-mcp` (Linux/macOS) o `where gitpr-mcp` (Windows)
- Ejecute `pip install -e .` desde el directorio fuente de GitPR si está desarrollando localmente
- Revise los logs del editor para errores de conexión MCP

### Las herramientas devuelven errores
- Asegúrese de que las claves de API estén configuradas en `~/.gitpr/.env`
- Revise la salida stderr del servidor MCP (visible en los logs del editor)
- Ejecute `gitpr --help` normalmente para verificar que la CLI funciona

### Error "El prompt interactivo no está disponible"
- Necesita preconfigurar las claves de API en `~/.gitpr/.env` — el modo MCP no puede solicitar interactivamente
- Ejecute `gitpr` una vez en la terminal para completar la configuración inicial
