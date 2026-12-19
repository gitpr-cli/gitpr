# Documentación Técnica: Transferencia de Issue entre Repositorios

Cuando está habilitada para un repositorio, esta opción permite que `gitpr -is` transfiera una issue recién creada a otro repositorio del mismo proveedor SCM justo después de publicarla. Al abrir más tarde un pull request en el repositorio de origen, el cierre automático de issue utiliza la **URL completa** de la issue transferida para vincularla y cerrarla entre repositorios.

---

## 1. Habilitar por Repositorio

La función es **opt-in** y se almacena por repositorio (`STORE_PROJECT`) en `.gitpr/conf/gitpr.config.yml`: viene desactivada por defecto para que los repositorios que no la necesitan mantengan el flujo normal de `gitpr -is` sin llamadas adicionales a la API.

Puedes habilitarla desde la pantalla de configuración (`gitpr config` → **Issue** → **Transfer Issue to Another Repository**), o directamente en `.gitpr/conf/gitpr.config.yml`:

```yaml
issue:
  transfer_enabled: true
```

**Precedencia:**
1. Configuración del proyecto (`.gitpr/conf/gitpr.config.yml` → `issue.transfer_enabled`)
2. Fallback global (`~/.gitpr/.env` → `GITPR_ISSUE_TRANSFER`)
3. Por defecto: `false`

---

## 2. Soporte por Proveedor

| Proveedor | Issues en GitPR | API nativa de transferencia | Notas |
| --- | --- | --- | --- |
| **GitHub** | Sí | **Sí** — GraphQL `transferIssue` | Requiere permiso de escritura/triage en ambos repos; **solo mismo propietario (usuario u org)**; privado → público está bloqueado por GitHub. |
| **GitLab** | Sí | **Sí** — REST `POST /projects/:id/issues/:issue_iid/move` | Cierra la issue original y crea una nueva en el proyecto destino con notas de sistema cruzadas. Permite mover entre namespaces accesibles. |
| **Bitbucket Cloud** | Sí | **No** | La REST API v2.0 no tiene endpoint nativo de move/transfer; el paso se omite graciosamente. |
| **Azure DevOps** | No | **No** | GitPR no soporta issues en Azure DevOps; el paso se omite graciosamente. |

---

## 3. Flujo de Uso (`gitpr -is`)

1. Ejecuta `gitpr -is` y edita el borrador de la issue normalmente.
2. Pulsa **F3** para crear la issue en el repositorio actual.
3. Si `issue.transfer_enabled` es `true` y el proveedor soporta transferencias, GitPR lista hasta **100** repositorios elegibles no archivados (excluyendo el repositorio de origen):
   - Los repositorios del **mismo propietario/namespace** aparecen primero (marcados con `★`).
   - En **GitLab**, le siguen los demás repositorios accesibles.
   - En **GitHub**, solo se listan repositorios del mismo propietario/organización (regla de la API).
4. Se abre una modal con **"Do not transfer (keep in this repository)"** seleccionado por defecto.
   - Elige un repositorio destino y pulsa **Confirm** para transferir.
   - Pulsa **Do not transfer** o **Esc** para mantener la issue en el repositorio actual.
5. Si la transferencia falla (permisos, red, visibilidad, etc.), la issue creada se **conserva** en el repositorio actual, el registro local sigue apuntando a ella y se muestra un aviso.

---

## 4. Cierre Automático (`--close-issue`)

Cuando se transfiere una issue, GitPR guarda en `.gitpr/conf/issue.yml`:
- `repo`, `number` y `url` apuntando al repositorio de **destino**.
- `origin_repo` apuntando al repositorio de **origen** donde se creó la issue.

Cuando ejecutes `gitpr` (flujo de PR) en el repositorio de **origen**:
- GitPR reconoce la issue transferida mediante `origin_repo` y verifica su estado en el repositorio destino.
- En lugar de `close #N`, añade la línea con la **URL completa**:
  - **GitHub:** `close https://github.com/owner/repo-destino/issues/42`
  - **GitLab:** `Closes https://gitlab.com/grupo/proyecto-destino/-/issues/42`
- Si el cuerpo del PR ya cierra esa URL completa, GitPR no la duplica.

---

## 5. Documentación Relacionada

- [Cierre Automático de Issue (`--close-issue`)](issue-autoclose.es_es.md)
- [Pantalla de Configuración (`gitpr config`)](config-tui.es_es.md)
- [Integración SCM Multi-Forge](scm-multiforge.es_es.md)
