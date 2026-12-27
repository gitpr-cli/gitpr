# ⚡ Caché Inteligente (MD5)

GitPR guarda en caché local cada respuesta de la IA para que repetir el mismo comando sobre el mismo código no cueste nada: la respuesta en caché viene directamente del disco y el proveedor de IA nunca se llama. El motor vive en `src/cache.py`; la orquestación que construye la clave y guarda el registro vive en `generate_pr_content()`, en `src/core.py`.

---

## 1. Dónde Vive la Caché

```text
~/.gitpr/cache/prompts/
├── pr_desc/<md5>.json
├── commit/<md5>.json
├── review/<md5>.json
└── misc/<md5>.json
```

- **Directorio base:** `get_cache_base_dir()` devuelve `~/.gitpr/cache/prompts`.
- **Un JSON por respuesta:** el nombre del archivo es el MD5 de la clave (`generate_md5(text)`), dentro de la carpeta de la acción.
- **Fallos silenciosos:** un archivo sin permiso de escritura nunca tumba la herramienta — guardar es best effort.

---

## 2. Carpetas por Acción

`generate_pr_content()` mapea la acción a una carpeta antes de leer o escribir:

| Acción | Carpeta |
| :--- | :--- |
| `pr` | `pr_desc` |
| `commit` | `commit` |
| `review`, `fullreview` | `review` |
| `filereview` | `review` |
| cualquier otra | `misc` |

---

## 3. La Clave de la Caché

La clave es la cadena `prompt + cache_scope + policy_scope` — `core.py` calcula `cache_key_scope = cache_scope + get_active_policy().cache_scope()` y aplica el hash a `prompt + cache_key_scope`.

- **Prompt:** la instrucción localizada producida con `__()` más el diff analizado.
- **Ámbito de la fuente del diff:** `DiffSource.cache_scope` en `src/review/diff_source.py` — vacío para diff local y `::diff-source::pr-<number>` para un pull request remoto (`src/review/remote_pr.py`).
- **Ámbito de la policy:** `EffectivePolicy.cache_scope()` en `src/domain/policy/policy_types.py` — vacío sin pack y `::policy::<name>@<version>::<checksum>` cuando hay un Policy Pack activo.
- **Lo que queda fuera:** la instrucción de sistema (`instrucao_sistema`) es un argumento aparte y nunca llega al MD5 — por eso el pack activo contribuye mediante su propio `policy_scope`.

---

## 4. Acierto de Caché y `--pre-save`

Un acierto se resuelve con `get_cached_response(action_folder, prompt + cache_key_scope)`:

- `core.py` imprime la línea localizada "⚡ Response retrieved from local cache.", registra una métrica con `cache_hit=True` y devuelve la respuesta almacenada de inmediato — **antes** de llegar a `call_ai_model()`.
- El volcado de payload de `--pre-save` vive dentro de la capa de proveedores (`src/ai_providers.py`, bajo `PRE_SAVE_ENABLED`), así que un acierto de caché nunca escribe un archivo de pre-save: el proveedor nunca se ejecuta.
- En un fallo se llama al proveedor y `save_cached_response()` escribe el registro; el diff revisado se guarda cuando el llamador lo pide.

---

## 5. Contenido del Registro

| Campo | Significado |
| :--- | :--- |
| `md5` | Hash de la clave, también el nombre del archivo |
| `repo` | `owner/repo` del repositorio |
| `branch` | Rama actual cuando se guardó la respuesta |
| `author_name` | `user.name` de Git |
| `author_email` | `user.email` de Git |
| `datetime` | Hora local `YYYY-MM-DD HH:MM:SS` |
| `action_type` | `pr`, `commit`, `review`, `fullreview`, `filereview`, … |
| `prompt` | El texto completo que se hasheó (prompt + ámbitos) |
| `response` | La respuesta de la IA ya interpretada |
| `meta_raw` | Payload en bruto del proveedor, cuando se aporta |
| `diff` | Diff revisado, cuando se aporta (`reviewed_diff`) |

---

## 6. Leer la Caché

- `resolve_last_review(repo_name, branch_name)` — el registro más reciente de `review/` para ese repositorio y rama cuyo `action_type` es `review` o `fullreview` y cuya respuesta trae un texto de revisión; es el punto de entrada de `gitpr fix` y de `gitpr mentor`.
- `get_cached_pr_descriptions(repo_name, branch_name)` — todo registro de `pr_desc` del repositorio **y** de la rama, ordenado cronológicamente y concatenado como historial.
- `scan_cache_files_for_dashboard()` en `src/metrics.py` — lee los archivos de caché para alimentar el dashboard de métricas.

---

## 7. Documentación Relacionada

- [ARCHITECTURE.es_es.md](ARCHITECTURE.es_es.md) — mapa de módulos y visión general del diseño.
- [code-review-ia.es_es.md](code-review-ia.es_es.md) — los flujos de revisión que leen y escriben la caché.
- [fix-command.es_es.md](fix-command.es_es.md) — cómo la última revisión en caché alimenta parches revisables.
- [metricas-telemetria.es_es.md](metricas-telemetria.es_es.md) — backfill de la caché en el ledger de uso y en el dashboard.
