# Documentation technique : Revue de Pull Request Distante (gitpr review-pr)

`gitpr review-pr <number>` passe en revue une pull request déjà ouverte sur la forge, en récupérant son diff directement depuis l'API. La branche sous revue n'a pas besoin d'exister sur votre machine — la commande n'en fait jamais l'extraction (`checkout`), ne la télécharge jamais, ne change jamais de branche et ne modifie jamais votre arbre de travail. C'est le mode dédié au relecteur invité sur la pull request d'un pair, où le code à lire réside de l'autre côté du réseau.

La revue elle-même n'est pas un second moteur : c'est `gitpr -r` alimenté par un diff venu d'ailleurs. Le même appel d'IA, la même skill `.gitpr.review.md` (plus le contexte de la policy active), les mêmes règles de linter et le même rendu de rapport — raison pour laquelle une revue distante et une revue locale portant sur un diff identique se lisent de la même manière. Depuis que le baseline et la policy ont été ajoutés à tous les flux de revue, la revue distante résout aussi la policy active et applique le baseline avant tout appel réseau (§4), ajoute une évaluation de risque au `.txt` (§5) et, avec `--post-comment`, ne publie qu'une partie du rapport (§7).

---

## 1. Vue d'ensemble

Cette sous-commande est un ajout à la CLI, non une modification : chaque option héritée conserve sa signification et les flux locaux (`gitpr -r`, `gitpr -f`, `gitpr fix`) ne sont aucunement altérés. La lecture constitue le comportement par défaut — sans aucune option, la forge est exclusivement consultée en *lecture*, et rien n'est publié nulle part.

L'exécution résout les choses dans un ordre fixe : la policy active (§4.1), la forge et son jeton (§3), le gate de baseline avant la première requête réseau (§4.2), puis la pull request et son diff, l'appel d'IA, le linter (règles YAML uniquement) et — uniquement lorsque `--post-comment` est fourni — le commentaire.

### 1.1 Référence des Commandes — `gitpr review-pr`

Toutes les options de la sous-commande, telles qu'affichées par `gitpr review-pr -h` (ou `--help`) :

```bash
gitpr review-pr 123                    # passer en revue la pull request et enregistrer le .txt
gitpr review-pr 123 --provider deepseek  # passer en revue avec un moteur d'IA spécifique
gitpr review-pr 123 --post-comment     # publier également la revue sur la pull request
```

| Option | Description |
| --- | --- |
| **`<number>`** | Le numéro de la pull request tel qu'affiché sur la forge (`123`). Obligatoire et entier — un argument non numérique constitue une erreur d'utilisation |
| **`--provider <name>`** | Force le moteur d'IA pour cette exécution (`gemini`, `deepseek` ou `ollama`). Sans cette option, la valeur par défaut configurée est utilisée |
| **`--post-comment`** | Publie la revue sous forme de commentaire sur la pull request. **Sans cette option, la forge n'est jamais modifiée** |

| Caractéristique | Description |
| --- | --- |
| **Source de données** | Le diff servi par l'API de la forge pour cette pull request — jamais le diff de votre arbre de travail |
| **Forge** | Celle configurée via `gitpr --init` (GitHub, GitLab, Bitbucket). Azure DevOps est refusé — voir §3 |
| **Appel d'IA** | Un seul appel, sur le modèle avancé du fournisseur configuré, mis en cache sous `review/` ; la clé de cache est portée par le numéro de la pull request et par la policy active (§2.4) |
| **Fichiers enregistrés** | `{branch}_{datetime}_PR_REVIEW.txt` dans `.gitpr/reports/review/` (ou là où pointe `OUTPUT_FILE_NAME_REVIEW`) |
| **Publication** | Rien, à moins que `--post-comment` ne soit spécifié — et le commentaire n'est créé qu'après la réussite de la revue |
| **Arbre local** | Sans checkout, sans fetch, sans changement de branche, sans modification. Une étape partagée lit toutefois l'arbre de travail local : les noms des fichiers de documentation modifiés utilisés comme métadonnées du prompt (§2.3) |
| **Policy et baseline** | Résolus avant le réseau ; une policy invalide ou un baseline inutilisable arrête l'exécution avec le code de sortie 1 (§4) |
| **Évaluation de risque** | Calculée après la revue et écrite uniquement dans le `.txt`, jamais dans le commentaire (§5) |
| **Code de sortie 1** | Policy invalide, aucune forge configurée ou forge non résoluble, forge sans diff relisible, baseline inutilisable, pull request inexistante, non ouverte ou illisible, diff vide ou entièrement filtré, API inaccessible, aucune clé d'IA, l'IA ne retournant rien, ou un commentaire qui n'a pas pu être publié |

---

## 2. Ce Qu'est une Revue Distante

### 2.1 Le Diff Vient de l'API

La forge est d'abord interrogée pour les métadonnées de la pull request, puis pour son diff :

| Étape | Ce qu'elle établit |
| --- | --- |
| `get_pull_request` | Que le numéro existe, dans quel état il se trouve et quelles branches il réunit |
| `get_pull_request_diff` | Le diff unifié à passer en revue |

Résoudre le numéro directement est ce qui rend « n'existe pas » distinguable de « a été fusionnée la semaine dernière » : lister les pull requests ouvertes ne renvoie que les ouvertes, si bien qu'un numéro absent de cette liste pourrait être l'un ou l'autre. Les métadonnées fournissent aussi les deux branches que le rapport doit nommer.

La requête de métadonnées n'est pas décorative — c'est elle qui empêche un numéro obsolète de dépenser des jetons (§6.2).

### 2.2 Le Diff Est Normalisé

Un diff qui n'est jamais passé par git arrive dans la forme que la forge a choisie d'envoyer. Quatre choses sont réglées avant que l'IA ne le voie :

| Étape | Pourquoi |
| --- | --- |
| **Fins de ligne unifiées en LF** | GitLab et Bitbucket servent du CRLF sur les branches écrites sous Windows, et le chunker découpe sur `^diff --git a/`, qu'un `\r` égaré désaligne |
| **Le contenu est confirmé comme diff** | Un fournisseur qui prétend servir des diffs mais répond par de la prose s'arrête ici au lieu d'être passé en revue comme du code ; tout contenu comportant une ligne `diff --git` ou `@@` passe |
| **Hunks binaires repliés** | Les sections survivantes passent par `collapse_binary_hunks`, si bien qu'un blob binaire qui a échappé aux globs de chemin n'atteint jamais le modèle sous forme de flux de caractères U+FFFD |
| **Smart excludes appliqués** | Les lockfiles et assets minifiés sont filtrés du diff *passé en revue*, pas d'un diff local (§2.3) |

### 2.3 Les Smart Excludes S'Exécutent en Python Ici

Tout diff local reçoit ses smart-excludes appliqués par git lui-même, en tant que pathspecs `:(exclude)`. Un diff qui arrive par l'API ne passe jamais par git, si bien que les mêmes motifs sont appliqués en Python, section par fichier, et que les fichiers écartés sont nommés dans un avertissement :

```text
⚠️  3 file(s) skipped by the smart excludes: package-lock.json, poetry.lock, dist/app.min.js
```

La liste des motifs est celle qu'utilisent les flux locaux (`~/.gitpr/conf/gitpr.smart-excludes.json`, fusionnée avec la `.gitpr/conf/gitpr.smart-excludes.json` locale du projet lorsqu'elle existe), et `GITPR_SKIP_SMART_EXCLUDES` le désactive ici aussi. Une pull request dont tous les fichiers sont des lockfiles n'a plus rien à passer en revue, et le dit au lieu d'envoyer un diff vide au modèle.

Le moteur partagé consulte bel et bien le dépôt local pour une pièce de métadonnées. Avec `action_type="review"`, `generate_pr_content` appelle `get_changed_docs_list()`, qui exécute `git diff --name-only HEAD --` sur l'arbre local et filtre le résultat selon les motifs de documentation. Lorsque l'arbre local comporte au moins un fichier de documentation modifié, l'exécution imprime :

```text
📄 2 documentation file(s) excluded from diff (Smart Excludes).
📚 Learn more: https://gitpr.natanfiuza.dev.br/docs/smart-excludes
```

Ces noms de fichiers — uniquement les noms, jamais leur contenu — sont préfixés à l'instruction système sous `Changed documentation (content excluded from diff):`. Ce sont des métadonnées locales sans effet sur le diff passé en revue : le diff vient toujours de l'API, et un arbre local propre (ou sans fichier `.md` modifié) n'imprime rien de plus.

### 2.4 Elle Est Mise en Cache Séparément de la Revue Locale

La clé de cache MD5 est construite à partir du prompt, et un prompt est construit à partir du diff — si bien qu'une revue distante d'une branche qui se trouve par hasard extraite localement produirait un prompt identique octet pour octet et serait servie par la revue locale en cache. Le flux distant ajoute donc une portée à la clé de cache :

```text
::diff-source::pr-123
```

La clé complète est `prompt + cache_scope + policy.cache_scope()` : tant qu'un policy pack est actif, la policy contribue aussi `::policy::<name>@<version>::<checksum>` (§4.1). La portée est ajoutée **uniquement** à la clé de cache — jamais au texte envoyé à l'IA. La conséquence pour un utilisateur déjà installé est nulle : les flux locaux passent une portée vide, leurs clés restent donc identiques octet pour octet à celles de toujours, et aucune entrée de cache existante n'est invalidée. Un succès de cache imprime `⚡ Response retrieved from local cache.` et saute l'appel d'IA.

### 2.5 Le Diff Passé en Revue Est Enregistré

La revue est stockée dans le cache avec le diff qui l'a produite, ce qui permet à `gitpr fix` de corriger la révision qui a réellement été passée en revue plutôt que de recalculer un diff depuis votre arbre. Pour une revue distante, ce n'est pas une commodité mais la seule source correcte : la branche peut ne pas exister localement du tout. Voir la [documentation de la Commande de Correction](fix-command.fr_fr.md) pour ce qui la relit.

L'enregistrement est classé sous le dépôt et la branche sur **laquelle vous êtes** — les mêmes champs que porte toute revue en cache, car c'est ce que `gitpr fix` résout pour la retrouver. Les branches de la pull request elle-même sont enregistrées à l'intérieur de l'entrée (comme le `{branch}` du nom du rapport et dans la source du diff), mais ne l'adressent pas : passer en revue la PR #123 en étant sur `develop` classe la revue sous `develop`.

---

## 3. Quelles Forges Peuvent Être Passées en Revue

Une revue a besoin d'un diff unifié, et toutes les forges n'en servent pas un.

| Forge | Revue distante | Pourquoi |
| --- | --- | --- |
| **GitHub** | Oui | `GET /repos/{owner}/{repo}/pulls/{n}` avec `Accept: application/vnd.github.v3.diff` |
| **GitLab** | Oui | `GET merge_requests/{id}/changes`, avec les en-têtes de fichier synthétisés (§3.1) |
| **Bitbucket** | Oui | `GET .../pullrequests/{n}/diff` avec `Accept: text/plain` |
| **Azure DevOps** | **Non** | Son API renvoie une liste de fichiers modifiés avec des compteurs de lignes, non un diff unifié. Refusé avant tout appel réseau, avec un message renvoyant à la revue locale |

La capacité est déclarée par le fournisseur lui-même (`supports_reviewable_diff` sur `ScmProvider`), si bien qu'une forge ajoutée plus tard énonce sa propre réponse au lieu d'être devinée. Derrière ce drapeau se trouve un second filet, moins coûteux : le contenu récupéré est contrôlé pour une structure de diff réelle, donc un fournisseur qui déclare la capacité puis répond par un résumé de fichiers est rattrapé quand même (§2.2).

### 3.1 GitLab : Les En-Têtes de Fichier Sont Synthétisés

L'API GitLab renvoie le champ `diff` de chaque fichier modifié comme un hunk nu, avec l'identité du fichier dans des champs distincts `old_path` / `new_path`. Lu tels quels, les hunks remis à la revue auraient été anonymes — l'IA n'aurait pas pu dire à quel fichier appartient un changement, et ni le filtre de smart-excludes ni le chunker n'auraient pu fonctionner, puisque tous deux s'appuient sur la ligne `diff --git a/…`. Le fournisseur reconstruit cet en-tête avant chaque hunk :

```diff
diff --git a/src/app.py b/src/app.py
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,2 @@
```

GitLab signale aussi lorsqu'il a tronqué un diff pour dépassement de la limite de taille de l'API (`overflow: true`). Un diff tronqué n'est pas un diff : il est refusé d'emblée — `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` — plutôt que d'être passé en revue à moitié et le résultat publié comme s'il était entier.

---

## 4. Policy et Baseline

Les policy packs et le baseline technique font partie de chaque flux de revue de GitPR, et la revue distante participe aux deux sans recevoir une seule nouvelle option.

### 4.1 La Policy Active Est Résolue d'Abord

Avant de toucher à la forge, la CLI résout la policy active depuis le `.gitpr/policy.lock.yml` du dépôt. Une policy qui ne peut pas être résolue arrête l'exécution : `❌ {error}` sur stderr et code de sortie 1. Lorsqu'un pack est actif, la commande imprime `🧭 Policy: {name}@{version}` en bleu, la skill de revue reçoit le contexte `review` du pack ajouté à son instruction, et la clé de cache gagne la portée de la policy (§2.4). `GITPR_POLICY_ENABLED=false` désactive la fonctionnalité ; le modèle complet de pack se trouve dans la [documentation de Policy Packs](policy-packs.fr_fr.md).

### 4.2 Le Gate de Baseline S'Exécute Avant le Réseau

Le baseline est résolu à l'intérieur du use case, avant `get_pull_request` : `load_baseline(required=True)` s'exécute d'abord. Lorsque le gate est activé (le défaut) et que `.gitpr/baseline.json` — ou `GITPR_BASELINE_PATH` — existe, il est lu avec les overrides locaux de `.gitpr/baseline.overrides.yml` lorsque `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` est activé. Un baseline inutilisable (mal formé, checksum refusé, overrides mal formés) lève `BaselineError` et arrête l'exécution avec le code de sortie 1 avant toute dépense de jeton. Avec `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` désactivé, un fichier dont le checksum diverge est tout de même appliqué et un avertissement signale la divergence (§6.3). Un dépôt sans fichier de baseline s'exécute avec le gate inactif : aucune annotation, aucune ligne `🧾` et aucun finding de baseline dans le risque.

### 4.3 Alertes Annotées et Ligne de Baseline

Lorsque le gate est actif et que le linter a produit des findings, chaque finding est classé face au baseline et chaque ligne d'alerte reçoit en préfixe son statut entre crochets :

| Préfixe | Signification |
| --- | --- |
| `[new]` | Le finding n'est pas enregistré dans le baseline — dette de ce changement |
| `[existing]` | Le finding est enregistré dans le baseline comme déjà connu |
| `[ignored]` | Une décision de baseline ignore ce finding |
| `[accepted_debt]` | Le finding est enregistré comme dette technique acceptée (avec propriétaire et échéance) |

Une entrée `resolved` — un finding de baseline qui n'apparaît plus — ne préfixe jamais une alerte ; elle n'apparaît que dans la ligne de comptage. Une alerte sans correspondance classée conserve son texte d'origine. Les statuts voyagent avec l'alerte jusque dans le `.txt` et dans le commentaire.

Deux choses sont construites à partir du même classement : la CLI imprime la ligne de comptage `🧾 Baseline: {counts}` (bleu, atténué) sur le terminal — par exemple `Baseline: 1 new, 3 existing` — et la section de risque du `.txt` commence par une copie en gras de cette ligne. Seuls les findings nouveaux (`is_blocking`) alimentent le score de risque ; les autres (existing, ignored, accepted_debt) sont attachés à l'évaluation de risque comme preuve informative de poids nul, afin que la dette héritée ne gonfle pas le score. Le modèle de baseline est décrit dans la [documentation des Suppressions de Baseline](baseline-suppressions.fr_fr.md).

---

## 5. Évaluation de Risque

### 5.1 La Section dans le `.txt`

Lorsque `GITPR_RISK_INCLUDE_IN_REVIEW` est activé (le défaut), la CLI calcule le risque de la pull request après le retour de la revue et écrit une section `## ⚡ Risk Assessment` dans le rapport, avant le bloc du linter et la revue de l'IA :

| Élément | Contenu |
| --- | --- |
| Niveau et score de risque | `**Risk Level:** \`LEVEL\` \| **Score:** \`{score}/100\` (v{version})` plus la ligne de baseline en gras lorsque le gate a classé des findings |
| Principaux facteurs de risque contributeurs | Jusqu'à cinq lignes de preuve, `+N pts` pour les contributeurs positifs |
| Fichiers critiques / à haut risque | Jusqu'à huit chemins de fichier (plus le comptage du reste) |
| Avis | Un avertissement lorsqu'aucun test associé n'a été détecté dans le diff, et les avis de signal de l'analyse |

Le calcul de risque ne lève jamais d'exception non gérée : s'il échoue, le rapport est tout de même rendu sans la section.

### 5.2 Le Contexte de Risque dans le Prompt de l'IA

Le moteur calcule aussi une évaluation de risque pour le prompt lui-même. Dans `generate_pr_content` avec `action_type="review"`, lorsque `GITPR_RISK_INCLUDE_IN_REVIEW` est activé, le moteur construit un `DiffSource` dont l'origine est `remote_pr` (la portée de cache commence par `::diff-source::`) et appelle `execute_calculate_risk(..., include_history=False)` — le diff distant n'a pas d'historique git local à parcourir. Le résumé compact est ajouté à l'instruction système :

```text
[GitPR Deterministic Risk Assessment]
Score: 42/100 (MEDIUM)
Key Factors: ...
Critical Files: ...
Tests Detected: No
Note: This score is pre-computed locally. Do not alter this score. Prioritize review scrutiny on critical files.
```

Un échec à cette étape est avalé en silence ; il ne bloque jamais la revue. L'évaluation de risque de la revue distante elle-même en §5.1 est un calcul distinct exécuté plus tard, avec les findings de baseline transmis (`new_findings`) et l'historique local complet disponible (`include_history=True`).

### 5.3 Elle N'est Pas dans le Commentaire

La section de risque n'existe que dans le `.txt`. Le commentaire publié ne la porte jamais — voir la note sur la lacune en §7.

---

## 6. Le Rapport, les Avertissements et les Défaillances

### 6.1 Le Rapport

La sortie est le même fichier que celui qu'écrit la revue locale, par le même code de rendu — la section de risque (distante), le bloc du linter et la revue de l'IA — avec une différence dans le nom : l'emplacement `{branch}` porte la branche **source** de la pull request, assainie pour le système de fichiers (`feature/login` devient `feature-login`), car le rapport appartient à la révision passée en revue et non à la branche que vous avez par hasard extraite. Une pull request dont la branche n'est pas nommée se rabat sur `pr-123`.

```text
✅ Code Review successfully generated: 'feature-login_20260917143210_PR_REVIEW.txt'
```

Le fichier est écrit dans `.gitpr/reports/review/` sous le répertoire courant (ou là où pointe `OUTPUT_FILE_NAME_REVIEW`). Outre cette ligne finale de succès, une exécution imprime ce qui suit :

| Ligne | Quand |
| --- | --- |
| `🧭 Policy: {name}@{version}` | Un policy pack est actif (§4.1) |
| Avertissements de la résolution de forge | Imprimés pendant que la forge est résolue, avant le pipeline (§6.3) |
| `🧠 File {file} (Skill) found and loaded!` | Un fichier de skill de revue a été trouvé et chargé (§8) |
| `📄 {count} documentation file(s) excluded from diff (Smart Excludes).` et `📚 Learn more: …` | L'arbre local comporte des fichiers de documentation modifiés (§2.3) |
| `⚡ Response retrieved from local cache.` | La revue venait du cache et aucun appel d'IA n'a été fait (§2.4) |
| `📦 Huge diff detected! Processing in {count} batches (Map-Reduce)...`, `📚 Understand why: …` et `⏳ Analyzing batch {i}/{n}...` | Le diff a été découpé en lots (uniquement en cas d'échec de cache) |
| `🧾 Baseline: {counts}` | Le gate de baseline a classé au moins un finding (§4.3) |
| `⚠️ Attention! Found {count} alerts in the Linter rules.` ou `✅ Local Linter passed with no rule violations!` | Le verdict du linter |
| `✅ Code Review successfully generated: '{output_filename}'` | Le rapport a été écrit |

Le texte de la revue lui-même n'est jamais renvoyé au terminal, exactement comme dans les flux locaux. Les messages issus de la CLI sont localisés selon la langue de l'interface ; ceux cités dans ce document sont les originaux anglais.

### 6.2 Refus Qui Ne Coûtent Rien

Tout ce que l'utilisateur peut corriger est refusé **avant** l'appel à l'IA, si bien qu'un mauvais numéro, une pull request fermée ou une forge avec le mauvais jeton ne coûtent aucun jeton :

| Situation | Message |
| --- | --- |
| La policy active ne peut pas être résolue | `❌ {error}` sur stderr, sortie 1 |
| Le dépôt n'a pas de remote origin | `❌ Remote repository not identified to create the pull request via API.` |
| La forge ne peut pas être résolue ou le remote ne peut pas être analysé | `⚠️ {error}`, sortie 1 |
| Le baseline existe mais ne peut pas être appliqué | Le message du gate de baseline (`BaselineError`), sortie 1 |
| La forge ne sert pas de diff relisible | `{provider} does not serve a reviewable diff: its API returns a list of changed files instead of a unified diff. Review this pull request locally, or use a forge that serves diffs.` |
| Le numéro n'existe pas | `Pull request #123 was not found in {repo}.` |
| Le jeton ne peut pas la lire (401/403) | `No permission to read pull request #123 in {repo}. Check the token configured for {provider} (gitpr --init).` |
| Toute autre erreur de lecture de la pull request | `Could not read pull request #123: {error}` |
| Elle est fermée ou fusionnée | `Pull request #123 is not open (state: closed). Only open pull requests can be reviewed.` |
| Le diff n'a pas pu être récupéré | `Could not fetch the diff of pull request #123: {error}` |
| GitLab a tronqué le diff | `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` |
| Le diff est revenu vide | `Pull request #123 has no diff to review.` |
| Il est revenu sous forme de résumé de fichiers | `{provider} returned a file summary instead of a diff for pull request #123. It cannot be reviewed.` |
| Tous les fichiers correspondaient aux smart excludes | `Every file of pull request #123 matches the smart excludes — nothing left to review.` |
| Le modèle n'a rien renvoyé d'utilisable | `The AI returned no review for pull request #123.` |
| Le commentaire n'a pas pu être publié | Le message `ScmProviderError` de la forge, sortie 1, aucun rapport écrit (§7) |

Les états ouverts parmi les forges prises en charge — GitHub `open`, GitLab `opened`, Azure `active`, Bitbucket `OPEN` — sont comparés sans tenir compte de la casse, si bien qu'un seul contrôle les couvre tous. Un fournisseur qui ne rapporte aucun état est laissé passer, plutôt que refusé pour un champ qu'il n'a jamais promis.

### 6.3 Avertissements

Les avertissements sont des choses que l'utilisateur doit savoir et qui n'ont pas arrêté l'exécution. Ils sont recueillis dans la liste `warnings` du résultat et imprimés sur le terminal sous la forme `⚠️  {warning}` (jaune) après la réussite de l'exécution. Ils ne sont **pas** publiés dans le commentaire — le corps du commentaire n'est que les alertes annotées, la revue de l'IA et le pied de page (§7). Les avertissements de résolution de forge sont imprimés dès que les réglages sont résolus, avant le pipeline.

| Avertissement | Quand |
| --- | --- |
| `{path} does not match its own checksum and was applied anyway because GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH is off.` | Un fichier de baseline au checksum divergent a été appliqué parce que la garde est désactivée (§4.2) |
| `{count} file(s) skipped by the smart excludes: {files}` | Le filtre a écarté au moins un fichier |
| `Large diff: processed in {count} batches (map-reduce).` | Le diff est assez gros pour que le moteur le découpe |
| `Review published as a comment on pull request #123.` | `--post-comment` a publié le commentaire avec succès |
| Avertissements de la résolution de forge (par exemple, un hôte non reconnu qui se rabat sur GitHub) | Imprimés pendant que la forge est résolue ; répétés à chaque exécution jusqu'à ce que `gitpr --init` enregistre un override |

Le comptage des lots est demandé au chunker plutôt qu'observé sur la ligne terminal du moteur, car l'outil MCP n'a pas de terminal où le lire. Un chunker qui ne répond pas n'est pas une défaillance : l'avertissement est une courtoisie et jamais la raison de la mort d'une exécution.

### 6.4 Une Exécution Échouée N'Écrit Rien

Toute défaillance sort avec le code 1, imprime la raison sur stderr et n'écrit **aucun rapport** — un `.txt` sur le disque signifie qu'une revue existe, et « la revue a échoué » ne doit jamais pouvoir ressembler à « la revue n'a rien trouvé ». La commande ne réessaie jamais non plus : le pipeline lève avant le moteur, si bien qu'il n'y a pas de second appel à payer. Un commentaire échoué suit la même règle : l'erreur se propage avant le rendu du rapport, donc le `.txt` n'est pas écrit non plus (§7).

---

## 7. Publication — `--post-comment`

Avec `--post-comment`, la revue est publiée comme commentaire sur la pull request elle-même. C'est un commentaire, créé après la réussite de la revue et l'exécution du linter, et c'est **toujours un nouveau commentaire** — une revue antérieure du même outil reste là où elle est, car écraser un commentaire auquel quelqu'un a pu répondre n'est pas une décision de cette commande.

Le corps est composé des alertes annotées du linter et de la revue de l'IA par le même `compose_review_content` que la revue locale utilise, plus un pied de page :

```markdown
## 🚨 Local Static Analysis Alerts (YAML Rules)

- [new] 🚨 console.log usage detected in app.js (Line 42)

---

## 🤖 AI Code Review

…

---

*Automated review by GitPR 1.10.1 — AI provider: Gemini. AI-generated content: verify before acting on it.*
```

Le pied de page existe parce que le commentaire atterrit sur la pull request de **quelqu'un d'autre** : un lecteur qui n'a jamais exécuté la commande n'a aucun autre moyen de savoir qu'un modèle l'a écrit. Sa version est la `__version__` installée, le nom du fournisseur est capitalisé (`gemini` devient `Gemini`), et la phrase est localisée comme tout autre message de GitPR. Les lignes d'alerte portent le préfixe de baseline `[status]` lorsque le gate les a classées (§4.3).

Le commentaire **n'est pas** le rapport entier. Seuls les alertes annotées, la revue et le pied de page sont publiés ; le reste n'existe que dans le `.txt` :

| Contenu réservé au rapport | Pourquoi il n'est pas dans le commentaire |
| --- | --- |
| `## ⚡ Risk Assessment` | Calculée côté CLI et transmise uniquement au moteur de rendu du rapport (§5) |
| Ligne `🧾 Baseline: {counts}` | Imprimée par la CLI et préfixée (en gras) à la section de risque du `.txt` (§4.3) |
| Avertissements (`⚠️  {warning}`) | Imprimés sur le terminal uniquement (§6.3) |
| `🧭 Policy: {name}@{version}` | Imprimée sur le terminal uniquement (§4.1) |

Combler cette lacune serait une modification du constructeur de commentaire, non de cette documentation ; cette note décrit le comportement tel qu'il est aujourd'hui.

Aucun SHA de commit n'y apparaît. Le résultat de la forge n'en porte aucun, et en inventer un dans un commentaire public serait pire que de l'omettre.

Si la revue échoue, rien n'est publié — le commentaire n'existe qu'en aval d'une revue qui a produit quelque chose. Si le *commentaire* échoue (un jeton capable de lire mais pas d'écrire), le `ScmProviderError` se propage, la CLI imprime `❌ {exc}` sur stderr et sort avec le code 1, et — comme le rapport n'est rendu qu'après le retour de `review_remote_pr` — aucun `.txt` n'est écrit : la revue reste dans le cache mais n'a été ni publiée ni enregistrée.

---

## 8. Modèle de Skill — `.gitpr.review.md`

La revue distante utilise la même instruction système que la revue locale : `.gitpr.review.md` (persona et angle de revue), téléchargée par `gitpr --skill` — sensible à la langue et sans jamais écraser un fichier existant. Lorsque le fichier est trouvé, l'exécution imprime `🧠 File {file} (Skill) found and loaded!` ; sans `.gitpr.review.md`, le `.gitpr.md` hérité dans `.gitpr/skill/` sert de repli, et sans l'un ni l'autre le moteur revient à sa persona de relecteur intégrée. Tant qu'un policy pack est actif, le contexte de revue du pack est ajouté à l'instruction de la skill (§4.1), et le contexte déterministe de risque l'est aussi (§5.2). Il n'existe pas de type de skill propre au distant ; une revue qui se lirait différemment selon l'origine du diff nierait l'intérêt de partager le moteur.

---

## 9. Intégration MCP

`review_remote_pr` est le 14e outil MCP et il est **en lecture seule** : il passe en revue une pull request ouverte et renvoie la revue et les alertes du linter, et n'a aucun moyen de publier quoi que ce soit. Il n'existe pas d'argument `post_comment`, à dessein — un outil qu'un agent appelle de lui-même ne doit pas pouvoir écrire sur la pull request de quelqu'un.

```json
{"status": "success", "pr_number": 123, "pr_url": "…", "head_branch": "feature/login",
 "base_branch": "main", "origin": "remote_pr", "linter": {…}, "warnings": [], "review": "…"}
```

Contrairement à la CLI, il n'écrit aucun `.txt` — les outils MCP n'écrivent pas d'artefacts — et il résout la forge lui-même, si bien qu'un dépôt sans forge configurée répond par une erreur JSON nommant `gitpr --init` au lieu d'un message de terminal : `Remote repository not identified. Run 'gitpr --init' to configure the SCM forge.` ou `No {provider} token is configured for this repository. Run 'gitpr --init' here to add one.` Un `pr_number` non numérique répond `'{pr_number}' is not a pull request number.` Le statut est `error` avec un `message` pour chaque refus de §6.2 ; le gate de baseline s'exécute toujours dans le use case, et ses erreurs reviennent sous forme de JSON d'erreur. L'outil MCP n'exécute pas l'étape de résolution de policy de la CLI, il n'imprime donc pas de ligne `🧭 Policy:`. La charge utile `linter` porte les annotations `[status]` lorsque le gate a classé les alertes, et les lignes de terminal de §6.1 ne sont jamais imprimées. Voir la [documentation d'Intégration MCP](mcp-integration.fr_fr.md).

---

## 10. Variables d'Environnement

La revue distante **n'introduit aucune variable dédiée**. Elle lit ce que le reste de la CLI lit déjà :

- La forge vient de `scm.provider` dans `.gitpr/conf/gitpr.config.yml` → détection à partir du remote origin (`gitlab`, `bitbucket`, `dev.azure.com`/`visualstudio.com`, `github` ; un hôte qui ne nomme aucune forge se rabat sur `github` avec un avertissement à chaque exécution jusqu'à ce que `gitpr --init` enregistre un override) → `github`.
- Le jeton vient de l'emplacement de la forge choisie, avec le `GITPR_SCM_TOKEN` brut essayé en premier pour toute forge. Les noms hérités retirés (`GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN_ENCRYPTED`, `GITPR_SCM_BASE_URL`) sont migrés une fois vers l'emplacement de la forge qu'ils nomment ; aucun lecteur ne les utilise plus.

| Variable | Objet |
| --- | --- |
| `GITHUB_TOKEN_ENCRYPTED` / `GITLAB_TOKEN_ENCRYPTED` / `BITBUCKET_TOKEN_ENCRYPTED` / `AZURE_DEVOPS_TOKEN_ENCRYPTED` | Emplacement de jeton par forge écrit par `gitpr --init` (chiffré avec Fernet) ; le jeton d'une forge ne répond jamais pour une autre |
| `GITHUB_BASE_URL` / `GITLAB_BASE_URL` / `BITBUCKET_BASE_URL` / `AZURE_DEVOPS_BASE_URL` | URL de base de l'API par forge (instances auto-hébergées) |
| `GITPR_SCM_TOKEN` | Jeton brut et global essayé en premier pour toute forge (override CI/CD) |
| `GITPR_SCM_ORGANIZATION` / `GITPR_SCM_PROJECT` | Organisation et projet Azure DevOps (requis par ce fournisseur) |
| `GITPR_SCM_USERNAME` | Nom d'utilisateur Bitbucket (App Password = HTTP Basic) |
| `GITPR_SCM_PROVIDER` / `GITPR_SCM_TOKEN_ENCRYPTED` / `GITPR_SCM_BASE_URL` | Noms hérités retirés, migrés une fois vers l'emplacement de la forge qu'ils nomment (la migration n'écrase jamais un emplacement existant) |
| `OUTPUT_FILE_NAME_REVIEW` | Nom du rapport (par défaut `{branch}_{datetime}_PR_REVIEW.txt`, dans `.gitpr/reports/review/`) |
| `DEFAULT_AI_PROVIDER` | Moteur d'IA utilisé lorsque `--provider` n'est pas fourni |
| `GITPR_SKIP_SMART_EXCLUDES` | Désactive le filtre de smart excludes, local ou distant |
| `GITPR_BASELINE_ENABLED` | `true` par défaut ; `false` saute entièrement le gate de baseline |
| `GITPR_BASELINE_PATH` | Chemin du fichier de baseline (par défaut `.gitpr/baseline.json`, relatif à la racine du dépôt) |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` par défaut ; un checksum divergent rend le baseline inutilisable, désactivé il l'applique avec un avertissement |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` par défaut ; `false` ignore `.gitpr/baseline.overrides.yml` |
| `GITPR_POLICY_ENABLED` | `true` par défaut ; `false` cesse de suivre le policy pack actif |
| `GITPR_POLICY_CONTEXT_MAX_CHARACTERS` | Plafond du contexte de policy ajouté à la skill de revue |
| `GITPR_RISK_INCLUDE_IN_REVIEW` | `true` par défaut ; `false` désactive la section de risque dans le rapport et le contexte de risque dans le prompt |
| `GITPR_MAP_REDUCE_MAX_TOKENS` / `GITPR_MAP_REDUCE_MAX_TOKENS_<PROVIDER>` | Budget total de map-reduce spécifique au fournisseur (par défaut 90 000) |
| `GITPR_MAP_REDUCE_MAX_PART_TOKENS` / `GITPR_MAP_REDUCE_MAX_PART_TOKENS_<PROVIDER>` | Budget par lot spécifique au fournisseur (par défaut 50 000, plafonné au total) |

---

## 11. Documentation Associée

* [baseline-suppressions.fr_fr.md](baseline-suppressions.fr_fr.md) — le gate de baseline, les statuts et les décisions qui le sous-tendent.
* [policy-packs.fr_fr.md](policy-packs.fr_fr.md) — le manifeste de policy versionné sous lequel s'exécute la revue distante.
* [risk-scoring.fr_fr.md](risk-scoring.fr_fr.md) — le score de risque déterministe affiché dans le rapport.
* [scm-multiforge.fr_fr.md](scm-multiforge.fr_fr.md) — l'abstraction multiforge, les identifiants par forge et l'assistant `--init`.
* [map-reduce-diff.fr_fr.md](map-reduce-diff.fr_fr.md) — comment les diffs énormes sont découpés en lots.
* [code-review-ia.fr_fr.md](code-review-ia.fr_fr.md) — les modes de revue locaux qui partagent ce moteur.
* [fix-command.fr_fr.md](fix-command.fr_fr.md) — ce qui consomme le diff enregistré d'une revue.
* [mcp-integration.fr_fr.md](mcp-integration.fr_fr.md) — le serveur MCP et l'outil `review_remote_pr`.
* [smart-excludes.fr_fr.md](smart-excludes.fr_fr.md) — les motifs d'exclusion appliqués au diff passé en revue.
