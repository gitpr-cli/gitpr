# 🔗 Sous-issues GitHub Natives et Nettoyage des Projects

Lorsque vous travaillez sur de grandes fonctionnalités ou des épopées organisées sous une **Issue Parente**, créer des issues isolées pour chaque commit ou PR peut encombrer le tableau Kanban **GitHub Projects v2**.

GitPR permet de lier l'issue nouvellement créée directement comme **sous-issue GitHub native** et, facultativement, de la retirer des tableaux ajoutés par les automatisations du dépôt.

---

## 1. Options de la CLI

| Flag | Description |
| :--- | :--- |
| `--parent INTEGER` | Numéro de l'Issue Parente à laquelle la nouvelle issue sera liée comme sous-issue native. |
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

---

## 3. Parcours dans l'Interface Terminal (`IssueApp`)

Quand `--issue` (`-is`) ouvre l'interface interactive :

1. Le champ **Parent Issue #** (`#parent_issue`) est pré-rempli quand `--parent` est passé, et peut aussi être saisi ou modifié directement dans la TUI (ex. : `14387` ou `#14387`). Une saisie vide ou invalide désactive simplement la liaison.
2. Appuyez sur **`F3`** pour créer l'issue.
3. Si le **Transfert d'Issue** est activé (`TransferIssueScreen`), GitPR effectue la liaison en sous-issue dans le **dépôt de destination final**, en utilisant le numéro de l'issue transférée.
4. Quand `--remove-from-projects` est actif, GitPR parcourt toutes les pages de `projectItems` de l'issue créée et retire chaque élément via `deleteProjectV2Item`.

---

## 4. Comportement et Gestion des Échecs

- **Opérations indépendantes :** la liaison en sous-issue et le nettoyage des tableaux de Projet s'exécutent en étapes séparées. Si la liaison échoue ou n'est pas prise en charge, l'issue créée reste en place et le nettoyage s'exécute quand même quand `--remove-from-projects` a été demandé.
- **Dégradation gracieuse :** chaque échec est signalé par une ligne d'avertissement dans le résumé final ; l'issue créée n'est jamais annulée.
- **L'issue parente doit exister :** l'issue parente doit exister dans le même dépôt (après un transfert, dans le dépôt de destination). Un numéro introuvable produit un avertissement et l'issue reste créée.
- **Permissions :** le token GitHub a besoin du scope `repo` et, pour le nettoyage des tableaux de Projet, du scope `project` (PAT classique) ou des permissions fine-grained équivalentes.

---

## 5. Compatibilité entre Forges

| Forge | Sous-issues natives | Retirer des tableaux de Projet |
| :--- | :--- | :--- |
| GitHub | ✅ `addSubIssue` (GraphQL) | ✅ `projectItems` + `deleteProjectV2Item` |
| GitLab | ❌ avertissement, issue conservée | ❌ avertissement, issue conservée |
| Bitbucket | ❌ avertissement, issue conservée | ❌ avertissement, issue conservée |
| Azure DevOps | ❌ avertissement, issue conservée | ❌ avertissement, issue conservée |

- **GitHub :** Utilise l'API GraphQL de GitHub (`addSubIssue`, `projectItems`, `deleteProjectV2Item`).
- **GitLab / Bitbucket / Azure DevOps :** Chaque opération lève `ScmNotSupportedError`. GitPR dégrade gracieusement — l'issue créée est conservée et un avertissement est affiché dans le résumé final.

---

## 6. Documentation Associée

- [gitpr-issue-option.fr_fr.md](gitpr-issue-option.fr_fr.md) — options de création d'issues et moteurs de contexte.
- [issue-tui-help.fr_fr.md](issue-tui-help.fr_fr.md) — champs et raccourcis de la TUI Issues.
- [issue-transfer.fr_fr.md](issue-transfer.fr_fr.md) — transfert d'une issue créée vers un autre dépôt.
