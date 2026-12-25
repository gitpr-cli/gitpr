# 🔗 Sub-issues Nativas de GitHub y Limpieza de Projects

Al trabajar con entregas grandes o épicas organizadas bajo una **Issue Padre**, crear issues sueltas para cada commit o PR puede ensuciar el tablero Kanban de **GitHub Projects v2**.

GitPR permite vincular la issue recién creada directamente como **sub-issue nativa de GitHub** y, opcionalmente, eliminarla de los tableros añadidos por automatizaciones del repositorio.

---

## 1. Opciones de la CLI

| Flag | Descripción |
| :--- | :--- |
| `--parent TEXT` | Número de la Issue Padre, `#número`, o URL de issue de GitHub (incluida una issue de otro repositorio) a la que se vinculará la nueva issue como sub-issue nativa. |
| `--remove-from-projects` | Elimina la issue creada de cualquier tablero de GitHub Projects v2 añadido automáticamente. Se ejecuta de forma independiente de la vinculación como sub-issue. |

Ambas flags son modificadores de `--issue` (`-is`) y no pueden usarse solas: pasar cualquiera de ellas sin `--issue` aborta con un error de uso. Ejecuta `gitpr -h --parent 123` o `gitpr -h --remove-from-projects` para la ayuda contextual.

---

## 2. Ejemplos de Uso

### A partir de los cambios actuales (`git diff`)
```bash
gitpr -is --parent 14387 --remove-from-projects
```

### A partir de un Pull Request existente
```bash
gitpr -is --pr 2288 --parent 14387 --remove-from-projects
```

### A partir de todo el historial de la rama
```bash
gitpr -is -ht --parent 14387 --remove-from-projects
```

### Issue padre en otro repositorio
```bash
gitpr -is --parent https://github.com/owner/repo/issues/14387 --remove-from-projects
```

---

## 3. Configuración (`gitpr config`)

La pregunta de sub-issue en el formulario de issue es opcional y se guarda por repositorio:

1. Ejecuta `gitpr config` y abre la pestaña **Issue**.
2. Activa **Preguntar si Crear como Sub-issue** (el último interruptor de la pestaña) y guarda.
3. GitPR escribe `issue.sub_issue_enabled: true` en `.gitpr/conf/gitpr.config.yml`. Sin valor en el proyecto, la clave `GITPR_ISSUE_SUBISSUE` del `~/.gitpr/.env` global se usa como alternativa. Ambas están desactivadas por defecto.

---

## 4. Flujo en la Interfaz de Terminal (`IssueApp`)

Cuando `--issue` (`-is`) abre la interfaz interactiva:

1. Con el interruptor de configuración activado, el formulario muestra un interruptor **¿Crear como Sub-issue?** (`#create_sub_issue`), desactivado por defecto. Al activarlo aparece el campo **Parent Issue #** (`#parent_issue`). Con el interruptor desactivado, el formulario muestra solo Título y Cuerpo. Pasar `--parent` en la CLI rellena el campo y activa el interruptor; la pregunta del formulario se muestra en todas las forges y las forges sin soporte degradan con un aviso.
2. Escribe el número de la issue padre (`14387`, `#14387`) o la URL de GitHub de una issue en otro repositorio (p. ej., `https://github.com/owner/repo/issues/14387`, tras una transferencia) en el campo **Parent Issue #**.
3. Pulsa **`F3`** para crear la issue. Cuando el interruptor está activado y el número o la URL de la issue padre falta o no es válido, la issue se crea sin el vínculo y se añade un aviso al mensaje final.
4. Si la **Transferencia de Issue** está habilitada (`TransferIssueScreen`) y la issue padre está en el mismo repositorio (o no se indicó ninguna), GitPR realiza la vinculación de sub-issue en el **repositorio de destino final**, usando el número de la issue transferida. Cuando la URL de la issue padre apunta a otro repositorio, la pregunta de transferencia se **omite** y la issue creada permanece en el repositorio actual, vinculada a la issue padre de ese repositorio.
5. Cuando `--remove-from-projects` está activo, GitPR recorre todas las páginas de `projectItems` de la issue creada y elimina cada elemento mediante `deleteProjectV2Item`.

---

## 5. Comportamiento y Gestión de Fallos

- **Operaciones independientes:** la vinculación como sub-issue y la limpieza de tableros de Proyecto se ejecutan como pasos separados. Si la vinculación falla o no es compatible, la issue creada permanece y la limpieza se ejecuta igualmente cuando se solicitó `--remove-from-projects`.
- **Degradación segura:** todo fallo se reporta como una línea de aviso en el resumen final; la issue creada nunca se revierte.
- **La issue padre debe existir:** la issue padre debe existir en el mismo repositorio (tras una transferencia, en el repositorio de destino), o en el repositorio indicado por una URL completa de issue de GitHub. Un número o URL no resoluble genera un aviso y la issue permanece creada.
- **Issue padre en otro repositorio:** cuando se indica una URL de issue de GitHub de otro repositorio, la pregunta de transferencia se omite — la issue creada permanece en el repositorio actual y se vincula como sub-issue de la issue padre de ese repositorio, incluso si la llamada de vinculación falla.
- **URL no válida:** una URL de otra forge (GitLab, Bitbucket, Azure DevOps) o texto no reconocible cuenta como issue padre no válida; la issue se crea sin el vínculo, se muestra el aviso y la pregunta de transferencia mantiene su comportamiento normal.
- **Permisos:** el token de GitHub necesita el alcance `repo` y, para la limpieza de tableros de Proyecto, el alcance `project` (PAT clásico) o permisos fine-grained equivalentes.

---

## 6. Compatibilidad entre Forges

| Forge | Sub-issues nativas | Eliminar de tableros de Proyecto |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ aviso, issue conservada | ❌ aviso, issue conservada |
| Bitbucket | ❌ aviso, issue conservada | ❌ aviso, issue conservada |
| Azure DevOps | ❌ aviso, issue conservada | ❌ aviso, issue conservada |

- **GitHub:** Utiliza la API GraphQL de GitHub (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** Cada operación lanza `ScmNotSupportedError`. GitPR degrada con seguridad — la issue creada se conserva y se muestra un aviso en el resumen final.

---

## 7. Documentación Relacionada

- [gitpr-issue-option.es_es.md](gitpr-issue-option.es_es.md) — opciones de creación de issues y motores de contexto.
- [issue-tui-help.es_es.md](issue-tui-help.es_es.md) — campos y atajos de la TUI de Issues.
- [issue-transfer.es_es.md](issue-transfer.es_es.md) — transferencia de una issue creada a otro repositorio.
