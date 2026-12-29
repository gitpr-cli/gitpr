# Documentación Técnica: Revisión de Pull Request Remoto (gitpr review-pr)

`gitpr review-pr <number>` revisa un pull request que ya está abierto en la forge, obteniendo su diff directamente desde la API. La rama en revisión no necesita existir en tu máquina — el comando nunca hace checkout de ella, nunca la descarga, nunca cambia de rama y nunca modifica tu árbol de trabajo. Es el modo pensado para el revisor invitado al pull request de otra persona, donde el código a leer reside en el otro lado de la red.

La revisión en sí no es un segundo motor: es `gitpr -r` con el diff proveniente de otro lugar. La misma llamada a la IA, la misma skill `.gitpr.review.md` (más el contexto de la policy activa), las mismas reglas de linter y el mismo renderizado de informe — razón por la cual una revisión remota y una revisión local del mismo diff se interpretan de forma idéntica. Desde que el baseline y la policy se añadieron a todos los flujos de revisión, la revisión remota también resuelve la policy activa y aplica el baseline antes de cualquier llamada de red (§4), añade una evaluación de riesgo al `.txt` (§5) y, con `--post-comment`, publica solo parte del informe (§7).

---

## 1. Descripción General

El subcomando es una adición a la CLI, no una modificación: todas las opciones heredadas conservan su significado y los flujos locales (`gitpr -r`, `gitpr -f`, `gitpr fix`) no se ven afectados. La lectura es el comportamiento por defecto — sin ninguna opción, la forge solo se *lee*, y nada se publica en ningún sitio.

La ejecución resuelve las cosas en un orden fijo: la policy activa (§4.1), la forge y su token (§3), el gate de baseline antes de la primera petición de red (§4.2), después el pull request y su diff, la llamada a la IA, el linter (solo reglas YAML) y — solo cuando se indica `--post-comment` — el comentario.

### 1.1 Referencia de Comandos — `gitpr review-pr`

Todas las opciones del subcomando, tal como las muestra `gitpr review-pr -h` (o `--help`):

```bash
gitpr review-pr 123                    # revisar el pull request y guardar el .txt
gitpr review-pr 123 --provider deepseek  # revisar con un motor de IA específico
gitpr review-pr 123 --post-comment     # publicar también la revisión en el pull request
```

| Opción | Descripción |
| --- | --- |
| **`<number>`** | El número del pull request tal como se muestra en la forge (`123`). Obligatorio y entero — un argumento no numérico es un error de uso |
| **`--provider <name>`** | Fuerza el motor de IA para esta ejecución (`gemini`, `deepseek` u `ollama`). Sin ella, se utiliza el valor por defecto configurado |
| **`--post-comment`** | Publica la revisión como comentario en el pull request. **Sin esta opción, la forge nunca se modifica** |

| Característica | Descripción |
| --- | --- |
| **Origen de los datos** | El diff servido por la API de la forge para ese pull request — nunca el diff de tu árbol de trabajo |
| **Forge** | La configurada mediante `gitpr --init` (GitHub, GitLab, Bitbucket). Azure DevOps es rechazado — ver §3 |
| **Llamada de IA** | Una llamada, en el modelo avanzado del proveedor configurado, en caché bajo `review/`; la clave de caché recibe alcance por el número de pull request y por la policy activa (§2.4) |
| **Archivos guardados** | `{branch}_{datetime}_PR_REVIEW.txt` en `.gitpr/reports/review/` (o donde apunte `OUTPUT_FILE_NAME_REVIEW`) |
| **Publicación** | Ninguna, a menos que se indique `--post-comment` — y el comentario solo se crea después de que la revisión haya tenido éxito |
| **Árbol local** | Sin checkout, sin fetch, sin cambio de rama, sin modificación. Un paso compartido sigue leyendo el árbol de trabajo local: los nombres de los archivos de documentación cambiados usados como metadatos del prompt (§2.3) |
| **Policy y baseline** | Resueltos antes de la red; una policy inválida o un baseline inutilizable detiene la ejecución con código de salida 1 (§4) |
| **Evaluación de riesgo** | Calculada después de la revisión y escrita solo en el `.txt`, nunca en el comentario (§5) |
| **Código de salida 1** | Policy inválida, ninguna forge configurada o forge no resoluble, forge sin diff revisable, baseline inutilizable, pull request inexistente, no abierto o ilegible, diff vacío o totalmente filtrado, API inalcanzable, ninguna clave de IA, la IA no devolviendo nada, o un comentario que no pudo publicarse |

---

## 2. Qué Es una Revisión Remota

### 2.1 El Diff Viene de la API

Primero se consultan los metadatos del pull request en la forge, después su diff:

| Paso | Qué establece |
| --- | --- |
| `get_pull_request` | Que el número existe, en qué estado está y qué ramas une |
| `get_pull_request_diff` | El diff unificado que se va a revisar |

Resolver el número directamente es lo que hace distinguible "no existe" de "se fusionó la semana pasada": listar pull requests abiertos devuelve solo los abiertos, así que un número ausente de esa lista podría ser cualquiera de las dos cosas. Los metadatos también suministran las dos ramas que el informe necesita nombrar.

La petición de metadatos no es decoración — es lo que impide que un número obsoleto gaste tokens (§6.2).

### 2.2 El Diff Se Normaliza

Un diff que nunca pasó por git llega en la forma que la forge eligió enviar. Cuatro cosas se resuelven antes de que la IA lo vea:

| Paso | Por qué |
| --- | --- |
| **Fines de línea unificados a LF** | GitLab y Bitbucket sirven CRLF en ramas escritas en Windows, y el chunker divide en `^diff --git a/`, que un `\r` perdido desajusta |
| **Se confirma que el contenido es un diff** | Un proveedor que afirma servir diffs pero responde con prosa se detiene aquí en vez de revisarse como si fuera código; cualquier cosa con una línea `diff --git` o `@@` pasa |
| **Hunks binarios colapsados** | Las secciones supervivientes pasan por `collapse_binary_hunks`, así que un blob binario que se escapó de los globs de ruta nunca llega al modelo como una secuencia de caracteres U+FFFD |
| **Smart excludes aplicados** | Los lockfiles y assets minificados se filtran del diff *revisado*, no de un diff local (§2.3) |

### 2.3 Smart Excludes Se Ejecuta en Python Aquí

Todo diff local recibe sus smart-excludes aplicados por el propio git, como pathspecs `:(exclude)`. Un diff que llega por la API nunca pasa por git, así que los mismos patrones se aplican en Python, sección por archivo, y los archivos descartados se nombran en un aviso:

```text
⚠️  3 file(s) skipped by the smart excludes: package-lock.json, poetry.lock, dist/app.min.js
```

La lista de patrones es la misma que usan los flujos locales (`~/.gitpr/conf/gitpr.smart-excludes.json`, fusionada con la `.gitpr/conf/gitpr.smart-excludes.json` local del proyecto cuando existe), y `GITPR_SKIP_SMART_EXCLUDES` también la desactiva aquí. Un pull request cuyos todos los archivos son lockfile no tiene nada que revisar, y lo dice en vez de enviar un diff vacío al modelo.

El motor compartido sí consulta el repositorio local por un dato de metadatos. Con `action_type="review"`, `generate_pr_content` llama a `get_changed_docs_list()`, que ejecuta `git diff --name-only HEAD --` en el árbol local y filtra el resultado por los patrones de documentación. Cuando el árbol local tiene al menos un archivo de documentación cambiado, la ejecución imprime:

```text
📄 2 documentation file(s) excluded from diff (Smart Excludes).
📚 Learn more: https://gitpr.natanfiuza.dev.br/docs/smart-excludes
```

Esos nombres de archivo — solo nombres, nunca su contenido — se anteponen a la instrucción de sistema bajo `Changed documentation (content excluded from diff):`. Son metadatos locales y no tienen efecto sobre qué diff se revisa: el diff sigue viniendo de la API, y un árbol local limpio (o sin `.md` cambiados) no imprime nada extra.

### 2.4 Se Almacena en Caché Aparte de la Revisión Local

La clave de la caché MD5 se construye a partir del prompt, y un prompt se construye a partir del diff — así que una revisión remota de una rama que por casualidad está en checkout local produciría un prompt idéntico byte a byte y sería respondida por la revisión local en caché. Por eso el flujo remoto añade un alcance a la clave de caché:

```text
::diff-source::pr-123
```

La clave completa es `prompt + cache_scope + policy.cache_scope()`: mientras un policy pack está activo, la policy también aporta `::policy::<name>@<version>::<checksum>` (§4.1). El alcance se añade **solo** a la clave de caché — nunca al texto enviado a la IA. La consecuencia para quien ya usa GitPR es cero: los flujos locales pasan un alcance vacío, así que sus claves siguen siendo idénticas byte a byte a las de siempre, y ninguna entrada de caché existente se invalida. Un acierto de caché imprime `⚡ Response retrieved from local cache.` y omite la llamada a la IA.

### 2.5 El Diff Revisado Se Registra

La revisión se guarda en la caché junto con el diff del que se produjo, y eso es lo que permite a `gitpr fix` parchear la revisión que realmente se revisó en vez de recalcular un diff de tu árbol. En una revisión remota esto no es una comodidad sino la única fuente correcta: la rama puede no existir localmente. Consulta la [documentación del Comando de Corrección](fix-command.es_es.md) para saber qué la lee de vuelta.

El registro se archiva bajo el repositorio y la rama en la que **estás** — los mismos campos que toda revisión en caché lleva, porque es lo que `gitpr fix` resuelve para encontrarla. Las ramas del propio pull request se registran dentro de la entrada (como el `{branch}` del nombre del informe y en el origen del diff), pero no la direccionan: revisar el PR #123 estando en `develop` archiva la revisión bajo `develop`.

---

## 3. Qué Forges Pueden Revisarse

Una revisión necesita un diff unificado, y no toda forge sirve uno.

| Forge | Revisión remota | Por qué |
| --- | --- | --- |
| **GitHub** | Sí | `GET /repos/{owner}/{repo}/pulls/{n}` con `Accept: application/vnd.github.v3.diff` |
| **GitLab** | Sí | `GET merge_requests/{id}/changes`, con las cabeceras de archivo sintetizadas (§3.1) |
| **Bitbucket** | Sí | `GET .../pullrequests/{n}/diff` con `Accept: text/plain` |
| **Azure DevOps** | **No** | Su API devuelve una lista de archivos cambiados con recuento de líneas, no un diff unificado. Rechazado antes de cualquier llamada de red, con un mensaje que apunta a la revisión local |

La capacidad la declara el propio proveedor (`supports_reviewable_diff` en `ScmProvider`), así que una forge añadida más tarde declara su propia respuesta en vez de adivinarse. Detrás de esa flag hay una segunda red, más barata: el contenido obtenido se comprueba por estructura real de diff, así que un proveedor que declara la capacidad y luego responde con un resumen de archivos se detecta de todos modos (§2.2).

### 3.1 GitLab: Las Cabeceras de Archivo Se Sintetizan

La API de GitLab devuelve el campo `diff` de cada archivo cambiado como un hunk puro, con la identidad del archivo en campos separados `old_path` / `new_path`. Leído tal cual, la revisión recibiría hunks anónimos — la IA no podría decir a qué archivo pertenece un cambio, y ni el filtro de smart-excludes ni el chunker podrían funcionar, ya que ambos se apoyan en la línea `diff --git a/…`. El proveedor reconstruye esa cabecera antes de cada hunk:

```diff
diff --git a/src/app.py b/src/app.py
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,2 @@
```

GitLab también señala cuando truncó un diff por superar el límite de tamaño de la API (`overflow: true`). Un diff truncado no es un diff, así que se rechaza de inmediato — `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` — en vez de revisarse a medias y publicar el resultado como si estuviera completo.

---

## 4. Policy y Baseline

Los policy packs y el baseline técnico forman parte de todo flujo de revisión de GitPR, y la revisión remota participa en ambos sin recibir una sola opción nueva.

### 4.1 La Policy Activa Se Resuelve Primero

Antes de tocar la forge, la CLI resuelve la policy activa a partir del `.gitpr/policy.lock.yml` del repositorio. Una policy que no puede resolverse detiene la ejecución: `❌ {error}` en stderr y código de salida 1. Cuando un pack está activo, el comando imprime `🧭 Policy: {name}@{version}` en azul, la skill de revisión recibe el contexto `review` del pack anexado a su instrucción, y la clave de caché gana el alcance de la policy (§2.4). `GITPR_POLICY_ENABLED=false` desactiva el recurso; el modelo completo de pack está en la [documentación de Policy Packs](policy-packs.es_es.md).

### 4.2 El Gate de Baseline Se Ejecuta Antes de la Red

El baseline se resuelve dentro del use case, antes de `get_pull_request`: `load_baseline(required=True)` se ejecuta primero. Cuando el gate está activado (el valor por defecto) y existe `.gitpr/baseline.json` — o `GITPR_BASELINE_PATH` —, se lee junto con los overrides locales de `.gitpr/baseline.overrides.yml` cuando `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` está activado. Un baseline inutilizable (mal formado, checksum rechazado, overrides mal formados) lanza `BaselineError` y detiene la ejecución con código de salida 1 antes de gastar ningún token. Con `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` desactivado, un archivo cuyo checksum diverge se aplica de todos modos y un aviso informa de la divergencia (§6.3). Un repositorio sin archivo de baseline se ejecuta con el gate inactivo: sin anotaciones, sin línea `🧾` y sin findings de baseline en el riesgo.

### 4.3 Alertas Anotadas y la Línea de Baseline

Cuando el gate está activo y el linter produjo findings, cada finding se clasifica contra el baseline y cada línea de alerta lleva como prefijo su estado entre corchetes:

| Prefijo | Significado |
| --- | --- |
| `[new]` | El finding no está registrado en el baseline — deuda de este cambio |
| `[existing]` | El finding está registrado en el baseline como ya conocido |
| `[ignored]` | Una decisión de baseline ignora este finding |
| `[accepted_debt]` | El finding está registrado como deuda técnica aceptada (con responsable y fecha límite) |

Una entrada `resolved` — un finding de baseline que ya no aparece — nunca prefija una alerta; aparece solo en la línea de recuento. Una alerta sin coincidencia clasificada conserva su texto original. Los estados viajan con la alerta tanto al `.txt` como al comentario.

Dos cosas se construyen a partir de la misma clasificación: la CLI imprime la línea de recuento `🧾 Baseline: {counts}` (azul, atenuada) en el terminal — por ejemplo `Baseline: 1 new, 3 existing` — y la sección de riesgo del `.txt` comienza con una copia en negrita de esa línea. Solo los findings nuevos (`is_blocking`) alimentan la puntuación de riesgo; el resto (existing, ignored, accepted_debt) se adjuntan a la evaluación de riesgo como evidencia informativa de peso cero, para que la deuda heredada no infle la puntuación. El modelo de baseline está descrito en la [documentación de Supresiones de Baseline](baseline-suppressions.es_es.md).

---

## 5. Evaluación de Riesgo

### 5.1 La Sección en el `.txt`

Cuando `GITPR_RISK_INCLUDE_IN_REVIEW` está activado (el valor por defecto), la CLI calcula el riesgo del pull request después de que la revisión retorna y escribe una sección `## ⚡ Risk Assessment` en el informe, antes del bloque del linter y de la revisión de la IA:

| Elemento | Contenido |
| --- | --- |
| Nivel y puntuación de riesgo | `**Risk Level:** \`LEVEL\` \| **Score:** \`{score}/100\` (v{version})` más la línea de baseline en negrita cuando el gate clasificó findings |
| Principales factores de riesgo contribuyentes | Hasta cinco líneas de evidencia, `+N pts` para contribuyentes positivos |
| Archivos críticos / de alto riesgo | Hasta ocho rutas de archivo (más el recuento del resto) |
| Avisos | Un aviso cuando no se detectaron pruebas relacionadas en el diff, y los avisos de señal del análisis |

El cálculo de riesgo nunca lanza una excepción no tratada: si falla, el informe se renderiza igualmente sin la sección.

### 5.2 El Contexto de Riesgo en el Prompt de la IA

El motor también calcula una evaluación de riesgo para el propio prompt. Dentro de `generate_pr_content` con `action_type="review"`, cuando `GITPR_RISK_INCLUDE_IN_REVIEW` está activado, el motor construye un `DiffSource` cuyo origen es `remote_pr` (el alcance de caché empieza por `::diff-source::`) y llama a `execute_calculate_risk(..., include_history=False)` — el diff remoto no tiene historial git local que recorrer. El resumen compacto se anexa a la instrucción de sistema:

```text
[GitPR Deterministic Risk Assessment]
Score: 42/100 (MEDIUM)
Key Factors: ...
Critical Files: ...
Tests Detected: No
Note: This score is pre-computed locally. Do not alter this score. Prioritize review scrutiny on critical files.
```

Un fallo en este paso se silencia; nunca bloquea la revisión. La evaluación de riesgo de la propia revisión remota en §5.1 es un cálculo separado ejecutado más tarde, con los findings de baseline pasados (`new_findings`) y el historial local completo disponible (`include_history=True`).

### 5.3 No Está en el Comentario

La sección de riesgo existe solo en el `.txt`. El comentario publicado nunca la lleva — ver la nota de la brecha en §7.

---

## 6. El Informe, los Avisos y los Fallos

### 6.1 El Informe

La salida es el mismo archivo que escribe la revisión local, mediante el mismo código de renderizado — la sección de riesgo (remota), el bloque del linter y la revisión de la IA — con una diferencia en el nombre: el espacio `{branch}` lleva la rama de **origen** del pull request, saneada para el sistema de archivos (`feature/login` pasa a `feature-login`), porque el informe pertenece a la revisión que se está revisando y no a la rama que tengas en checkout. Un pull request cuya rama no tiene nombre recurre a `pr-123`.

```text
✅ Code Review successfully generated: 'feature-login_20260917143210_PR_REVIEW.txt'
```

El archivo se escribe en `.gitpr/reports/review/` bajo el directorio actual (o donde apunte `OUTPUT_FILE_NAME_REVIEW`). Además de esa línea final de éxito, una ejecución imprime lo siguiente:

| Línea | Cuándo |
| --- | --- |
| `🧭 Policy: {name}@{version}` | Un policy pack está activo (§4.1) |
| Avisos de la resolución de forge | Impresos mientras se resuelve la forge, antes del pipeline (§6.3) |
| `🧠 File {file} (Skill) found and loaded!` | Se encontró y cargó un archivo de skill de revisión (§8) |
| `📄 {count} documentation file(s) excluded from diff (Smart Excludes).` y `📚 Learn more: …` | El árbol local tiene archivos de documentación cambiados (§2.3) |
| `⚡ Response retrieved from local cache.` | La revisión vino de la caché y no se hizo ninguna llamada a la IA (§2.4) |
| `📦 Huge diff detected! Processing in {count} batches (Map-Reduce)...`, `📚 Understand why: …` y `⏳ Analyzing batch {i}/{n}...` | El diff se dividió en lotes (solo en un fallo de caché) |
| `🧾 Baseline: {counts}` | El gate de baseline clasificó al menos un finding (§4.3) |
| `⚠️ Attention! Found {count} alerts in the Linter rules.` o `✅ Local Linter passed with no rule violations!` | El veredicto del linter |
| `✅ Code Review successfully generated: '{output_filename}'` | El informe se escribió |

El texto de la revisión en sí nunca se repite en el terminal, exactamente como en los flujos locales. Los mensajes que vienen de la CLI se localizan según el idioma de la interfaz; los citados en este documento son los originales en inglés.

### 6.2 Rechazos Que No Cuestan Nada

Todo lo que el usuario puede resolver se rechaza **antes** de llamar a la IA, así que un número equivocado, un pull request cerrado o una forge con el token incorrecto no cuestan ningún token:

| Situación | Mensaje |
| --- | --- |
| La policy activa no puede resolverse | `❌ {error}` en stderr, salida 1 |
| El repositorio no tiene remote origin | `❌ Remote repository not identified to create the pull request via API.` |
| La forge no puede resolverse o el remote no puede analizarse | `⚠️ {error}`, salida 1 |
| El baseline existe pero no puede aplicarse | El mensaje del gate de baseline (`BaselineError`), salida 1 |
| La forge no sirve un diff revisable | `{provider} does not serve a reviewable diff: its API returns a list of changed files instead of a unified diff. Review this pull request locally, or use a forge that serves diffs.` |
| El número no existe | `Pull request #123 was not found in {repo}.` |
| El token no puede leerlo (401/403) | `No permission to read pull request #123 in {repo}. Check the token configured for {provider} (gitpr --init).` |
| Cualquier otro error al leer el pull request | `Could not read pull request #123: {error}` |
| Está cerrado o fusionado | `Pull request #123 is not open (state: closed). Only open pull requests can be reviewed.` |
| No se pudo obtener el diff | `Could not fetch the diff of pull request #123: {error}` |
| GitLab truncó el diff | `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` |
| El diff volvió vacío | `Pull request #123 has no diff to review.` |
| Volvió como resumen de archivos | `{provider} returned a file summary instead of a diff for pull request #123. It cannot be reviewed.` |
| Todos los archivos coincidieron con el smart excludes | `Every file of pull request #123 matches the smart excludes — nothing left to review.` |
| El modelo no devolvió nada utilizable | `The AI returned no review for pull request #123.` |
| El comentario no pudo publicarse | El mensaje `ScmProviderError` de la forge, salida 1, ningún informe escrito (§7) |

Los estados abiertos entre las forges soportadas — GitHub `open`, GitLab `opened`, Azure `active`, Bitbucket `OPEN` — se comparan sin distinguir mayúsculas, así que una sola comprobación los cubre todos. Un proveedor que no informa estado alguno se deja pasar, en vez de rechazarse por un campo que nunca prometió.

### 6.3 Avisos

Los avisos son cosas que el usuario debe saber y que no detuvieron la ejecución. Se recogen en la lista `warnings` del resultado y se imprimen en el terminal como `⚠️  {warning}` (amarillo) después de que la ejecución tenga éxito. **No** se publican dentro del comentario — el cuerpo del comentario es solo las alertas anotadas, la revisión de la IA y el pie (§7). Los avisos de resolución de forge se imprimen en cuanto se resuelven los ajustes, antes del pipeline.

| Aviso | Cuándo |
| --- | --- |
| `{path} does not match its own checksum and was applied anyway because GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH is off.` | Un archivo de baseline con checksum divergente se aplicó porque la guarda está desactivada (§4.2) |
| `{count} file(s) skipped by the smart excludes: {files}` | El filtro descartó al menos un archivo |
| `Large diff: processed in {count} batches (map-reduce).` | El diff es lo bastante grande para que el motor lo divida |
| `Review published as a comment on pull request #123.` | `--post-comment` publicó el comentario correctamente |
| Avisos de la resolución de forge (por ejemplo, un host no reconocido que recurre a GitHub) | Impresos mientras se resuelve la forge; repetidos en cada ejecución hasta que `gitpr --init` grabe un override |

El recuento de lotes se pregunta al chunker en vez de observarse en la línea de terminal del motor, porque la tool MCP no tiene terminal del que leerlo. Un chunker que no responde no es un fallo: el aviso es una cortesía y nunca el motivo de que una ejecución muera.

### 6.4 Una Ejecución Fallida No Escribe Nada

Cualquier fallo sale con código 1, imprime el motivo en stderr y **no escribe informe** — un `.txt` en disco significa que existe una revisión, y "la revisión falló" nunca puede parecer "la revisión no encontró nada". El comando tampoco reintenta nunca: el pipeline lanza antes del motor, así que no hay una segunda llamada que pagar. Un comentario fallido sigue la misma regla: el error se propaga antes de que se renderice el informe, así que el `.txt` tampoco se escribe (§7).

---

## 7. Publicación — `--post-comment`

Con `--post-comment`, la revisión se publica como comentario en el propio pull request. Es un comentario, creado después de que la revisión tenga éxito y se haya ejecutado el linter, y es **siempre un comentario nuevo** — una revisión anterior de la misma herramienta se queda donde está, porque sobrescribir un comentario al que alguien puede haber respondido no es una decisión de este comando.

El cuerpo se compone de las alertas anotadas del linter y de la revisión de la IA mediante el mismo `compose_review_content` que usa la revisión local, más un pie:

```markdown
## 🚨 Local Static Analysis Alerts (YAML Rules)

- [new] 🚨 console.log usage detected in app.js (Line 42)

---

## 🤖 AI Code Review

…

---

*Automated review by GitPR 1.10.1 — AI provider: Gemini. AI-generated content: verify before acting on it.*
```

El pie existe porque el comentario aterriza en el pull request de **otra persona**: quien nunca ejecutó el comando no tiene otra forma de saber que lo escribió un modelo. Su versión es la `__version__` instalada, el nombre del proveedor va en mayúscula inicial (`gemini` pasa a `Gemini`), y la frase se localiza como cualquier otro mensaje de GitPR. Las líneas de alerta llevan el prefijo de baseline `[status]` cuando el gate las clasificó (§4.3).

El comentario **no** es el informe entero. Solo se publican las alertas anotadas, la revisión y el pie; el resto existe solo en el `.txt`:

| Contenido solo del informe | Por qué no está en el comentario |
| --- | --- |
| `## ⚡ Risk Assessment` | Calculada en el lado de la CLI y pasada solo al renderizador del informe (§5) |
| Línea `🧾 Baseline: {counts}` | Impresa por la CLI y prefijada (en negrita) a la sección de riesgo del `.txt` (§4.3) |
| Avisos (`⚠️  {warning}`) | Impresos solo en el terminal (§6.3) |
| `🧭 Policy: {name}@{version}` | Impresa solo en el terminal (§4.1) |

Cerrar esa brecha sería un cambio en el constructor del comentario, no en esta documentación; esta nota describe el comportamiento tal como es hoy.

Ningún SHA de commit aparece en él. El resultado de la forge no lleva ninguno, e inventarlo en un comentario público sería peor que omitirlo.

Si la revisión falla, no se publica nada — el comentario solo existe aguas abajo de una revisión que produjo algo. Si falla el *comentario* (un token que puede leer pero no escribir), el `ScmProviderError` se propaga, la CLI imprime `❌ {exc}` en stderr y sale con código 1, y — porque el informe solo se renderiza después de que `review_remote_pr` retorna — no se escribe ningún `.txt`: la revisión queda en la caché pero no se publicó ni se guardó.

---

## 8. Plantilla de Skill — `.gitpr.review.md`

La revisión remota usa la misma instrucción de sistema que la local: `.gitpr.review.md` (persona y foco de la revisión), descargada por `gitpr --skill` — consciente del idioma y sin sobrescribir un archivo existente. Cuando se encuentra el archivo, la ejecución imprime `🧠 File {file} (Skill) found and loaded!`; sin `.gitpr.review.md`, el heredado `.gitpr.md` en `.gitpr/skill/` se usa como fallback, y sin ninguno de los dos el motor recurre a su persona de revisor integrada. Mientras un policy pack está activo, el contexto de revisión del pack se anexa a la instrucción de la skill (§4.1), y el contexto determinista de riesgo también se anexa (§5.2). No hay un tipo de skill específico del remoto; una revisión que se leyera de forma distinta según de dónde viniera el diff anularía el propósito de compartir el motor.

---

## 9. Integración MCP

`review_remote_pr` es la 14.ª tool MCP y es **de solo lectura**: revisa un pull request abierto y devuelve la revisión y las alertas del linter, y no tiene forma de publicar nada. No existe el argumento `post_comment`, a propósito — una tool que un agente llama por su cuenta no puede ser capaz de escribir en el pull request de alguien.

```json
{"status": "success", "pr_number": 123, "pr_url": "…", "head_branch": "feature/login",
 "base_branch": "main", "origin": "remote_pr", "linter": {…}, "warnings": [], "review": "…"}
```

A diferencia de la CLI, no escribe `.txt` — las tools MCP no escriben artefactos — y resuelve la forge por su cuenta, así que un repositorio sin forge configurada responde con un error JSON que nombra `gitpr --init` en vez de un mensaje de terminal: `Remote repository not identified. Run 'gitpr --init' to configure the SCM forge.` o `No {provider} token is configured for this repository. Run 'gitpr --init' here to add one.` Un `pr_number` no numérico responde `'{pr_number}' is not a pull request number.` El estado es `error` con un `message` para cada rechazo de §6.2; el gate de baseline sigue ejecutándose dentro del use case, y sus errores vuelven como JSON de error. La tool MCP no ejecuta el paso de resolución de policy de la CLI, así que no imprime línea `🧭 Policy:`. El payload `linter` lleva las anotaciones `[status]` cuando el gate clasificó las alertas, y las líneas de terminal de §6.1 nunca se imprimen. Consulta la [documentación de Integración MCP](mcp-integration.es_es.md).

---

## 10. Variables de Entorno

La revisión remota **no introduce variable dedicada**. Lee lo que el resto de la CLI ya lee:

- La forge viene de `scm.provider` en `.gitpr/conf/gitpr.config.yml` → detección a partir del remote origin (`gitlab`, `bitbucket`, `dev.azure.com`/`visualstudio.com`, `github`; un host que no nombra forge recurre a `github` con un aviso en cada ejecución hasta que `gitpr --init` grabe un override) → `github`.
- El token viene de la ranura de la forge elegida, con el `GITPR_SCM_TOKEN` en bruto intentado primero para toda forge. Los nombres heredados retirados (`GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN_ENCRYPTED`, `GITPR_SCM_BASE_URL`) se migran una vez a la ranura de la forge que nombran; ningún lector usa ya esos nombres.

| Variable | Propósito |
| --- | --- |
| `GITHUB_TOKEN_ENCRYPTED` / `GITLAB_TOKEN_ENCRYPTED` / `BITBUCKET_TOKEN_ENCRYPTED` / `AZURE_DEVOPS_TOKEN_ENCRYPTED` | Ranura de token por forge escrita por `gitpr --init` (cifrada con Fernet); el token de una forge nunca responde por otra |
| `GITHUB_BASE_URL` / `GITLAB_BASE_URL` / `BITBUCKET_BASE_URL` / `AZURE_DEVOPS_BASE_URL` | URL base de la API por forge (instancias autoalojadas) |
| `GITPR_SCM_TOKEN` | Token en bruto y global intentado primero para toda forge (override de CI/CD) |
| `GITPR_SCM_ORGANIZATION` / `GITPR_SCM_PROJECT` | Organización y proyecto de Azure DevOps (requeridos por ese proveedor) |
| `GITPR_SCM_USERNAME` | Usuario de Bitbucket (App Password = HTTP Basic) |
| `GITPR_SCM_PROVIDER` / `GITPR_SCM_TOKEN_ENCRYPTED` / `GITPR_SCM_BASE_URL` | Nombres heredados retirados, migrados una vez a la ranura de la forge que nombran (la migración nunca sobrescribe una ranura existente) |
| `OUTPUT_FILE_NAME_REVIEW` | Nombre del informe (por defecto `{branch}_{datetime}_PR_REVIEW.txt`, en `.gitpr/reports/review/`) |
| `DEFAULT_AI_PROVIDER` | Motor de IA usado cuando no se indica `--provider` |
| `GITPR_SKIP_SMART_EXCLUDES` | Desactiva el filtro de smart excludes, local o remoto |
| `GITPR_BASELINE_ENABLED` | `true` por defecto; `false` omite el gate de baseline por completo |
| `GITPR_BASELINE_PATH` | Ruta del archivo de baseline (por defecto `.gitpr/baseline.json`, relativa a la raíz del repositorio) |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` por defecto; un checksum divergente hace el baseline inutilizable, desactivado lo aplica con un aviso |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` por defecto; `false` ignora `.gitpr/baseline.overrides.yml` |
| `GITPR_POLICY_ENABLED` | `true` por defecto; `false` deja de seguir el policy pack activo |
| `GITPR_POLICY_CONTEXT_MAX_CHARACTERS` | Límite del contexto de policy anexado a la skill de revisión |
| `GITPR_RISK_INCLUDE_IN_REVIEW` | `true` por defecto; `false` desactiva la sección de riesgo en el informe y el contexto de riesgo en el prompt |
| `GITPR_MAP_REDUCE_MAX_TOKENS` / `GITPR_MAP_REDUCE_MAX_TOKENS_<PROVIDER>` | Presupuesto total de map-reduce específico del proveedor (por defecto 90.000) |
| `GITPR_MAP_REDUCE_MAX_PART_TOKENS` / `GITPR_MAP_REDUCE_MAX_PART_TOKENS_<PROVIDER>` | Presupuesto por lote específico del proveedor (por defecto 50.000, limitado al total) |

---

## 11. Documentación Relacionada

* [baseline-suppressions.es_es.md](baseline-suppressions.es_es.md) — el gate de baseline, los estados y las decisiones detrás de él.
* [policy-packs.es_es.md](policy-packs.es_es.md) — el manifiesto de policy versionado bajo el que se ejecuta la revisión remota.
* [risk-scoring.es_es.md](risk-scoring.es_es.md) — la puntuación determinista de riesgo mostrada en el informe.
* [scm-multiforge.es_es.md](scm-multiforge.es_es.md) — la abstracción multiforge, credenciales por forge y el asistente `--init`.
* [map-reduce-diff.es_es.md](map-reduce-diff.es_es.md) — cómo se dividen en lotes los diffs enormes.
* [code-review-ia.es_es.md](code-review-ia.es_es.md) — los modos de revisión local que comparten este motor.
* [fix-command.es_es.md](fix-command.es_es.md) — lo que consume el diff registrado de una revisión.
* [mcp-integration.es_es.md](mcp-integration.es_es.md) — el servidor MCP y la tool `review_remote_pr`.
* [smart-excludes.es_es.md](smart-excludes.es_es.md) — los patrones de exclusión aplicados al diff revisado.
