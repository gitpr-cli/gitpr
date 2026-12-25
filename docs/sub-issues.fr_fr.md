# 🔗 Sous-issues GitHub Natives et Nettoyage des Projects

Lorsque vous travaillez sur de grandes fonctionnalités ou des épopées organisées sous une **Issue Parente**, créer des issues isolées pour chaque commit ou PR peut encombrer le tableau Kanban **GitHub Projects v2**.

GitPR permet de lier l'issue nouvellement créée directement comme **sous-issue GitHub native** et, facultativement, de la retirer des tableaux ajoutés par les automatisations du dépôt.

---

## 1. Options de la CLI

| Flag | Description |
| :--- | :--- |
| `--parent TEXT` | Numéro de l'Issue Parente, `#numéro`, ou URL d'issue GitHub (y compris une issue d'un autre dépôt) à laquelle la nouvelle issue sera liée comme sous-issue native. |
| `--remove-from-projects` | Retire l'issue créée de tout tableau GitHub Projects v2 auquel elle a été ajoutée automatiquement. S'exécute indépendamment de la liaison en sous-issue. |

Les deux flags sont des modificateurs de `--issue` (`-is`) et ne peuvent pas être utilisés seuls : passer l'un d'eux sans `--issue` interrompt l'exécution avec une erreur d'utilisation. Lancez `gitpr -h --parent 123` ou `gitpr -h --remove-from-projects` pour l'aide contextuelle.

---

## 2. Exemples d'Utilisation

### À partir des modifications actuelles (`git diff`)
```bash
gitpr -is --parent 14387 --remove-from-projects
```

### À partir d'une Pull Request existante
```bash
gitpr -is --pr 2288 --parent 14387 --remove-from-projects
```

### À partir de tout l'historique de la branche
```bash
gitpr -is -ht --parent 14387 --remove-from-projects
```

### Issue parente dans un autre dépôt
```bash
gitpr -is --parent https://github.com/owner/repo/issues/14387 --remove-from-projects
```

---

## 3. Configuration (`gitpr config`)

La question de sous-issue dans le formulaire d'issue est optionnelle et stockée par dépôt :

1. Exécutez `gitpr config` et ouvrez l'onglet **Issue**.
2. Activez **Demander de créer comme sous-issue** (le dernier interrupteur de l'onglet) et enregistrez.
3. GitPR écrit `issue.sub_issue_enabled: true` dans `.gitpr/conf/gitpr.config.yml`. Sans valeur dans le projet, la clé `GITPR_ISSUE_SUBISSUE` du `~/.gitpr/.env` global est utilisée comme repli. Les deux sont désactivées par défaut.

---

## 4. Parcours dans l'Interface Terminal (`IssueApp`)

Quand `--issue` (`-is`) ouvre l'interface interactive :

1. Quand l'interrupteur de configuration est activé, le formulaire affiche un interrupteur **Créer comme sous-issue ?** (`#create_sub_issue`), désactivé par défaut. L'activer révèle le champ **Parent Issue #** (`#parent_issue`). Interrupteur désactivé, le formulaire n'affiche que Titre et Corps. Passer `--parent` en CLI pré-remplit le champ et active l'interrupteur ; la question du formulaire est affichée sur toutes les forges et les forges non prises en charge dégradent avec un avertissement.
2. Saisissez le numéro de l'issue parente (`14387`, `#14387`) ou l'URL GitHub d'une issue d'un autre dépôt (ex. : `https://github.com/owner/repo/issues/14387`, après un transfert) dans le champ **Parent Issue #**.
3. Appuyez sur **`F3`** pour créer l'issue. Quand l'interrupteur est activé et que le numéro ou l'URL de l'issue parente est manquant ou invalide, l'issue est créée sans la liaison et un avertissement est ajouté au message final.
4. Si le **Transfert d'Issue** est activé (`TransferIssueScreen`) et que l'issue parente est dans le même dépôt (ou qu'aucune n'a été indiquée), GitPR effectue la liaison en sous-issue dans le **dépôt de destination final**, en utilisant le numéro de l'issue transférée. Quand l'URL de l'issue parente pointe vers un autre dépôt, la question de transfert est **ignorée** et l'issue créée reste dans le dépôt actuel, liée à l'issue parente de cet autre dépôt.
5. Quand `--remove-from-projects` est actif, GitPR parcourt toutes les pages de `projectItems` de l'issue créée et retire chaque élément via `deleteProjectV2Item`.

---

## 5. Comportement et Gestion des Échecs

- **Opérations indépendantes :** la liaison en sous-issue et le nettoyage des tableaux de Projet s'exécutent en étapes séparées. Si la liaison échoue ou n'est pas prise en charge, l'issue créée reste en place et le nettoyage s'exécute quand même quand `--remove-from-projects` a été demandé.
- **Dégradation gracieuse :** chaque échec est signalé par une ligne d'avertissement dans le résumé final ; l'issue créée n'est jamais annulée.
- **L'issue parente doit exister :** l'issue parente doit exister dans le même dépôt (après un transfert, dans le dépôt de destination), ou dans le dépôt indiqué par une URL complète d'issue GitHub. Un numéro ou une URL introuvable produit un avertissement et l'issue reste créée.
- **Issue parente dans un autre dépôt :** quand une URL d'issue GitHub d'un autre dépôt est indiquée, la question de transfert est ignorée — l'issue créée reste dans le dépôt actuel et est liée comme sous-issue de l'issue parente de ce dépôt, même si l'appel de liaison échoue.
- **URL invalide :** une URL d'une autre forge (GitLab, Bitbucket, Azure DevOps) ou un texte non reconnu compte comme issue parente invalide ; l'issue est créée sans la liaison, l'avertissement est affiché et la question de transfert garde son comportement normal.
- **Permissions :** le token GitHub a besoin du scope `repo` et, pour le nettoyage des tableaux de Projet, du scope `project` (PAT classique) ou des permissions fine-grained équivalentes.

---

## 6. Compatibilité entre Forges

| Forge | Sous-issues natives | Retirer des tableaux de Projet |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ avertissement, issue conservée | ❌ avertissement, issue conservée |
| Bitbucket | ❌ avertissement, issue conservée | ❌ avertissement, issue conservée |
| Azure DevOps | ❌ avertissement, issue conservée | ❌ avertissement, issue conservée |

- **GitHub :** Utilise l'API GraphQL de GitHub (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps :** Chaque opération lève `ScmNotSupportedError`. GitPR dégrade gracieusement — l'issue créée est conservée et un avertissement est affiché dans le résumé final.

---

## 7. Documentation Associée

- [gitpr-issue-option.fr_fr.md](gitpr-issue-option.fr_fr.md) — options de création d'issues et moteurs de contexte.
- [issue-tui-help.fr_fr.md](issue-tui-help.fr_fr.md) — champs et raccourcis de la TUI Issues.
- [issue-transfer.fr_fr.md](issue-transfer.fr_fr.md) — transfert d'une issue créée vers un autre dépôt.
