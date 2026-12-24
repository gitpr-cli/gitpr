# 🔗 Sub-issues Nativas de GitHub y Limpieza de Projects

Al trabajar con entregas grandes o épicas organizadas bajo una **Issue Padre**, crear issues sueltas para cada commit o PR puede ensuciar el tablero Kanban de **GitHub Projects v2**.

GitPR permite vincular la issue recién creada directamente como **sub-issue nativa de GitHub** y, opcionalmente, eliminarla de los tableros añadidos por automatizaciones del repositorio.

---

## 1. Opciones de la CLI

| Flag | Descripción |
| :--- | :--- |
| `--parent INTEGER` | Número de la Issue Padre a la que se vinculará la nueva issue como sub-issue nativa. |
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

---

## 3. Flujo en la Interfaz de Terminal (`IssueApp`)

Cuando `--issue` (`-is`) abre la interfaz interactiva:

1. El campo **Parent Issue #** (`#parent_issue`) ya viene relleno cuando se pasa `--parent`, y también puede escribirse o editarse directamente en la TUI (p. ej., `14387` o `#14387`). Una entrada vacía o inválida simplemente desactiva la vinculación.
2. Pulsa **`F3`** para crear la issue.
3. Si la **Transferencia de Issue** está habilitada (`TransferIssueScreen`), GitPR realiza la vinculación de sub-issue en el **repositorio de destino final**, usando el número de la issue transferida.
4. Cuando `--remove-from-projects` está activo, GitPR recorre todas las páginas de `projectItems` de la issue creada y elimina cada elemento mediante `deleteProjectV2Item`.

---

## 4. Comportamiento y Gestión de Fallos

- **Operaciones independientes:** la vinculación como sub-issue y la limpieza de tableros de Proyecto se ejecutan como pasos separados. Si la vinculación falla o no es compatible, la issue creada permanece y la limpieza se ejecuta igualmente cuando se solicitó `--remove-from-projects`.
- **Degradación segura:** todo fallo se reporta como una línea de aviso en el resumen final; la issue creada nunca se revierte.
- **La issue padre debe existir:** la issue padre debe existir en el mismo repositorio (tras una transferencia, en el repositorio de destino). Un número no resoluble genera un aviso y la issue permanece creada.
- **Permisos:** el token de GitHub necesita el alcance `repo` y, para la limpieza de tableros de Proyecto, el alcance `project` (PAT clásico) o permisos fine-grained equivalentes.

---

## 5. Compatibilidad entre Forges

| Forge | Sub-issues nativas | Eliminar de tableros de Proyecto |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ aviso, issue conservada | ❌ aviso, issue conservada |
| Bitbucket | ❌ aviso, issue conservada | ❌ aviso, issue conservada |
| Azure DevOps | ❌ aviso, issue conservada | ❌ aviso, issue conservada |

- **GitHub:** Utiliza la API GraphQL de GitHub (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps:** Cada operación lanza `ScmNotSupportedError`. GitPR degrada con seguridad — la issue creada se conserva y se muestra un aviso en el resumen final.

---

## 6. Documentación Relacionada

- [gitpr-issue-option.es_es.md](gitpr-issue-option.es_es.md) — opciones de creación de issues y motores de contexto.
- [issue-tui-help.es_es.md](issue-tui-help.es_es.md) — campos y atajos de la TUI de Issues.
- [issue-transfer.es_es.md](issue-transfer.es_es.md) — transferencia de una issue creada a otro repositorio.
