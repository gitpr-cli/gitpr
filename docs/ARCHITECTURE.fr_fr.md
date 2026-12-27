# **🚀 GitPR - Revue de Code Intelligente et Automatisation des Pull Requests**

Le **GitPR** est un outil en Interface en Ligne de Commande (CLI) développé en Python qui agit comme un assistant d'ingénierie logicielle directement dans le terminal. Il combine la vitesse des validations statiques locales avec la puissance analytique d'Intelligences Artificielles (**Google Gemini**, **DeepSeek** et **Ollama** — local) pour automatiser et élever la qualité des Commits, Code Reviews, Issues et Pull Requests.

Au-delà de la CLI, GitPR fonctionne aussi comme **serveur MCP (Model Context Protocol)** — exposant toutes ses capacités d'IA aux éditeurs tels que VS Code, Cursor, Claude Desktop, Zed et Claude Code — et propose des interfaces TUI (Textual) pour la publication de PR, la création d'Issues, le chat de pair-programming, la démo guidée et le tableau de bord des métriques.

## **🎯 À quoi ça sert ?**

L'objectif principal de GitPR est d'éliminer le travail répétitif et de garantir un standard de qualité élevé (*Quality Gate*) dans le cycle de vie du développement logiciel. Il résout trois problèmes majeurs :

1. **Historique Git Pollué :** Impose les *Conventional Commits* et génère automatiquement des messages sémantiques — y compris via des git hooks installés dans le dépôt.  
2. **Pull Requests Vides ou Faibles :** Rédige des descriptions détaillées basées sur le diff, séparant les changements techniques de l'impact métier, et publie la PR directement sur GitHub via TUI.  
3. **Dette Technique et Bugs :** Effectue des Code Reviews sémantiques et des validations par règles (Regex) avant même que le code ne quitte la machine du développeur (approche *Shift-Left*), plus une archéologie du code avec `git blame` pour retracer l'origine des règles métier.

---

## **✨ Fonctionnalités Principales**

* **📝 Auto-Commit (`-c` / `--commit`):** Lit les modifications indexées (git diff) et génère un message de commit concis au format impératif (Conventional Commits). En mode hook (`--hook`), injecte le message directement dans le fichier temporaire de Git ; ignore les merges, squashes et amends. Les commits portent un trailer `Co-Authored-By`, ajouté uniquement à l'exécution — les écrans d'édition de la TUI ne l'affichent jamais.
* **📖 Génération de Pull Request → Éditeur de PR (Par défaut) :** Analyse le diff entre la branche courante et la branche principale, générant un .md avec résumé, impact et détails techniques. Ouvre ensuite une TUI (Textual) pour réviser, éditer et publier la PR directement sur la forge configurée — GitHub par défaut, avec GitLab, Bitbucket Cloud et Azure DevOps pris en charge via l'abstraction `ScmProvider`. Comprend un auto-commit validé par le linter, un push automatique, la mise à jour de PR existante et un merge optionnel. Modificateurs : `--no-publish` (enregistre uniquement localement), `--no-edit` (publie directement, sans TUI) et `--base <branch>` (branche cible).
* **🕵️ Revue de Code Intelligente (`-r` / `--review`):** Inspecte le code modifié à la recherche de mauvaises pratiques d'architecture, de violations SOLID et de vulnérabilités de sécurité.
* **🔬 Audit de Fichier Complet (`-i` / `--input`):** Pointe GitPR vers un fichier spécifique (ex. : code legacy) pour que l'IA effectue une analyse architecturale de haut en bas et propose des refactorisations pour le fichier entier.
* **⚡ Linter Statique Local (`-l` / `--linter`):** Moteur ultra-rapide d'Expressions Régulières (Regex) exécuté localement pour détecter les erreurs évidentes (ex. : console.log, clés hardcoded) sans consommer de tokens d'IA. Inclut le ruleset embarqué de détection de secrets (`security_ruleset.py`) et prend en charge des **linters externes** (ESLint, PHPCS, Stylelint comme bridges Checkstyle, plus Semgrep, Gitleaks et Bandit) — configurés via un assistant interactif (`--linter-setup`).
* **🪝 Intégration Git Hooks (`-ih` / `--installhooks`):** Injecte GitPR dans le cycle naturel de Git, en exécutant le Linter en pre-commit ou en suggérant des messages en prepare-commit-msg. Installe **5 hooks** (pre-commit, prepare-commit-msg, pre-push, post-checkout, post-merge) avec **auto-sync versionné et localisé** (EN, PT-BR, PT-PT, ES, FR).
* **🗿 Archéologie du Code (`-b` / `--blame`):** Retrace l'origine d'une règle métier avec `git blame` + IA (profondeur maximale de 4 commits parents), en classant chaque commit comme **ORIGIN** ou **REFACTORING** et en générant une chronologie avec un résumé exécutif.
* **📋 Issues Standardisées (`-is` / `--issue`):** Génère un brouillon d'Issue au format **What / Why / Where / How** et ouvre une TUI pour l'édition ou la publication via l'API de la forge configurée (GitHub, GitLab, Bitbucket ; Azure DevOps n'a pas d'endpoint d'issues universel — enregistre localement). Dispose de **4 moteurs de contexte** : diff (par défaut), historique de branche (`-ht`), blame (`-b file:lines`) et Pull Requests existantes (`--pr`).
* **🔗 Sous-issues GitHub Natives et Nettoyage de Projets (`-is --parent N|#N|URL --remove-from-projects`):** Lie l'issue créée comme sous-issue native GitHub (mutation GraphQL `addSubIssue`) d'une issue parente indiquée par un numéro, `#number` ou une URL d'issue GitHub (y compris une issue d'un autre dépôt), et, en option, la retire de tous les tableaux GitHub Projects v2 où elle a été ajoutée automatiquement (après avoir attendu l'automatisation GitHub Projects). La question de sous-issue dans le formulaire est opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE` ; `--parent` la force activée) ; les deux étapes sont des opérations indépendantes avec dégradation élégante sur les forges non prises en charge.
* **🔁 Issue Rétroactive depuis une Pull Request (`-is --pr [number]`):** Documente une Pull Request existante comme Issue rétroactive standardisée (métadonnées, description et diff), avec un sélecteur de PR interactif lorsque le numéro est omis.
* **📦 Transfert d'Issue entre Dépôts :** Après la création d'une issue avec `gitpr -is`, ouvre en option un sélecteur pour la transférer vers un autre dépôt du même fournisseur (GitHub et GitLab), activé via `.gitpr/conf/gitpr.config.yml`.
* **📌 Fermeture Automatique d'Issue (`--close-issue` / `--no-close-issue`):** Mémorise l'issue créée par `gitpr -is` et propose d'ajouter `close #N` dans la description de la prochaine Pull Request, multi-forge, avec un registre auditable par dépôt.
* **🔧 Findings de Revue en Patches (`gitpr fix`):** Transforme les findings de la dernière revue de code en diffs unifiés relisibles, avec classification de sécurité (`safe`, `review_required`, `experimental`), dry run par défaut, lot `--all-safe`, validation `--force` et `--rollback <patch-id>`.
* **🛰️ Revue Distante de Pull Request (`gitpr review-pr`):** Récupère et révise une pull request ouverte directement sur la forge (GitHub, GitLab, Bitbucket, Azure DevOps) sans checkout local de la branche, avec `--post-comment` en option.
* **🧩 Découpage en Commits Atomiques (`gitpr split`):** Lit les modifications non validées, regroupe les hunks par intention grâce à l'IA et propose des commits atomiques ordonnés sans toucher aux fichiers de la working tree ; n'écrit qu'avec `--apply`.
* **🚀 Release et Changelog (`gitpr release`):** Parcourt les commits depuis la section précédente du changelog, les classe par Conventional Commits, suggère un bump de version sémantique, écrit la section du `CHANGELOG.md` avec résumé IA, liens PR/commit et contributeurs, et publie éventuellement la release sur la forge (`--publish`).
* **🚦 Vérification CI Unifiée (`gitpr check`):** Consolide linter, détection de secrets, bridges externes (Semgrep, Gitleaks, Bandit), revue IA optionnelle, risque et baseline en une seule commande de pipeline CI, émettant des artefacts **SARIF 2.1.0**, JSON ou **JUnit XML** avec des codes de sortie déterministes.
* **🎯 Score de Risque Local (`gitpr risk`):** Calcule un score de risque déterministe et explicable (0.0 à 100.0) et un badge (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) à partir de signaux locaux du dépôt — chemins critiques, tests manquants, migrations, historique de bugs et findings statiques.
* **📜 Policy Packs (`gitpr policy`):** Adopte un **Policy Pack** YAML versionné (skills de revue, règles de linter, surcharges de sévérité, chemins critiques, poids de risque, conventions PR/commit) enregistré dans `.gitpr/policy.lock.yml`, avec des packs intégrés (`laravel-quality`, `node-quality`, `php-security`, `vue-quality`).
* **📊 Baseline et Suppressions Auditables (`gitpr baseline`):** Enregistre les findings existants dans `.gitpr/baseline.json` afin que chaque exécution les classe en `new`, `existing`, `resolved`, `ignored` ou `accepted_debt` — seul `new` bloque ; chaque suppression porte un motif et la dette acceptée porte un responsable et une échéance optionnelle.
* **🎓 Mentor Pédagogique (`gitpr mentor`):** Décompose les findings de revue avec un contexte éducatif — pourquoi cela compte, analogie du monde réel, questions guidées et leçon clé. Également disponible dans les revues via `--mentor`.
* **🧭 Guide pour Relecteurs (`gitpr explain`):** Génère un résumé concis de ce qui a changé, pourquoi, où les relecteurs doivent se concentrer et les risques de régression ; également disponible dans les descriptions de PR via `--explain`.
* **🧪 Génération de Tests par IA (`gitpr tests generate`):** Analyse le diff, un fichier cible (`--file`) ou un finding de revue (`--finding`) et génère des suites de tests exécutables (pytest, jest, vitest, phpunit, pest) ; `--apply` les écrit sur disque.
* **🎬 Démo Guidée (`gitpr demo`):** Exécute le vrai pipeline sur un exemple enregistré embarqué (message de commit, code review, description de PR) avec un faux fournisseur d'IA — sans clé API, sans dépôt Git et sans réseau.
* **🏅 Badge d'Adoption (`gitpr badge`):** Affiche un badge Markdown BadgeForge pour le README du projet ; les Pull Requests publiées portent un badge avec les compteurs de linter du diff (`GITPR_BADGE=false` le désactive).
* **🧩 Extension d'Éditeur et GitHub Action :** Fournit une extension VS Code fine (`extensions/vscode/`) qui dialogue avec le serveur `gitpr-mcp`, et une GitHub Action composite (`action.yml`) qui enveloppe `gitpr check` avec upload SARIF/JSON/JUnit.
* **💬 Chat de Pair-Programming (`-ch` / `--chat`):** TUI interactive où l'IA voit le diff courant et tient une conversation contextuelle, avec mémoire par branche, commandes slash (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patch et export de session.
* **🔌 Serveur MCP (`--mcp` / `gitpr-mcp`):** Expose toutes les capacités d'IA comme **18 outils**, **19 ressources** et **7 prompts** pour les éditeurs compatibles MCP (VS Code, Cursor, Claude Desktop, Zed, Claude Code). Installation automatique via `gitpr-mcp --install <editor|auto>`. Invocation directe sans serveur persistant : `gitpr-mcp --tool <name> --tool-args '{...}'` — JSON sur stdout, diagnostics sur stderr (sûr pour les pipes, scripts et CI).
* **📊 Métriques et Télémétrie Locale (`gitpr metrics`):** Registre d'usage hors ligne — une ligne SQLite par commande exécutée (commande, statut, fournisseur, modèle, tokens, durée, auteur, modules) — avec export CSV/JSON, fusion de bundles, tableau de bord TUI avec graphiques ASCII et fenêtres temporelles configurables, le tout limité par dépôt.
* **🧙 Assistant d'Installation (`--install`):** Configuration guidée en 5 étapes — configuration locale du projet, modèles de skill et linter, git hooks, configuration MCP dans les éditeurs détectés et vérification de la clé API du fournisseur d'IA.
* **🌱 Amorçage de la Configuration Projet (`gitpr seed` / `--seed`):** Crée `.gitpr/conf/gitpr.config.yml` et `.gitpr/conf/gitpr.smart-excludes.json` sans parcourir l'assistant d'installation interactif.
* **🪄 Assistant de Forge SCM (`--init`):** Détecte la forge du dépôt depuis le remote origin (GitHub, GitLab, Bitbucket Cloud, Azure DevOps), collecte les extras du fournisseur et le token d'accès, le valide contre l'API de la forge et persiste la configuration — uniquement en cas de succès : le token chiffré dans le slot de la forge elle-même (`GITLAB_TOKEN_ENCRYPTED`, …), plus un override `scm.provider` dans le fichier projet seulement quand la forge choisie n'est pas celle détectée.
* **🔎 Statut des Fichiers (`--status`):** Liste les fichiers non validés catégorisés (nouveaux / modifiés / supprimés) — rapide, sans IA et sans réseau.
* **🧩 Système de Plugins (`--plugins`):** Packs globaux de règles de linter (`~/.gitpr/plugins/linter/*.yml`) et de prompts MCP (`~/.gitpr/plugins/prompts/*.md`) appliqués de façon additive sur tous les projets.
* **🔄 Multi-Modèle (Agnostique IA) :** Choisissez entre **Google Gemini**, **DeepSeek** ou **Ollama** (local, sans réseau) comme moteur de raisonnement, en basculant dynamiquement via .env ou le flag `--provider`, avec fallback automatique entre fournisseurs.
* **🌐 Internationalisation (`--lang`):** Interface en 5 langues avec détection automatique de l'OS, fallback vers l'anglais et override temporaire par flag.
* **🗜️ Optimisation des Tokens (Map-Reduce + Smart Excludes) :** Les diffs dépassant ~90k tokens sont découpés en chunks par fichier (avec partitionnement des tokens par fournisseur) et résumés (Map) avant la consolidation finale (Reduce). Lockfiles, fichiers minifiés et documentation sont exclus automatiquement du diff (listes distantes + configuration locale par projet).
* **🔄 Auto-Update (`-u` / `--update`):** Vérifie sur PyPI une version plus récente et bloque l'exécution jusqu'à ce que l'outil soit mis à jour avec `pip install --upgrade gitpr-cli`.

---

## **🛠️ Détails de Développement et d'Architecture**

GitPR a été architecturé autour de la **Performance**, de la **Sécurité** et de l'**Extensibilité**.

### **1. Facade/Mediator (core.py)**

Le module `core.py` orchestre tout : opérations git, assemblage des prompts, cache, skills, hooks, smart excludes et sortie fichier. La CLI (`main.py`) ne fait que router les flags ; les modules spécialisés (IA, linter, blame, issues, MCP, métriques, TUI) sont coordonnés par le core. Les composants visuels restent isolés dans le sous-paquet `src/ui/`.

### **2. Système de Skills (Prompt Engineering Découplé)**

Au lieu de coder en dur les *prompts* de l'IA dans le code Python, GitPR utilise un système de fichiers .md locaux (Skills) qui jouent le rôle de *System Instructions*.

* `.gitpr.commit.md`
* `.gitpr.pr.md`
* `.gitpr.review.md`
* `.gitpr.filereview.md`
* `.gitpr.issue.md`
* `.gitpr.blame.md`
* `.gitpr.release.md` (avec front matter YAML `language:` lu par `skill_frontmatter.py`)
* `.gitpr.fix.md`
* `.gitpr.tests.md`
* `.gitpr.explain.md`
* `.gitpr.mentor.md`
* `gitpr.linter.yml` — pas une skill : le catalogue de règles du linter
* `.gitpr.risk.yml` — pas une skill : la configuration des règles de score de risque

Cela permet à chaque équipe d'adapter la « personnalité » et les règles métier de l'IA sans changer une seule ligne du code source de l'outil. Les fichiers vivent dans `.gitpr/skill/` (avec migration automatique des chemins hérités de la racine du projet).

### **3. Strategy Pattern pour les Fournisseurs d'IA**

Le module `ai_providers.py` isole la communication avec les API externes. Le moteur (Core) ne demande que du JSON, et ce module décide comment formater la requête via le SDK Google (Gemini) ou le SDK OpenAI (DeepSeek et Ollama — 100 % compatibles avec l'API OpenAI). Caractéristiques :

* **Retry Automatique** (3 tentatives, intervalle de 2s) pour l'instabilité réseau.
* **Fallback automatique** vers l'autre fournisseur quand celui configuré échoue.
* **JSON structuré obligatoire** et température 0.0 pour une sortie déterministe.
* **Tiering des modèles par complexité :** les tâches simples (commit) utilisent le modèle secondaire/économique ; les tâches avancées (review, PR, issue) utilisent le modèle principal.

### **4. Sécurité des Clés (Cryptographie)**

Les clés API (API_KEYS) ne sont jamais enregistrées en clair. Le module `security.py` utilise la bibliothèque cryptography (Fernet) pour générer une clé maître locale et stocker les identifiants chiffrés dans le fichier `~/.gitpr/.env`. Chaque forge a son propre slot de token chiffré (`GITHUB_TOKEN_ENCRYPTED`, `GITLAB_TOKEN_ENCRYPTED`, `BITBUCKET_TOKEN_ENCRYPTED`, `AZURE_DEVOPS_TOKEN_ENCRYPTED`), validé contre l'API de la forge avant usage, avec boucle de réauthentification (max. 3 tentatives) à l'expiration.

### **5. Système de Cache MD5**

Pour économiser la consommation de tokens d'IA (argent) et le temps (latence), GitPR crée un hash MD5 du *prompt* généré à partir du *diff*. Si le développeur demande une Code Review du même code deux fois, le système récupère la réponse depuis le répertoire `~/.gitpr/cache/prompts/` instantanément. Chaque entrée stocke **repo + branch** — le double filtre évite les collisions entre projets ayant le même nom de branche, et l'historique de PR en cache alimente le contexte d'issue par historique (`-ht`) et le backfill des métriques.

### **6. Triple « Quality Gate » (Performance)**

L'outil a été conçu pour équilibrer la consommation de ressources :

* **Couche 1 (Linter Local) :** Rapide (<100ms), hors ligne, axée sur la syntaxe (via `linter_engine.py`, `.gitpr.linter.yml`, le ruleset embarqué de détection de secrets `security_ruleset.py` et les plugins globaux de linter).
* **Couche 2 (Bridges Externes) :** Bridge Checkstyle pour ESLint/PHPCS/Stylelint plus bridges SAST pour Semgrep, Gitleaks et Bandit (`src/infrastructure/linter/external/`) — les findings sont filtrés sur les lignes modifiées du diff.
* **Couche 3 (IA Cloud) :** Profonde (2s-8s), en ligne, axée sur la sémantique et l'intention.

### **7. Map-Reduce pour Diffs Géants**

Quand le diff dépasse ~90k tokens estimés, GitPR le découpe en chunks par fichier (en préservant les en-têtes `diff --git`), demande à l'IA un résumé technique de chaque partie (Map) et unifie le tout dans le message final de commit, review, PR ou issue (Reduce). Les gros fichiers uniques sont en outre découpés selon les limites de tokens par fournisseur (ADR-0035). Activation automatique, sans flags — avec progression console et métrique dédiée.

### **8. Smart Excludes (Optimisation des Tokens)**

Les fichiers non-code sont retirés du diff avant d'aller à l'IA, en deux couches contrôlées à distance : lockfiles/générés (`.lock`, `*.min.js`, `*.map`, `*.svg`…) et prose documentaire (`*.md`, `*.txt`, `*.rst`…). La documentation modifiée est tout de même communiquée à l'IA comme **métadonnées** (chemins seuls, sans contenu). Chaque projet peut ajouter des exclusions locales dans `.gitpr/conf/gitpr.smart-excludes.json`, fusionnées avec la liste globale à l'exécution. Overrides via env : `GITPR_SKIP_SMART_EXCLUDES`.

### **9. Vérification des Fichiers Unstaged**

Avant toute commande d'IA, GitPR liste les fichiers non validés (nouveaux/modifiés/supprimés) et propose une TUI de sélection de staging — ou fait un auto-stage quand `GITPR_AUTO_STAGE=true`. Le comportement s'adapte par commande (PR/issue exigent le staging, review informe seulement) et peut être désactivé avec `--no-unstaged-check`.

### **10. Sortie Centralisée (.gitpr/reports/)**

Tous les artefacts générés (PR, review, full review, file review, blame, issue, linter, release, generator, fix et tests) sont enregistrés dans `.gitpr/reports/<type>/` via `resolve_output_path()`. Les chemins personnalisés dans `.env` (avec séparateur de répertoire) sont respectés — seuls les noms « simples » de fichier sont redirigés (rétrocompatible). Le rapport du linter n'est généré que lorsque des violations sont trouvées.

### **11. Registre Local d'Usage (ledger.py + metrics.py)**

La télémétrie d'usage est un registre **SQLite** local dans `~/.gitpr/metrics/telemetry.db` (WAL, clé primaire UUID, `PRAGMA user_version`), écrit de façon **synchrone** — une ligne par commande exécutée — afin qu'un processus hook ne survive jamais à sa propre écriture de télémétrie.

* `src/ledger.py` est l'unique écrivain ; `log_command_metric()` résout le contexte git une fois par processus et enregistre commande, statut, fournisseur, modèle, tokens, durée, auteur, modules et coût.
* `src/metrics.py` porte les surfaces de lecture ; `gitpr metrics` est un groupe exposant `export`, `bundle`, `merge`, `migrate`, `prune`, `purge`, `dashboard` et le caché `hook-event` ; chaque métrique est calculée une fois et rendue une fois pour la CLI et la TUI.
* Le coût utilise une table USD intégrée pour les modèles distribués, surchargée par modèle via `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT` ; les deux tarifs sont obligatoires, et `GITPR_METRICS_CURRENCY` différent de USD annule la table.
* `bundle` exporte la fenêtre comme un `.db` autonome que `merge` importe par UUID, en refusant les schémas plus récents avant l'`ATTACH` ; les lignes `cache_backfill` reconstruites depuis le cache IA restent hors des agrégats d'exécution, et le tableau de bord dessine des graphiques ASCII (`ascii_chart.py`).

### **12. Système de Plugins Global**

`~/.gitpr/plugins/` contient des packs de règles de linter (`linter/*.yml`) et des modèles de prompts MCP (`prompts/*.md`). Les règles sont fusionnées **de façon additive** avec le `.gitpr.linter.yml` du projet ; les prompts deviennent des resources et prompts MCP dynamiques via des closures d'usine (évitant le late-binding dans les boucles). Un plugin malformé émet un avertissement, jamais n'arrête l'exécution.

### **13. Serveur MCP (Isolation de stdout)**

Le `mcp_server.py` tourne sur stdio et expose **18 outils annotés** (`get_git_context`, `analyze_diff`, `list_unstaged_files`, `analyze_unstaged_diff`, `get_full_diff`, `generate_commit_message`, `review_code`, `full_review`, `generate_pr_description`, `run_linter`, `analyze_blame`, `generate_issue`, `list_fix_candidates`, `review_remote_pr`, `get_baseline_status`, `get_usage_metrics`, `run_check`, `publish_pull_request`), **19 ressources** (skills, linter, résumé de baseline et prompts) et **7 prompts** prédéfinis. L'architecture isole le JSON-RPC via **monkey-patching de stdout** (tout print est redirigé vers stderr, n'exposant que le vrai buffer au transport MCP) — appliqué avant tout import interne. Le mode `--tool` invoque n'importe quel outil directement en ligne de commande sans serveur persistant. Comme le SDK MCP exécute les handlers sync inline dans l'event loop, tous les handlers sont enveloppés dans un décorateur `_offload` (threads worker anyio) afin qu'un travail bloquant (sous-processus git, téléchargements, appels IA) ne gèle jamais le serveur stdio.

### **14. Écosystème TUI (Textual)**

Les interfaces visuelles vivent dans `src/ui/` et suivent des patterns communs : état retourné via `final_action`/`final_message` (permettant les boucles de réauthentification dans main), appels IA sur threads d'arrière-plan, modales d'aide (F1) avec URLs localisées, et le wrapper `_with_real_stdout()` qui contourne le conflit Textual×click sous Windows. Applications : `PrPublishApp` (publication de PR avec staging, commit, linter et écrans d'erreur), `IssueApp`, `PrPickerApp`, `TransferIssueScreen`, `CommitApp`, `ChatApp`, `ConfigApp`, `MetricsApp`, `MetricsMigrationApp`, `LinterApp` et les apps dans `src/ui/demo/`.

### **15. Moteur d'Internationalisation (__())**

`src/i18n.py` implémente un moteur inspiré du helper `__()` de Laravel : clés en anglais dans le code, traductions en JSON (`~/.gitpr/langs/{lang}.json`) téléchargées OTA lorsque la langue change, fallback vers le texte anglais lui-même et support des placeholders nommés. Langues : EN, PT-BR, PT-PT, ES, FR. Toutes les chaînes orientées utilisateur — CLI, TUI, erreurs de fournisseur et aide contextuelle — passent par `__()`. L'invariant est imposé par la garde AST `TestDisplayedTextUsesI18n` dans `tests/test_i18n.py` : toute clé passée à `__()` doit être un littéral de chaîne et les littéraux des points d'affichage CLI/TUI/SCM/MCP doivent être enveloppés dans `__()` (seule une petite allowlist de fragments de formatage est exemptée). Les six catalogues dans `langs/` (`pt_br`, `pt_pt`, `es_es`, `es`, `fr_fr`, `fr`) sont maintenus avec des jeux de clés identiques par `tests/sync_i18n.py` (`es` reflète `es_es`, `fr` reflète `fr_fr`). Les termes techniques de statut `ORIGIN`/`REFACTORING` dans `blame_engine.py` restent non traduits à dessein.

### **16. Version Markers (Ressources OTA)**

Les ressources distantes (traductions, thinking words, smart excludes, presets de linter, scripts de hooks) sont re-téléchargées en lot lorsque les marqueurs de version (`__lang_version__`, `__scripts_version__` dans `updater.py`) changent. Les hooks installés sont comparés à `SCRIPTS_VERSION` + `SCRIPTS_INSTALLED_LANG` dans `.env` et **synchronisés automatiquement en silence** à chaque exécution (en respectant `SCRIPTS_LANG`, la langue choisie par l'utilisateur, ou la langue de l'interface lorsqu'elle est vide).

Les cinq marqueurs (`LANG_VERSION`, `SMART_EXCLUDES_VERSION`, `THINKING_WORDS_VERSION`, `LINTER_PRESETS_VERSION`, `SCRIPTS_VERSION`), ce que chacun met en cache et l'ordre correct pour publier un changement sont documentés dans **[version-markers.md](version-markers.md)**.

### **17. Système d'Auto-Update**

GitPR est distribué exclusivement via PyPI, et le module `updater.py` interroge l'API JSON de PyPI (`pypi.org/pypi/gitpr-cli/json`) comme source unique de vérité de la version publiée. La vérification est mise en cache quotidiennement (`~/.gitpr/update_cache.json`) et protégée par un contrôle de connexion (socket `8.8.8.8:53`) avant toute opération réseau.

Lorsque la version publiée est plus récente que `__version__`, le gate de démarrage **bloque l'exécution**, affiche la commande de mise à niveau et sort avec un code non nul — aucun fallback ne maintient une version obsolète en fonctionnement. Le gate est ignoré en modes `--quiet`, `--hook` et `--mcp`, pour `-u`/`--update` (la commande qui explique comment mettre à jour) et pour l'aide contextuelle ; lorsque la version publiée ne peut être déterminée (hors ligne), l'outil s'exécute normalement.

### **18. Spinner Adaptatif**

Pendant les appels d'IA, le `spinner.py` tourne sur un thread d'arrière-plan avec des caractères braille, des « thinking words » découvertes lettre par lettre (liste contrôlée à distance, en cache par version) et une vitesse adaptée à la longueur de la phrase.

### **19. SCM Multi-Forge (ScmProvider)**

La publication de PR et d'issues n'est pas réservée à GitHub : `src/infrastructure/scm/` abstrait les forges d'hébergement de code derrière un contrat (GitHub, GitLab, Bitbucket Cloud et Azure DevOps sont pleinement pris en charge) :

* **`base.py`** — ABC `ScmProvider` (PR, diff, comment, issues, sous-issues, nettoyage de projets, relecteurs, test de connexion, parsing de repo), les dataclasses `RepoRef`/`PullRequestRequest`/`PullRequestResult`/`IssueRequest`/`IssueResult` et la hiérarchie `ScmProviderError` / `ScmNotSupportedError`.
* **Providers** — un module par forge (`github_provider.py`, `gitlab_provider.py`, `bitbucket_provider.py`, `azure_devops_provider.py`), chacun implémentant les mêmes verbes avec auth et payloads spécifiques ; `list_pull_requests(repo, state, since, until)` est paginé dans les quatre et `supports_reviewable_diff` / `supports_merged_dates` déclarent les capacités avant tout appel réseau. Les providers **lèvent** `ScmProviderError` (`http_status` 0 = réseau) — les anciens tuples silencieux `(ok, data, status)` ne survivent qu'à la frontière de l'UI (`src/github_api.py` est désormais un shim obsolète).
* **`factory.py`** — `resolve_scm_provider()` construit le provider à partir des réglages plats que `src/scm_settings.py` résout par dépôt (override projet → remote origin → `github`) ; `detect_provider_from_remote()` devine la forge à partir de l'URL du remote origin et, avec `default=None`, signale « inconnue » au lieu de supposer GitHub.
* **Assistant `--init`** — `core.run_scm_init_wizard()` détecte la forge, collecte les extras du fournisseur (organisation/projet Azure, utilisateur Bitbucket) et le token d'accès, le valide via `test_connection()` (3 tentatives, re-prompt sur 401) et persiste **uniquement en cas de succès** : le token dans le slot de la forge (Fernet) plus la base URL et les extras dans `~/.gitpr/.env`, et l'override projet lorsqu'il diffère de la forge détectée.
* **Notes de conception** — voir [scm-multiforge.md](scm-multiforge.md) et le [glossaire et ADR Multi-Forge](plans/glossary-scm-multiforge.md) dans `docs/plans/` pour les particularités par forge (`api-version` Azure, `iid` vs `id` chez GitLab, App Password Bitbucket, diff textuel Azure), les déviations approuvées et le provisionnement par dépôt (ADR-0028 / ADR-0033).

### **20. Cible de PR Locale au Projet (project_config.py)**

La branche contre laquelle une pull request est ouverte n'est plus seulement un flag ou un défaut de la machine. `src/project_config.py` possède un **fichier versionné à la racine du dépôt** — `.gitpr/conf/gitpr.config.yml` — pour que la cible voyage avec le projet au lieu de vivre dans le `~/.gitpr/.env` de chaque développeur :

```yaml
# Project configuration for GitPR — versioned with the repository.
pull_request:
  base_branch: develop
```

* **Chaîne de résolution** — `resolve_pull_request_base()` applique `--base` → fichier projet → `PR_DEFAULT_BASE` → `origin/HEAD` détecté → `main`. Tous les consommateurs (flux PR par défaut, `--no-edit`, `PrPublishApp`, MCP `publish_pull_request`) passent par ce résolveur unique ; un YAML cassé est signalé et la résolution continue en aval de la chaîne, jamais réparé.
* **Amorçage** — le fichier est créé à la première invocation dans un dépôt et par `--install`, et n'est jamais écrasé. `GITPR_SKIP_PROJECT_CONFIG_SEED` désactive ce comportement (suite de tests).
* **Validation** — `verify_remote_base()` refuse une cible absente de `origin` (avec la commande `git fetch` à lancer) et, avant cela, une cible égale à la branche en checkout, en levant `CurrentBranchError` — un `BaseBranchError` plus étroit, afin que la CLI et le mapping d'erreurs MCP continuent de fonctionner sans changement.
* **Réparation** — une publication interactive (sans `--base`, stdin tty, sans `--quiet`) dont la cible projet est la branche courante ouvre `src/ui/pr_base_app.py::BaseBranchPromptApp`, écrit la branche choisie dans le fichier projet et relance la résolution. `--quiet`, un stdin non interactif et un `--base` explicite conservent l'erreur au lieu de réécrire le dépôt.
* **TUI de configuration** — `gitpr config` a gagné une catégorie **Project** adossée à `ConfigField.store` (`STORE_ENV` / `STORE_PROJECT`). La ligne de branche est un picker sur `list_branches()` (branches locales plus `origin/*`, `origin/HEAD` exclu) qui ne propose jamais la branche courante, étiquette une valeur actuelle stockée comme **(current branch)** et refuse une édition qui l'écrirait. Chaque champ peut aussi porter son propre lien de documentation : `ConfigField.doc` alimente le bouton `📚 Documentation` et la ligne de lien rendue par `FieldRow` avec une URL sensible à la langue (`config-tui.md` §1.5).
* Le fichier projet contrôle **uniquement la cible de la PR** : la base du diff IA reste la branche par défaut détectée. Cette séparation est une dette connue, consignée dans [ADR-0016](adr/0016-project-local-pr-base.md).

### **21. Sous-paquet Fix (src/fix/, gitpr fix)**

Les findings de revue deviennent des diffs unifiés relisibles dans le sous-paquet `src/fix/` (ADR-0005). Le flux est en lecture seule jusqu'à `--apply` :

* **Extraction et classification** — `patch_extractor.py` transforme les blocs de code clôturés de la revue en cache en diffs unifiés validés ; `patch_safety_classifier.py` est pur (sans I/O) et classe chaque patch en `SAFE`, `REVIEW_REQUIRED` ou `EXPERIMENTAL` à partir de limites de taille et de chemins exclus (`GITPR_FIX_SAFE_MAX_LINES_CHANGED`, `GITPR_FIX_SAFE_EXCLUDED_PATHS`).
* **Application et historique** — `apply_fix.py` exécute `git apply --check` via `src/infrastructure/git/patch_applier.py` avant de toucher l'arbre ; chaque patch appliqué est consigné dans `.gitpr/fix_history.json` (`fix_history.py`).
* **Rollback** — `rollback_fix.py` inverse un patch enregistré avec `git apply --reverse` ; `patch_provenance.py` porte le contrat de données partagé par les modules.

### **22. Revue Distante de PR (src/review/, gitpr review-pr)**

`gitpr review-pr` révise une pull request déjà ouverte sur la forge sans checkout de la branche (ADR-0006) :

* **Source de diff hors du moteur** — `diff_source.py` modélise `DiffOrigin`/`DiffSource` (provenance et portée du cache) et `diff_normalizer.py` valide le diff et applique les smart excludes en Python.
* **Métadonnées de la forge et gate** — `remote_pr.py` orchestre la récupération sur la forge via `ScmProvider.get_pull_request()` et `get_pull_request_diff()` ; `supports_reviewable_diff` bloque le flux avant tout appel réseau (Azure DevOps renvoie une liste de fichiers, pas un diff unifié).
* **Rendu partagé** — `render.py` compose l'artefact de revue pour les flux local et distant ; `--post-comment` publie le résultat en retour sur la PR via le provider.

### **23. Découpage en Commits Atomiques (src/split/, gitpr split)**

`gitpr split` propose un commit par groupe logique de hunks sans modifier la working tree jusqu'à `--apply` (ADR-0007) :

* **Parsing pur** — `hunk_parser.py` convertit le texte de diff en modèles `Hunk`/`OpaqueSection`/`ChangeUnit` et reconstruit les patches (`build_patch`), sans jamais exécuter git ; `split_plan.py` définit le contrat de données.
* **Regroupement IA et pré-validation** — `hunk_grouper.py` assemble le prompt sous un budget, appelle l'IA une fois et valide le regroupement ; `generate_split_plan.py` exécute la pré-validation des conflits et reste en lecture seule.
* **Application sélective** — seul `apply_split_plan.py` mute : il stage les hunks via `src/infrastructure/git/selective_stager.py`, les vérifie à `HEAD` et valide un groupe à la fois.

### **24. Moteur de Release (release_engine.py, gitpr release)**

La sous-commande `gitpr release` (ADR-0003 / ADR-0004) ancre la plage de commits sur **la section de version précédente du changelog**, pas sur `git describe` :

* **Plage et classification** — `release_engine.py` lit la section précédente, écarte les commits dont le hash court figure déjà dans une autre section (`_drop_released`) et abandonne quand rien ne survit ; `commit_classifier.py` classe les Conventional Commits et `version_bump.py` suggère le bump sémantique.
* **Changelog et liens** — `changelog_builder.py` écrit les bullets au format `- subject ([hash](url)) — scope · [#n](url) · date` ; une seconde passe sur les commits de merge récupère les numéros de PR et `src/infrastructure/scm/web_links.py` construit les URLs commit/PR/utilisateur.
* **Résumé et publication** — `upsert_changelog(force=True)` remplace uniquement la section `## [x.y.z]` du `CHANGELOG.md` ; un résumé exécutif IA est généré et `--publish` crée la release sur la forge.

### **25. Suite d'Issues (--pr, Transfert, Sous-issues, Auto-close)**

La commande `-is` a gagné une famille de fonctionnalités qui partagent la TUI `IssueApp` et le contrat d'issues du `ScmProvider` :

* **Issues rétroactives depuis les PR (`--pr`)** — `src/ui/pr_picker_app.py` liste les pull requests via `list_pull_requests()` paginé ; les métadonnées, la description et le diff de la PR alimentent le moteur de contexte d'issue (`issue-by-pr.md`).
* **Transfert entre dépôts** — `src/ui/transfer_issue_screen.py` et les méthodes de transfert du provider déplacent une issue fraîchement créée vers un autre dépôt de la même forge (GitHub et GitLab), suivi par le réglage projet `issue.transfer_enabled` avec fallback global `GITPR_ISSUE_TRANSFER` (`issue-transfer.md`).
* **Sous-issues GitHub natives (`--parent`, `--remove-from-projects`)** — `parse_issue_url()` (exporté par `src/infrastructure/scm/`) accepte un numéro, `#number` ou une URL d'issue GitHub (y compris d'un autre dépôt) ; `GitHubProvider.add_sub_issue(parent_repo=...)` résout le node ID de l'issue parente dans ce dépôt et exécute `addSubIssue`. Le switch `#create_sub_issue` du formulaire est opt-in (`issue.sub_issue_enabled` / `GITPR_ISSUE_SUBISSUE`) et révèle le champ `#parent_issue` ; une URL d'issue parente d'un autre dépôt saute la `TransferIssueScreen`, l'issue restant dans le dépôt courant. `remove_issue_from_projects()` pagine `projectItems` et appelle `deleteProjectV2Item`, en attendant l'automatisation GitHub Projects (`project_cleanup_delay`, 2,5 s, 2 passes) ; liaison et nettoyage s'exécutent comme des **opérations indépendantes** avec dégradation élégante (`sub-issues.md`).
* **Fermeture automatique d'issue** — `src/issue_autoclose/` maintient un registre par dépôt, résout l'issue à fermer et insère la ligne de fermeture dans la prochaine description de PR (ADR-0020 à ADR-0027, multi-forge par ADR-0027).
* **Invariants partagés** — les forges non-GitHub lèvent `ScmNotSupportedError` au lieu de faire échouer le flux ; `--parent` force l'activation du switch de sous-issue, et une issue parente absente ou invalide émet seulement un avertissement — l'issue est créée quand même ; `--parent` et `--remove-from-projects` sont des modificateurs de `--issue` et produisent une erreur d'usage lorsqu'ils sont utilisés seuls.

### **26. Pipeline Qualité et Architecture en Couches**

Les fonctionnalités qualité (check, risk, policy, baseline, mentor, explain, tests) suivent une séparation en couches qui garde les règles de domaine pures et l'I/O aux bords :

* **Use cases d'application (`src/application/use_cases/`)** — 15 use cases orchestrent les flux : `activate_policy_pack`, `baseline_gate`, `baseline_summary`, `calculate_risk`, `compare_against_baseline`, `create_baseline`, `generate_mentor_explanation`, `generate_pr_explanation`, `generate_test_file`, `install_policy_pack`, `publish_pull_request`, `resolve_effective_policy`, `run_check`, `suppress_finding` et `validate_policy_pack`.
* **Domaine (`src/domain/`)** — les sous-paquets purs `baseline`, `check`, `finding`, `linter`, `mentor`, `policy`, `pr`, `risk` et `tests_generation` contiennent les findings avec fingerprint, la comparaison, la résolution de policy, les règles de risque et les constructeurs de scaffold.
* **Infrastructure (`src/infrastructure/`)** — `baseline` (`local_baseline_repository.py`), `policy` (`local_policy_repository.py`, `policy_pack_loader.py`), `ci` (`sarif_builder.py`, `junit_builder.py`, `masking.py`), `git` (`identity.py`, `risk_history_reader.py`, `test_matcher.py`, `patch_applier.py`, `selective_stager.py`) et `linter/external` font le pont avec le système de fichiers et les outils.
* **Check unifié (`gitpr check`)** — `src/application/use_cases/run_check.py` exécute linter, secrets, bridges externes, revue IA optionnelle, risque et baseline, puis `src/infrastructure/ci/` émet SARIF 2.1.0, JSON ou JUnit XML avec les codes de sortie `0` (ok), `1` (violations) et `2` (erreur) ; `action.yml` enveloppe cette commande (ADR-0014, ADR-0029).
* **Commandes policy, risk et baseline** — `gitpr policy` résout et verrouille les policy packs (`src/policy_packs/` : laravel-quality, node-quality, php-security, vue-quality) ; `gitpr risk` note les diffs (`domain/risk/risk_calculator.py`) ; `gitpr baseline` classe les findings contre `.gitpr/baseline.json`, tandis que `mentor` et `explain` enrichissent revues et descriptions de PR (ADR-0010 à ADR-0013, ADR-0018).

### **27. Usage Log, Démo Guidée et Badge d'Adoption**

Trois surfaces d'appui favorisent l'adoption et l'observabilité sans toucher au pipeline principal :

* **Usage log** — `src/usage_log.py` enregistre chaque invocation avec version, langue et commande dans un fichier local pour le diagnostic et le support (`usage-log.md`).
* **Démo guidée** — `src/demo/` embarque `demo_runner.py`, `fake_ai_provider.py` et des scénarios enregistrés (`laravel_bug_fix`, `security_issue`) ; `gitpr demo` exécute le vrai pipeline sans clé API, sans dépôt et sans réseau, en rendant via les apps Textual dans `src/ui/demo/` (`demo.md`).
* **Badge d'adoption** — `src/branding/badge_builder.py` et `badge_data.py` rendent des badges BadgeForge pour des extraits de README et des pull requests publiées (`badge.md`).

### **28. Extension d'Éditeur et GitHub Action**

GitPR s'intègre aux éditeurs et à la CI via des surfaces fines qui délèguent tout le travail à la CLI ou au serveur MCP :

* **Extension VS Code** — `extensions/vscode/` est un **thin client** MCP qui lance `gitpr-mcp` et expose ses outils, ressources et prompts dans l'éditeur (ADR-0015).
* **GitHub Action composite** — `action.yml` exécute le pipeline unifié `gitpr check`, accepte fournisseur, clé API et format d'artefact (`sarif`, `json`, `junit`) et téléverse les rapports (ADR-0029).
* **Site de documentation** — la documentation de l'extension et le guide marketplace (`editor-extension.md`, `marketplace-publishing-guide.md`) suivent le contrat de fallback multilingue du site de docs (ADR-0030).

---

## **💻 Stack Technologique**

| Composant | Technologie |
| --- | --- |
| Framework CLI | click >= 8.0.0 |
| TUI (issues, PRs, chat, dashboard, démo) | Textual (ModalScreen, App, bindings) |
| IA (Gemini) | SDK `google-genai` |
| IA (DeepSeek / Ollama) | SDK `openai` (compatible API) |
| Serveur MCP | `mcp` (SDK officiel Python) |
| APIs de Forge | `requests` (REST + GraphQL, PAT via header) |
| Registre local | SQLite (WAL, `PRAGMA user_version`) |
| Artefacts CI | SARIF 2.1.0, JUnit XML, JSON |
| i18n | Moteur `__()` maison inspiré de Laravel |
| Config/Build | `pyproject.toml` + setuptools >= 61 |
| Chiffrement | `cryptography.fernet` (symétrique) |
| Linter | `pyyaml` (règles) + regex |
| Tests | pytest + unittest.mock |
| Empaquetage | Paquet PyPI (wheel + sdist, `build`/`twine`) |

---

## **🗂️ Structure du Projet**

```text
src/
├── main.py                 # CLI (Click) — routage des commandes et flags
├── core.py                 # Orchestration — ops git, prompts IA, cache, skills, hooks
├── config.py               # Configuration, .env, clés API, modèles, plugins
├── config_schema.py        # Schéma déclaratif de `gitpr config` (champs, catégories, stores, liens de documentation par champ)
├── project_config.py       # Config projet (.gitpr/conf/gitpr.config.yml) : seed, résolution, validation
├── scm_settings.py         # Résolution de forge par dépôt et slots d'identifiants
├── security.py             # Chiffrement Fernet (clés API au repos)
├── security_ruleset.py     # Ruleset embarqué de détection de secrets
├── cache.py                # Cache local des réponses IA (MD5, repo+branch)
├── ai_providers.py         # Couche unifiée d'appel IA (Gemini + DeepSeek + Ollama)
├── spinner.py              # Spinner braille animé avec thinking words
├── i18n.py                 # Moteur d'internationalisation (__())
├── doc_links.py            # Constructeur d'URLs de documentation par langue
├── net.py                  # Garde de connectivité réseau
├── skill_frontmatter.py    # Lecteur de front matter YAML des skills (langue de release)
├── linter_engine.py        # Analyse statique par regex (règles YAML) + linters externes
├── linter_wizard.py        # Assistant de linters externes (bridge Checkstyle)
├── blame_engine.py         # Archéologie du code avec git blame + IA
├── issue_engine.py         # Génération d'issue par IA (4 moteurs de contexte)
├── diff_parser.py          # Helpers de parsing de diff
├── chat_memory.py          # Persistance des sessions de chat (repo+branch, historique de diff)
├── tui_issue.py            # Validation de token SCM + point d'entrée TUI
├── ledger.py               # Registre SQLite d'usage (écrivain synchrone)
├── metrics.py              # Surfaces de lecture des métriques, table de coût et section cycle
├── ascii_chart.py          # Graphiques ASCII du tableau de bord des métriques
├── usage_log.py            # Journal local des invocations
├── reviewer_resolution.py  # Résolution du login des relecteurs
├── reviewer_suggestion.py  # Calcul des relecteurs suggérés
├── suggest_reviewers.py    # Intégration des relecteurs suggérés dans la PR
├── release_engine.py       # Orchestration de `gitpr release`
├── changelog_builder.py    # Constructeur de section de changelog
├── commit_classifier.py    # Classificateur de Conventional Commits
├── version_bump.py         # Suggestion de bump sémantique de version
├── github_api.py           # SHIM OBSOLÈTE → src/infrastructure/scm/github_provider.py
├── application/            # Use cases d'application
│   └── use_cases/          # 15 use cases (check, risk, policy, baseline, mentor, explain, tests...)
├── domain/                 # Règles de domaine pures
│   ├── baseline/           # Fingerprints, comparaison, manifeste, suppressions
│   ├── check/              # Config, sortie et types de check
│   ├── finding/            # Types de findings normalisés
│   ├── linter/             # Mappeur de findings SAST
│   ├── mentor/             # Constructeur d'explications du mentor
│   ├── policy/             # Resolver, checksum, manifeste, compatibilité de policy
│   ├── pr/                 # Constructeur de la section explain de PR
│   ├── risk/               # Calculateur, explication, règles et types de risque
│   └── tests_generation/   # Détecteur de framework et constructeur de scaffold
├── fix/                    # `gitpr fix` — patches à partir des findings de revue
├── review/                 # `gitpr review-pr` — revue distante de PR
├── split/                  # `gitpr split` — découpage en commits atomiques
├── issue_autoclose/        # Registre et ligne de fermeture automatique d'issue
├── branding/               # Constructeur et données du badge d'adoption
├── demo/                   # Runner de la démo guidée, faux fournisseur IA, scénarios
├── policy_packs/           # Policy packs intégrés (laravel, node, php-security, vue)
├── infrastructure/         # Code de frontière partagé par les features
│   ├── scm/                # SCM multi-forge : base, providers, factory, web_links
│   ├── git/                # patch_applier, selective_stager, identity, risk_history_reader, test_matcher
│   ├── baseline/           # Dépôt local de baseline
│   ├── policy/             # Dépôt local de policy et chargeur de packs
│   ├── ci/                 # Builders SARIF/JUnit et masking
│   └── linter/external/    # Bridges Checkstyle/SAST (semgrep, gitleaks, bandit)
├── mcp_server.py           # Serveur MCP (stdio) + 18 tools / 19 resources / 7 prompts + mode --tool
├── updater.py              # Vérification de version (PyPI), blocage d'update obligatoire et version markers
└── ui/                     # Sous-paquet : composants TUI (Textual)
    ├── config_app.py       # TUI de `gitpr config` (stores env + projet)
    ├── issue_app.py        # TUI d'édition et publication d'issue (switch de sous-issue conditionné à la config, champ d'issue parente par numéro/URL)
    ├── pr_picker_app.py    # Sélecteur de PR pour issue rétroactive
    ├── transfer_issue_screen.py # Écran de transfert d'issue entre dépôts
    ├── commit_app.py       # TUI de message de commit
    ├── pr_base_app.py      # Modale de réparation de la branche de base à la publication
    ├── pr_publish_app.py   # TUI de l'éditeur de PR + sélection de staging + écrans de commit
    ├── chat_app.py         # TUI de chat de pair-programming
    ├── metrics_app.py      # TUI du tableau de bord des métriques (graphiques ASCII)
    ├── metrics_migration_app.py # Écran de migration du registre de métriques
    ├── linter_app.py       # Affichage des violations du linter
    ├── help_screen.py      # Modale d'aide (F1) — raccourcis et instructions
    ├── pr_publish_help.py  # Modale d'aide de l'éditeur de PR
    └── demo/               # Apps TUI de la démo guidée

scripts/            # Modèles de git hooks localisés (5 langues)
templates/          # Modèles distants servis depuis GitHub (--skill)
langs/              # Fichiers de traduction (pt_br, pt_pt, es, es_es, fr, fr_fr)
extensions/vscode/  # Extension VS Code thin client MCP
action.yml          # GitHub Action composite (gitpr check)
tests/              # Tests unitaires (unittest + mock)
docs/               # Documentation technique (EN canonique + suffixes de langue)
docs/adr/           # Architecture Decision Records (0001..0035)
```

---

## **📜 Registres de Décision d'Architecture**

Les décisions architecturales sont consignées comme ADR numérotées dans [docs/adr/](adr/) :

| ADR | Titre |
| --- | --- |
| [ADR-0001](adr/0001-scm-abstraction.md) | Abstraction SCM Multi-Forge (`ScmProvider`) |
| [ADR-0002](adr/0002-reviewer-suggestion.md) | Suggestion de Relecteurs pour Pull Requests (`suggest_reviewers`) |
| [ADR-0003](adr/0003-gitpr-release-subcommand.md) | Première sous-commande CLI (`gitpr release` via `click.group`) |
| [ADR-0004](adr/0004-gitpr-release-flat-modules.md) | `gitpr release` en modules plats (sans couches DDD) |
| [ADR-0005](adr/0005-fix-subcommand-package.md) | `gitpr fix` dans le sous-paquet `src/fix/` |
| [ADR-0006](adr/0006-review-pr-subcommand.md) | Revue de PR distante comme `gitpr review-pr`, avec `DiffSource` hors du moteur |
| [ADR-0007](adr/0007-split-apply-safety.md) | Split utilise sa propre capture de diff, exige un index propre et n'applique pas les smart excludes |
| [ADR-0008](adr/0008-secret-ruleset-location-and-severity.md) | Security ruleset embarqué dans le paquet, uniquement `error`/`warning` |
| [ADR-0009](adr/0009-metrics-ledger.md) | Registre d'usage en SQLite, une ligne par exécution, écriture synchrone |
| [ADR-0010](adr/0010-mentor-domain-package.md) | Structure de Domaine et Couplage de `gitpr mentor` |
| [ADR-0011](adr/0011-risk-scoring-domain-structure.md) | Architecture de Domaine et Ingestion de `gitpr risk` |
| [ADR-0012](adr/0012-policy-packs.md) | Policy Packs : manifeste déclaratif sur des skills fixes |
| [ADR-0013](adr/0013-baseline-suppressions.md) | Baseline de findings : fingerprint sans contenu, décisions auditables et couches |
| [ADR-0014](adr/0014-check-ci-command.md) | `gitpr check` : commande CI unifiée |
| [ADR-0015](adr/0015-editor-extension-thin-client.md) | Extension d'éditeur comme thin client MCP |
| [ADR-0016](adr/0016-project-local-pr-base.md) | Base de pull request définie au niveau du projet |
| [ADR-0017](adr/0017-secret-ruleset-coverage-extension.md) | Extension de couverture du security ruleset embarqué |
| [ADR-0018](adr/0018-reviewer-attach-returns-read-back.md) | `request_pull_request_reviewers` renvoie le read-back |
| [ADR-0019](adr/0019-canonical-package-version-ssot.md) | SSOT canonique de la version du paquet et synchronisation de la documentation agents |
| [ADR-0020](adr/0020-local-formato-registro.md) | Registre d'issue : emplacement, format et versionnement |
| [ADR-0021](adr/0021-sem-chave-de-usuario.md) | Registre unique par dépôt, sans clé utilisateur |
| [ADR-0022](adr/0022-verificacao-de-estado.md) | Vérification d'état et politique d'échec |
| [ADR-0023](adr/0023-insercao-e-idempotencia.md) | Insertion dans la description et idempotence |
| [ADR-0024](adr/0024-momento-da-pergunta-e-modos.md) | Moment de la question et modes d'exécution |
| [ADR-0025](adr/0025-uso-do-scmprovider.md) | Utilisation du ScmProvider et périmètre GitHub |
| [ADR-0026](adr/0026-ciclo-de-vida-do-registro.md) | Cycle de vie du registre |
| [ADR-0027](adr/0027-multiforge-issue-autoclose.md) | Fermeture automatique d'issue multi-forge (GitLab, Bitbucket, Azure) |
| [ADR-0028](adr/0028-per-provider-scm-settings.md) | Forge par dépôt et identifiant par provider |
| [ADR-0029](adr/0029-action-unified-check-migration.md) | Rupture de contrat dans la composite action (`action.yml`) avec `gitpr check` |
| [ADR-0030](adr/0030-documentation-site-language-fallback.md) | Contrat de fallback multilingue sur le site de documentation |
| [ADR-0031](adr/0031-dashboard-ascii-charts-and-tabbed-navigation.md) | Graphiques 2D en ASCII et navigation par onglets dans le tableau de bord des métriques |
| [ADR-0032](adr/0032-project-configuration-seed-segregation.md) | Séparation entre auto-seed d'exécution et provisionnement explicite des configurations de projet |
| [ADR-0033](adr/0033-per-repo-scm-provisioning-migration.md) | Note de migration SCM par dépôt et provisionnement automatisé |
| [ADR-0034](adr/0034-strict-boolean-update-check-migration.md) | Sémantique d'évaluation stricte du switch `GITPR_SKIP_UPDATE_CHECK` |
| [ADR-0035](adr/0035-map-reduce-per-provider-token-partitioning.md) | Découpage intra-fichier et limites de tokens par provider dans le map-reduce |

---

## **📚 Documentation Détaillée**

Chaque fonctionnalité dispose d'un guide dédié dans `docs/` (anglais canonique + `.pt_br` / `.pt_pt` / `.es_es` / `.fr_fr`) :

* [pull-request-publication.md](pull-request-publication.md) — Éditeur de PR (TUI, auto-commit, merge)
* [config-tui.md](config-tui.md) — `gitpr config` : catégories, stores env + projet, base de PR
* [pr-descricao-padrao.md](pr-descricao-padrao.md) — Mode par défaut de description de PR
* [understanding_chat_functionality.md](understanding_chat_functionality.md) — Chat de pair-programming
* [mcp-integration.md](mcp-integration.md) — Intégration MCP avec les éditeurs
* [mcp-annotations.md](mcp-annotations.md) — Annotations des outils MCP
* [mcp-prompts.md](mcp-prompts.md) — Prompts MCP prédéfinis
* [metricas-telemetria.md](metricas-telemetria.md) — Métriques et télémétrie locale
* [plugins-system.md](plugins-system.md) — Système de plugins global
* [map-reduce-diff.md](map-reduce-diff.md) — Map-reduce pour diffs géants
* [smart-excludes.md](smart-excludes.md) — Optimisation des tokens
* [hooks-versioning.md](hooks-versioning.md) — Versionnement et auto-sync des hooks
* [git-hooks-locais.md](git-hooks-locais.md) — Guide des git hooks locaux
* [linter-regras-customizadas.md](linter-regras-customizadas.md) — Règles du linter et linters externes
* [guia-regex-gitpr.md](guia-regex-gitpr.md) — Guide de regex pour les règles du linter
* [github-ci-linter.md](github-ci-linter.md) — Intégration CI du linter
* [blame-arqueologo.md](blame-arqueologo.md) — Archéologie du code (git blame)
* [issue-tui-help.md](issue-tui-help.md) — Issues standardisées et TUI
* [gitpr-issue-option.md](gitpr-issue-option.md) — Options de génération d'issue
* [issue-by-pr.md](issue-by-pr.md) — Issues rétroactives depuis des Pull Requests existantes (`--pr`)
* [issue-transfer.md](issue-transfer.md) — Transfert d'issue entre dépôts
* [sub-issues.md](sub-issues.md) — Sous-issues GitHub natives et nettoyage de Project boards
* [issue-autoclose.md](issue-autoclose.md) — Fermeture automatique d'issue (`--close-issue`)
* [commit-message-ia.md](commit-message-ia.md) — Messages de commit par IA
* [code-review-ia.md](code-review-ia.md) — Code review par IA
* [review-pr.md](review-pr.md) — Revue distante de pull request (`gitpr review-pr`)
* [fix-command.md](fix-command.md) — Findings de revue comme patches relisibles (`gitpr fix`)
* [split-command.md](split-command.md) — Découpage en commits atomiques (`gitpr split`)
* [release-notes.md](release-notes.md) — Changelog et notes de release (`gitpr release`)
* [check-ci.md](check-ci.md) — Check CI unifié (`gitpr check`)
* [risk-scoring.md](risk-scoring.md) — Score de risque local (`gitpr risk`)
* [policy-packs.md](policy-packs.md) — Policy packs qualité partagés (`gitpr policy`)
* [baseline-suppressions.md](baseline-suppressions.md) — Baseline et suppressions auditables (`gitpr baseline`)
* [mentor-mode.md](mentor-mode.md) — Explications pédagogiques du mentor (`gitpr mentor`)
* [explain-pr.md](explain-pr.md) — Générateur de guide pour relecteurs (`gitpr explain`)
* [tests-generate.md](tests-generate.md) — Génération de suites de tests par IA (`gitpr tests generate`)
* [suggested-reviewers.md](suggested-reviewers.md) — Relecteurs suggérés pour pull requests
* [scm-multiforge.md](scm-multiforge.md) — Support SCM multi-forge
* [demo.md](demo.md) — Démo guidée (`gitpr demo`)
* [badge.md](badge.md) — Badge d'adoption (`gitpr badge`)
* [editor-extension.md](editor-extension.md) — Extension d'éditeur VS Code
* [marketplace-publishing-guide.md](marketplace-publishing-guide.md) — Publication de l'extension sur le marketplace
* [usage-log.md](usage-log.md) — Journal local d'usage
* [install-wizard.md](install-wizard.md) — Assistant d'installation
* [i18n_explanation.md](i18n_explanation.md) — Moteur i18n
* [github-pat-integration.md](github-pat-integration.md) — Sécurité du GitHub PAT
* [git-status.md](git-status.md) — Liste d'état des fichiers non validés
* [untracked-files.md](untracked-files.md) — Explication des fichiers non suivis
* [auto-update.md](auto-update.md) — Auto-updater et blocage d'update obligatoire
* [version-markers.md](version-markers.md) — Version markers et ressources OTA
* [tutorial/install-from-source.md](tutorial/install-from-source.md) — Installation depuis les sources et déblocage du gate d'update
* [providers-ia.md](providers-ia.md) — Fournisseurs d'IA (Gemini, DeepSeek, Ollama)
* [skill-template.md](skill-template.md) — Système de skills et modèles
* [animated-spinner.md](animated-spinner.md) — Spinner animé et mots de réflexion
* [smart-cache.md](smart-cache.md) — Cache local MD5 des prompts
* [secret-scanning.md](secret-scanning.md) — Ruleset de détection de secrets intégré
* [sast-bridges.md](sast-bridges.md) — Bridges SAST (Semgrep, Gitleaks, Bandit)
* [testing-and-ci.md](testing-and-ci.md) — Suite de tests et workflows CI

Tutoriels (portugais uniquement) :

* [github-issue-prompt-com-gh.md](extra/github-issue-prompt-com-gh.md) — Formatage et mise à jour d'issues via gh CLI
* [como_reverter_commit_git_localmente.md](extra/como_reverter_commit_git_localmente.md) — Annulation de commits localement
* [testar_sem_usar_pypi.md](extra/testar_sem_usar_pypi.md) — Tester sans consommer une version PyPI
* [otimizacao-de-tokens.md](otimizacao-de-tokens.md) — Optimisation des tokens dans les fichiers de contexte (.gitpr.*.md)

---
