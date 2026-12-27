# 🌀 Spinner Animado y Thinking Words

Mientras una llamada de IA está en curso, GitPR mantiene el terminal vivo con un pequeño spinner animado: un glifo braille magenta junto a una "thinking word" que se va descubriendo letra a letra. Todo el efecto vive en `src/spinner.py` y se ejecuta en un hilo en segundo plano, así que nunca retrasa la llamada que acompaña.

---

## 1. Cómo Funciona

`Spinner(quiet=False)` es dueño de un hilo daemon. `start()` lanza la animación y `stop()` hace join en el hilo (timeout de 0,5 s) y limpia la línea con una secuencia ANSI de borrado.

- **Fotogramas braille:** el glifo recorre `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` en magenta.
- **Descubrimiento de la palabra:** la parte aún oculta de la palabra se sustituye por caracteres aleatorios de `A-Z`, `0-9` y `!@#$` hasta que se revela la letra.
- **Ciclo de puntos:** cuando la palabra está completa aparecen `.`, `..`, `...`, y luego pasa a la siguiente palabra en secuencia (dando la vuelta) con un nuevo color de la paleta de 10 colores `WORD_COLORS`.
- **Velocidad adaptativa:** las palabras de hasta 15 caracteres revelan 4 fotogramas por letra a 0,08 s; hasta 35 caracteres, 2 fotogramas a 0,06 s; frases más largas, 1 fotograma a 0,04 s.
- **Modo silencioso:** `quiet=True` no inicia hilo y no escribe nada, así que la salida legible por máquina (`--format json`, MCP) nunca se corrompe.

---

## 2. Thinking Words e Idiomas

Las palabras se descargan de una plantilla por idioma; el sufijo acompaña al idioma de la interfaz (`""` para inglés, `.<lang>` para los demás).

| Idioma | Plantilla | Palabras |
| :--- | :--- | :--- |
| Inglés (`en_us`) | `templates/gitpr.thinking-words.md` | 264 |
| Portugués (Brasil) | `templates/gitpr.thinking-words.pt_br.md` | 263 |
| Portugués (Portugal) | `templates/gitpr.thinking-words.pt_pt.md` | 263 |
| Español (España) | `templates/gitpr.thinking-words.es_es.md` | 263 |
| Francés (Francia) | `templates/gitpr.thinking-words.fr_fr.md` | 263 |

---

## 3. Actualización Over-The-Air (`THINKING_WORDS_VERSION`)

`_load_thinking_words(force=False)` resuelve la lista en este orden:

1. `SPINNER_THINKING_WORDS` en `~/.gitpr/.env`, cuando no está vacío y `THINKING_WORDS_VERSION` es igual a `__lang_version__`.
2. Descarga de `THINKING_WORDS_URL` (timeout de 10 s). Si tiene éxito, las palabras se guardan de vuelta separadas por pipe en `SPINNER_THINKING_WORDS` y el marcador `THINKING_WORDS_VERSION` recibe `__lang_version__`.
3. Un `SPINNER_THINKING_WORDS` antiguo dejado en `.env` (la descarga falló).
4. `_FALLBACK_WORDS`, diez palabras integradas localizadas con `__()`.

- El analizador ignora las líneas que empiezan por `#` y divide cada línea por `;`; el valor del `.env` también acepta `|`.
- `reload_thinking_words(lang, force=False) -> list` recalcula el sufijo, la URL y `THINKING_WORDS` para `--lang`; debe ejecutarse antes de que se cree cualquier `Spinner`. `force=True` vuelve a descargar independientemente del marcador — el botón de la pantalla de configuración usa eso.
- Un fallo al leer el `.env` se traga: el spinner arranca igualmente con la descarga o con la lista de reserva.
- El marcador es uno de los marcadores de versión OTA documentados en [version-markers.es_es.md](version-markers.es_es.md).

---

## 4. Dónde Se Ejecuta el Spinner (y Dónde No)

| Contexto | Retroalimentación |
| :--- | :--- |
| Llamadas de IA en el terminal (`-r`, `-f`, `-c`, `-is`, `-b`, `release`, …) | Hilo `Spinner` junto a la llamada |
| `--hook` | `Spinner(quiet=False)` en la rama de hook de `src/main.py` — el spinner clásico es la única retroalimentación |
| TUI de commit (`CommitApp`) | Modal `CommitProgressScreen` (de `src/ui/pr_publish_app.py`), con `sys.stdout` redirigido a `os.devnull` durante el trabajo de IA |
| Salida consumida por máquinas | `quiet=True` — no se escribe nada en stdout |

---

## 5. Personalizar las Palabras

Defina las dos claves directamente en `~/.gitpr/.env`:

```bash
# Lista personalizada — separada por pipe o punto y coma
SPINNER_THINKING_WORDS=Thinking|Analyzing|Reflecting
# Mantén el marcador igual a __lang_version__ para que la lista no se vuelva a descargar
THINKING_WORDS_VERSION=v0.0.47
```

Cuando el marcador no coincide con `__lang_version__`, la siguiente ejecución descarga la plantilla de nuevo y sustituye la lista personalizada.

---

## 6. Documentación Relacionada

- [version-markers.es_es.md](version-markers.es_es.md) — `THINKING_WORDS_VERSION` y los demás marcadores OTA.
- [config-tui.es_es.md](config-tui.es_es.md) — la acción de la pantalla de configuración que vuelve a descargar las palabras (`force=True`).
- [i18n_explanation.es_es.md](i18n_explanation.es_es.md) — cómo se elige el idioma y la función `__()`.
- [ARCHITECTURE.es_es.md](ARCHITECTURE.es_es.md) — mapa de módulos y visión de diseño.
