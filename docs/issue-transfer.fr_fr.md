# Documentation Technique : Transfert d'Issue entre Dépôts

Lorsqu'elle est activée pour un dépôt, cette option permet à `gitpr -is` de transférer une issue nouvellement créée vers un autre dépôt du même fournisseur SCM juste après sa publication. Lors de l'ouverture ultérieure d'une pull request depuis le dépôt d'origine, la fermeture automatique d'issue utilise l'**URL complète** de l'issue transférée pour la lier et la fermer entre dépôts.

---

## 1. Activer par Dépôt

La fonctionnalité est **opt-in** et stockée par dépôt (`STORE_PROJECT`) dans `.gitpr/conf/gitpr.config.yml` — elle est désactivée par défaut afin que les dépôts qui n'en ont pas besoin conservent le flux `gitpr -is` normal sans appel API supplémentaire.

Vous pouvez l'activer depuis l'écran de configuration (`gitpr config` → **Issue** → **Transfer Issue to Another Repository**), ou directement dans `.gitpr/conf/gitpr.config.yml` :

```yaml
issue:
  transfer_enabled: true
```

**Priorité :**
1. Configuration du projet (`.gitpr/conf/gitpr.config.yml` → `issue.transfer_enabled`)
2. Repli global (`~/.gitpr/.env` → `GITPR_ISSUE_TRANSFER`)
3. Défaut : `false`

---

## 2. Support par Fournisseur

| Fournisseur | Issues dans GitPR | API native de transfert | Notes |
| --- | --- | --- | --- |
| **GitHub** | Oui | **Oui** — GraphQL `transferIssue` | Requiert les droits d'écriture/triage sur les deux dépôts ; **même propriétaire (utilisateur ou org) uniquement** ; privé → public est bloqué par GitHub. |
| **GitLab** | Oui | **Oui** — REST `POST /projects/:id/issues/:issue_iid/move` | Ferme l'issue d'origine et en crée une nouvelle dans le projet cible avec des notes système croisées. Permet le déplacement entre namespaces accessibles. |
| **Bitbucket Cloud** | Oui | **Non** | L'API REST v2.0 n'a pas d'endpoint natif move/transfer ; l'étape est ignorée proprement. |
| **Azure DevOps** | Non | **Non** | Les issues ne sont pas prises en charge dans GitPR pour Azure DevOps ; l'étape est ignorée proprement. |

---

## 3. Flux d'Utilisation (`gitpr -is`)

1. Exécutez `gitpr -is` et modifiez le brouillon de l'issue comme d'habitude.
2. Appuyez sur **F3** pour créer l'issue dans le dépôt actuel.
3. Si `issue.transfer_enabled` vaut `true` et que le fournisseur prend en charge le transfert, GitPR récupère jusqu'à **100** dépôts éligibles non archivés (hors dépôt source) :
   - Les dépôts du **même propriétaire/namespace** apparaissent en premier (marqués d'une `★`).
   - Sur **GitLab**, les autres dépôts accessibles suivent.
   - Sur **GitHub**, seuls les dépôts du même propriétaire/organisation sont listés (règle de l'API).
4. Une fenêtre modale s'ouvre avec **"Do not transfer (keep in this repository)"** sélectionné par défaut.
   - Choisissez un dépôt cible et cliquez sur **Confirm** pour transférer.
   - Cliquez sur **Do not transfer** ou appuyez sur **Esc** pour conserver l'issue dans le dépôt actuel.
5. Si le transfert échoue (permissions, réseau, visibilité, etc.), l'issue créée est **conservée** dans le dépôt actuel, l'enregistrement local continue de pointer vers elle et un avertissement s'affiche.

---

## 4. Fermeture Automatique (`--close-issue`)

Lorsqu'une issue est transférée, GitPR enregistre dans `.gitpr/conf/issue.yml` :
- `repo`, `number` et `url` pointant vers le dépôt de **destination**.
- `origin_repo` pointant vers le dépôt d'**origine** où l'issue a été créée.

Lorsque vous lancez `gitpr` (flux PR) dans le dépôt d'**origine** :
- GitPR reconnaît l'issue transférée via `origin_repo` et vérifie son statut dans le dépôt de destination.
- Au lieu de `close #N`, il ajoute la ligne avec l'**URL complète** :
  - **GitHub :** `close https://github.com/owner/depot-cible/issues/42`
  - **GitLab :** `Closes https://gitlab.com/groupe/projet-cible/-/issues/42`
- Si le corps de la PR ferme déjà cette URL complète, GitPR ne la duplique pas.

---

## 5. Documentation Associée

- [Fermeture Automatique d'Issue (`--close-issue`)](issue-autoclose.fr_fr.md)
- [Écran de Configuration (`gitpr config`)](config-tui.fr_fr.md)
- [Intégration SCM Multi-Forge](scm-multiforge.fr_fr.md)
