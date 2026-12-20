# Documentación Técnica: Crear Issues desde Pull Requests (`gitpr -is --pr`)

El modificador `--pr` de `gitpr --issue` (`-is`) te permite generar una **issue retroactiva** a partir de un Pull Request existente. En lugar de leer cambios locales sin confirmar, GitPR obtiene los metadatos, la descripción y el diff del pull request desde tu proveedor SCM, genera el borrador de la issue con IA y abre la TUI estándar de Issues para revisar, guardar localmente (`F2`) o publicar (`F3`).

Documentación en línea: [https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=es](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=es)

---

## 1. Uso

Pasa directamente el número del pull request u omítelo para abrir el selector interactivo:

```bash
gitpr -is --pr 42
gitpr -is --pr
```

| Comando | Comportamiento |
| --- | --- |
| `gitpr -is --pr 42` | Obtiene el PR `#42` directamente y genera el borrador de la issue. |
| `gitpr -is --pr` | Abre el selector TUI interactivo con los últimos 30 pull requests. |
| `gitpr -is --pr -1` | Rechazado con error (el número de PR debe ser positivo). |
| `gitpr --pr 42` | Rechazado con error (`--pr` requiere `-is` / `--issue`). |

- `--pr` es mutuamente excluyente con `--history` (`-ht`) y `--blame` (`-b`).
- GitPR omite la comprobación de archivos no staged (`check_unstaged_files`) en modo `--pr` porque todo el contexto proviene del pull request remoto.

---

## 2. Selector Interactivo de Pull Requests (TUI)

Cuando ejecutas `gitpr -is --pr` sin número, GitPR valida tu token SCM y abre `PrPickerApp` directamente en la terminal:

- Muestra hasta **30** pull requests recientes (`state="all"`, ordenados del más reciente al más antiguo).
- Filtro de texto local por `#número`, título, rama de origen/destino o estado.
- Filtro desplegable de estado: `Todos los estados`, `Abierto`, `Fusionado` y `Cerrado`.
- Atajos de teclado: `Enter` selecciona el PR resaltado; `Esc` cancela sin generar ninguna issue.

---

## 3. Soporte por Proveedor

| Proveedor | Metadatos y diff del PR | Creación de issues | Notas |
| --- | --- | --- | --- |
| **GitHub** | Sí | Sí | Usa `ScmProvider.list_pull_requests`, `get_pull_request` y `get_pull_request_diff`. |
| **GitLab** | Sí | Sí | Usa llamadas API de `ScmProvider` para metadatos y diff de merge requests. |
| **Bitbucket Cloud** | Sí | Sí | Usa llamadas API de `ScmProvider` para metadatos y diff de pull requests. |
| **Azure DevOps** | Se degrada con seguridad | No | Las operaciones no soportadas informan `ScmNotSupportedError` de forma clara. |

---

## 4. Contexto de IA y Comportamiento del Issue Registry

Tras seleccionar un PR, GitPR construye el contexto `pr` y abre la TUI estándar `IssueApp` para revisar y publicar:

- El contexto `pr` incluye el número de PR, título, estado, ramas de origen y destino, fecha, URL (cuando está disponible), descripción del PR y diff.
- Los diffs grandes reutilizan el pipeline de partición Map-Reduce cuando superan el umbral de tokens configurado.
- **Issue registry (`record_in_registry=False`):** las issues retroactivas **no** se escriben en `.gitpr/conf/issue.yml`, por lo que tu próximo PR no ofrecerá cerrar una issue creada desde un pull request ya existente.
- **Transferencia entre repositorios:** si `issue.transfer_enabled` está activado, `TransferIssueScreen` sigue plenamente disponible justo después de crear la issue con `F3`.

---

## 5. Documentación Relacionada

- [TUI de Generación de Issues (`gitpr -is`)](issue-tui-help.es_es.md)
- [Opciones de Creación de Issues (`gitpr -is`)](gitpr-issue-option.es_es.md)
- [Transferencia de Issues entre Repositorios](issue-transfer.es_es.md)
- [Cierre Automático de Issues (`--close-issue`)](issue-autoclose.es_es.md)
