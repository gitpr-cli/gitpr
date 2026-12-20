# Documentation Technique : Créer des Issues à partir de Pull Requests (`gitpr -is --pr`)

Le modificateur `--pr` de `gitpr --issue` (`-is`) permet de générer une **issue rétroactive** à partir d'une Pull Request existante. Au lieu de lire les modifications locales non validées, GitPR récupère les métadonnées, la description et le diff de la pull request depuis votre fournisseur SCM, génère le brouillon de l'issue avec l'IA et ouvre la TUI standard des Issues pour réviser, enregistrer localement (`F2`) ou publier (`F3`).

Documentation en ligne : [https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=fr](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=fr)

---

## 1. Utilisation

Indiquez directement le numéro de la pull request ou omettez-le pour ouvrir le sélecteur interactif :

```bash
gitpr -is --pr 42
gitpr -is --pr
```

| Commande | Comportement |
| --- | --- |
| `gitpr -is --pr 42` | Récupère directement la PR `#42` et génère le brouillon de l'issue. |
| `gitpr -is --pr` | Ouvre le sélecteur TUI interactif avec les 30 dernières pull requests. |
| `gitpr -is --pr -1` | Rejeté avec erreur (le numéro de PR doit être positif). |
| `gitpr --pr 42` | Rejeté avec erreur (`--pr` nécessite `-is` / `--issue`). |

- `--pr` est mutuellement exclusif avec `--history` (`-ht`) et `--blame` (`-b`).
- GitPR ignore la vérification des fichiers non indexés (`check_unstaged_files`) en mode `--pr`, car tout le contexte provient de la pull request distante.

---

## 2. Sélecteur Interactif de Pull Requests (TUI)

Lorsque vous exécutez `gitpr -is --pr` sans numéro, GitPR valide votre jeton SCM et ouvre `PrPickerApp` directement dans le terminal :

- Liste jusqu'à **30** pull requests récentes (`state="all"`, de la plus récente à la plus ancienne).
- Filtre textuel local par `#numéro`, titre, branche source/cible ou état.
- Liste déroulante de filtrage par état : `Tous les états`, `Ouverte`, `Fusionnée` et `Fermée`.
- Raccourcis clavier : `Entrée` sélectionne la PR surlignée ; `Échap` annule sans générer d'issue.

---

## 3. Prise en Charge par Fournisseur

| Fournisseur | Métadonnées et diff de PR | Création d'issues | Remarques |
| --- | --- | --- | --- |
| **GitHub** | Oui | Oui | Utilise `ScmProvider.list_pull_requests`, `get_pull_request` et `get_pull_request_diff`. |
| **GitLab** | Oui | Oui | Utilise les appels API de `ScmProvider` pour les métadonnées et le diff des merge requests. |
| **Bitbucket Cloud** | Oui | Oui | Utilise les appels API de `ScmProvider` pour les métadonnées et le diff des pull requests. |
| **Azure DevOps** | Dégradation propre | Non | Les opérations non prises en charge renvoient `ScmNotSupportedError` proprement. |

---

## 4. Contexte IA et Comportement de l'Issue Registry

Après sélection d'une PR, GitPR construit le contexte `pr` et ouvre la TUI standard `IssueApp` pour révision et publication :

- Le contexte `pr` inclut le numéro de PR, le titre, l'état, les branches source et cible, la date, l'URL (si disponible), la description de la PR et le diff.
- Les diffs volumineux réutilisent le pipeline de partitionnement Map-Reduce lorsque le seuil de tokens configuré est dépassé.
- **Issue registry (`record_in_registry=False`) :** les issues rétroactives ne sont **pas** enregistrées dans `.gitpr/conf/issue.yml`, afin que votre prochaine PR ne propose pas de fermer une issue issue d'une pull request déjà existante.
- **Transfert inter-dépôts :** si `issue.transfer_enabled` est activé, l'écran `TransferIssueScreen` reste pleinement disponible juste après la création de l'issue avec `F3`.

---

## 5. Documentation Associée

- [TUI de Génération d'Issues (`gitpr -is`)](issue-tui-help.fr_fr.md)
- [Options de Création d'Issues (`gitpr -is`)](gitpr-issue-option.fr_fr.md)
- [Transfert d'Issues entre Dépôts](issue-transfer.fr_fr.md)
- [Fermeture Automatique d'Issues (`--close-issue`)](issue-autoclose.fr_fr.md)
