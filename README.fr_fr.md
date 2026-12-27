# **GitPR CLI 🚀** — Français

<p align="center">
  <img src="https://raw.githubusercontent.com/natanfiuza/gitpr/main/docs/logo.png" alt="GitPR Logo" width="150">
</p>

<p align="center">
  <a href="https://gitpr.natanfiuza.dev.br/"><img src="https://img.shields.io/badge/GitPR-quality--checked-blue" alt="GitPR"></a>
</p>

GitPR CLI est un outil d'automatisation en ligne de commande qui utilise l'intelligence artificielle de **Google Gemini**, **DeepSeek** et **Ollama** pour analyser vos modifications de code (git diff) ou des fichiers entiers. L'outil génère automatiquement des messages de commit au standard *Conventional Commits*, des descriptions détaillées de Pull Request et des revues de code approfondies visant à réduire la dette technique.

🌐 **Site web :** [gitpr.natanfiuza.dev.br](https://gitpr.natanfiuza.dev.br/) · 📂 **Dépôt :** [https://github.com/gitpr-cli/gitpr.git](https://github.com/gitpr-cli/gitpr.git)

----

## ⚡ **Démarrage Rapide**

### **1. Installation via PyPI**

Installez GitPR CLI avec `pip` :

```bash
pip install gitpr-cli
```

### **2. Le Voir Fonctionner (Sans Configuration)**

GitPR embarque une visite guidée sur un diff d'exemple. Elle n'a besoin d'aucune clé d'API, d'aucun dépôt Git et d'aucune connexion :

```bash
gitpr demo
```

> **Visite Guidée :** Six écrans qui parcourent un exemple réel — le diff, le message de commit, la revue de code et la description de la pull request — avec les réponses enregistrées une fois et rejouées. Utilisez `--no-tui` pour le texte brut et `--scenario security-issue` pour l'autre exemple.  
> 📖 **Documentation complète :** [https://gitpr.natanfiuza.dev.br/docs/demo?lang=fr](https://gitpr.natanfiuza.dev.br/docs/demo?lang=fr)

### **3. Initialisation dans un Nouveau Dépôt**

Pour initialiser GitPR dans le dossier d'un nouveau dépôt, exécutez :

```bash
gitpr --install
```

> **Configuration Guidée :** Configuration guidée qui télécharge des modèles de skills, installe des Git Hooks, configure MCP pour vos éditeurs et vérifie la clé d'API de votre fournisseur d'IA.  
> 📖 **Documentation complète :** [https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=fr](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=fr)

## **🛠️ Technologies et Bibliothèques Utilisées**

Ce projet a été développé en Python et utilise les bibliothèques principales suivantes :

* [**Click**](https://click.palletsprojects.com/) : Pour créer une interface en ligne de commande (CLI) robuste et conviviale.
* [**Google GenAI**](https://pypi.org/project/google-genai/) : SDK officiel pour l'intégration directe avec l'API Gemini.
* [**OpenAI**](https://pypi.org/project/openai/) : Bibliothèque utilisée en raison de sa compatibilité totale avec la puissante API **DeepSeek**.
* [**Python-dotenv**](https://pypi.org/project/python-dotenv/) : Pour la gestion sécurisée des variables d'environnement.
* [**Pytest**](https://docs.pytest.org/) : Pour exécuter des tests unitaires de manière simple, colorée et lisible dans la console.
* [**Cryptography**](https://cryptography.io/) : Pour garantir que votre `GEMINI_API_KEY` est stockée de manière chiffrée et sécurisée sur le disque.
* [**PyYAML**](https://pyyaml.org/) : Utilisé pour lire et traiter les règles personnalisées d'analyse statique du fichier `.gitpr.linter.yml`.
* [**Textual**](https://textual.textualize.io/) : Puissante bibliothèque pour créer des Interfaces Graphiques de Terminal (TUI), utilisée dans le panneau interactif de génération et d'édition d'issues.
* [**Requests**](https://pypi.org/project/requests/) : Bibliothèque élégante et robuste pour les requêtes HTTP, utilisée pour communiquer avec l'API REST de GitHub.
* [**MCP**](https://pypi.org/project/mcp/) : SDK Python officiel pour le Model Context Protocol, permettant à GitPR de s'intégrer directement avec les éditeurs et IDE dotés d'IA.

----

## 🧪 Exécution des Tests

Pour garantir que la logique de capture Git et l'intégration avec l'IA fonctionnent correctement, nous utilisons des tests unitaires.

1. Installez les dépendances de test (si ce n'est pas déjà fait) :
   ```bash
   pipenv install --dev pytest
   ```

2. Exécutez les tests avec la commande :
   ```bash
   pipenv run pytest -v
   ```
Pytest détectera automatiquement les fichiers dans le dossier `tests/` et affichera un rapport détaillé de l'exécution.

----
## **⚙️ Installation et Configuration**

### **Installation depuis PyPI (Recommandé)**

1. Installez le paquet avec pip :
   ```bash
   pip install gitpr-cli
   ```
2. Lors de la première exécution, l'assistant vous guidera :
   ```bash
   $ gitpr
   ```
```bash
🚀 Intelligent PR Automation with AI

🔧 First run detected! Let's configure GitPR CLI.

🔑 Enter your GEMINI_API_KEY:

📄 Default output filename pattern [{branch}_{datetime}_PR_DESC.md]:
```
*Note : Votre configuration sera enregistrée en toute sécurité dans le fichier `~/.gitpr/.env`.*

*Note (mises à jour) : GitPR est distribué exclusivement via PyPI. À chaque exécution, il vérifie si une version plus récente a été publiée et, le cas échéant, **bloque l'exécution** et demande d'exécuter `pip install --upgrade gitpr-cli`. Voir [gitpr.natanfiuza.dev.br/docs/auto-update](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=fr).*

> **🔒 Note de Sécurité :** GitPR CLI utilise le chiffrement symétrique (Fernet). Votre clé API est stockée sous forme de hash dans le fichier `.env`, et la clé maîtresse pour le déchiffrement est générée automatiquement dans `~/.gitpr/secret.key`. **Ne partagez jamais votre fichier secret.key.**

### À Partir du Code Source

1. Clonez le dépôt : `git clone https://github.com/gitpr-cli/gitpr.git`

2. Entrez dans le dossier : `cd gitpr`

3. Installez en mode éditable :
```bash
pip install -e .
```
4. Exécutez : `gitpr`

> Vous préférez un environnement isolé ? Installez les dépendances avec `pipenv install google-genai openai python-dotenv click cryptography` et lancez `pipenv run python src/main.py`.
>
> **Note sur le portail de mise à jour :** une installation depuis les sources annonce la version présente dans votre checkout ; un arbre en retard sur la release publiée est donc arrêté au démarrage. Voir [Installer GitPR depuis les sources](docs/tutorial/install-from-source.fr_fr.md).

## **💻 Comment Utiliser**

GitPR dispose d'un comportement par défaut puissant et de plusieurs options avancées pour vous assister dans votre quotidien de développeur.

### **Comportement par Défaut (Pull Request)**
Exécutez simplement la commande nue dans votre terminal :
```bash
gitpr
```
L'outil se synchronisera avec le dépôt distant (`git fetch`), comparera vos modifications avec la branche principale distante (ex. : `origin/main`) et générera un fichier Markdown (ex. : `feature-login_20260421110134_PR_DESC.md`) à la racine de votre projet avec la suggestion complète pour votre Pull Request.

### **Options et Commandes Avancées**
Vous pouvez passer les *flags* suivants pour des actions spécifiques :

* `gitpr demo` : **Visite guidée** sur un diff d'exemple fourni avec l'outil — le message de commit, la revue de code et la description de la pull request, produits par le pipeline réel sur un exemple enregistré. Aucune clé d'API, aucun dépôt Git et aucune connexion ne sont nécessaires, ce qui en fait la première chose à lancer sur une machine neuve. Utilisez `--scenario <name>` pour un autre exemple, `--lang <code>` pour une autre langue, `--no-tui` pour le texte brut. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/demo?lang=fr)
* `gitpr badge` : **Badge d'adoption pour votre README.** Affiche le snippet Markdown — `--readme` n'affiche que la ligne, `--style` choisit le style shields.io (`flat`, `flat-square`, `for-the-badge`). Rien n'est écrit dans votre README. Les pull requests publiées portent un badge à elles, avec les comptages du linter du diff ; `GITPR_BADGE=false` le désactive. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/badge?lang=fr)
* `gitpr config` : **Écran de configuration interactif (TUI).** Ouvre une interface de terminal master-detail pour inspecter, modifier et valider les paramètres dans `~/.gitpr/.env`. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=fr)
* `gitpr release` : **Générateur de changelog et de release notes.** Analyse l'historique git et les descriptions de PR pour générer des release notes structurées, suggérer la prochaine version sémantique (SemVer) et publier des releases sur la forge configurée. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=fr)
* `gitpr fix [<finding_id>]` : **Correcteur automatique de revue de code.** Lit les constats de la dernière revue de code (`.gitpr/reports/review/findings.json`), génère des correctifs sécurisés avec l'IA et les applique après confirmation avec support d'annulation (rollback). 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=fr)
* `gitpr split` : **Séparateur de commits atomiques.** Analyse un arbre de travail contenant plusieurs préoccupations et utilise l'IA pour regrouper les hunks par intention en commits atomiques ordonnés sans jamais altérer vos fichiers. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=fr)
* `gitpr tests generate` : **Générateur de tests unitaires.** Échafaude et génère automatiquement des suites de tests unitaires pour les fonctions et modules modifiés (pytest, jest, vitest, phpunit, pest). 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/tests-generate?lang=fr)
* `gitpr mentor [<finding_id>]` : **Explications Pédagogiques (Mode Mentor Junior).** Décompose les constats de la revue de code avec un contexte éducatif (« pourquoi c'est important », analogie du monde réel, questions guidées et point clé à retenir) pour favoriser l'apprentissage et le mentorat des développeurs. Fonctionne de manière autonome sur la dernière revue ou avec `--finding <id>`. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=fr)
* `gitpr explain` : **Générateur de guide de revue (Reviewer Guide).** Produit un résumé architectural et une visite guidée du diff pour accélérer les revues de code humaines. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=fr)
* `gitpr review-pr <numéro_pr>` : **Revue de PR distante.** Récupère et effectue une revue de code complète assistée par IA sur une pull request distante sans nécessiter de checkout local. Utilisez `--post-comment` pour publier la revue comme commentaire sur la PR. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=fr)
* `gitpr risk` : **Évaluation locale des risques pour les diffs.** Calcule un score de risque déterministe et explicable (0.0 à 100.0) et un badge (`LOW 🟢`, `MEDIUM 🟡`, `HIGH 🟠`, `CRITICAL 🔴`) à partir de signaux locaux du dépôt (chemins critiques, absence de tests, migrations, historique de bugs et constats statiques). Utilisez `--file <chemin>`, `--format json`, `--base <ref>` ou `--no-history`. Automatiquement inclus dans les revues de code (`GITPR_RISK_INCLUDE_IN_REVIEW=true`). 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=fr)
* `gitpr policy` : **Politique qualité partagée par le dépôt.** Adopte un **Policy Pack** YAML versionnable — skills de revue, règles de linter, overrides de sévérité, chemins critiques, poids de risque et conventions de PR/commit — et enregistre le choix dans `.gitpr/policy.lock.yml`, de sorte que la revue, le linter et le score de risque s'exécutent sous la même politique, avec une somme de contrôle par pack. `list`, `validate`, `show`, `use`, `init`, `install`, `off`. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=fr)
* `--init` : **Assistant de configuration de forge SCM.** Guide pas à pas la configuration des identifiants et paramètres pour GitHub, GitLab, Bitbucket Cloud ou Azure DevOps. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=fr)
* `gitpr baseline` : **Baseline et suppressions auditables pour l'adoption en legacy.** Enregistre dans `.gitpr/baseline.json` les constats que le dépôt a déjà, donc chaque exécution classe chaque constat comme `new`, `existing`, `resolved`, `ignored` ou `accepted_debt` — et **seul `new` bloque**. Toute suppression porte un motif, et la dette acceptée porte un responsable et une échéance optionnelle. `create`, `show`, `validate`, `update`, `suppress`, `unsuppress`. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=fr)
* `gitpr check` : **Commande unifiée de vérification pour CI.** Consolide le linter statique, la détection des secrets, les bridges SAST externes (Semgrep, Gitleaks, Bandit), la revue de code par IA optionnelle, l'évaluation des risques et la baseline dans une seule commande de pipeline. Produit des artefacts en **SARIF 2.1.0**, **JSON** ou **JUnit XML** avec des codes de sortie déterministes (`0`, `1`, `2`). 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/check-ci?lang=fr)
* `gitpr metrics` : **Registre local d'utilisation et tableau de bord des métriques.** Enregistre une ligne par commande exécutée dans un registre SQLite local et le relit : `export` (CSV/JSON), `bundle`, `merge`, `dashboard` (TUI avec graphiques ASCII), `migrate`, `prune`, `purge`. Les coûts utilisent une table USD intégrée, surchargeable par modèle via `GITPR_METRICS_PRICE_<MODEL>_INPUT`/`_OUTPUT`. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=fr)
* `-c` ou `--commit` : Exécute un `git diff` local et affiche **uniquement le message de commit suggéré**.
* `-r` ou `--review` : Effectue un **Code Review** détaillé des modifications locales.
* `-f` ou `--fullreview` : Effectue un **Code Review Complet** analysant toutes les modifications depuis la branche distante.
* `-i <fichier>` ou `--input <fichier>` : **Audit Complet de Fichier.** Doit être utilisé avec `-r` ou `-f` ; ignore l'historique git et fait un Code Review du fichier entier. Excellent pour agir comme consultant en refactorisation de code legacy.
* `--provider <gemini|deepseek|ollama>` : Force l'utilisation d'une IA spécifique uniquement pour cette exécution, en ignorant celle par défaut enregistrée dans `.env`.
* `--lang <code>` : Force la langue de l'interface pour cette exécution (ex. : `en_us`, `fr_fr`). Remplace `GITPR_LANG` du `.env` sans persister le changement.
* `-ch` ou `--chat` : Ouvre le **Chat Interactif de Pair Programming** — un terminal TUI où l'IA voit votre diff actuel et maintient une conversation contextuelle. Dispose d'une mémoire par branche, de commandes slash (`/explain`, `/tests`, `/optimize`, `/clear`), d'auto-patching (F5), de rafraîchissement de diff (F2) et d'exportation de session (F6).
* `-l` ou `--linter` : Exécute **uniquement le linter statique local** (sans appels à l'IA). Idéal pour une utilisation dans les pipelines CI/CD afin de bloquer le code non conforme.
* `--status` : Liste les modifications de fichiers non commités catégorisées comme **nouveaux**, **modifiés** et **supprimés** — rapide, sans IA, sans réseau. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=fr)
* `--no-unstaged-check` : Ignore la vérification des fichiers unstaged avant le traitement IA pour une seule exécution. Équivalent à `GITPR_SKIP_UNSTAGED_CHECK=true` pour une exécution. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/git-status?lang=fr)
* `--linter-setup` : **Assistant interactif de linters externes.** Guide l'installation et la configuration de linters externes (ESLint, PHPCS, Stylelint) comme bridge via Checkstyle XML. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=fr)
* `--mcp` : Démarre GitPR en tant que **serveur MCP** (Model Context Protocol) sur le transport stdio. Permet l'intégration avec VS Code, Cursor, Claude Desktop et d'autres éditeurs compatibles MCP — exposant toutes les capacités IA de GitPR comme outils directement dans votre IDE. Également disponible en tant que commande autonome `gitpr-mcp`.
* `--plugins` : Liste tous les **plugins installés globalement** — packs de linter personnalisés de `~/.gitpr/plugins/linter/` et modèles de prompt MCP de `~/.gitpr/plugins/prompts/`. Ces plugins s'appliquent à tous vos projets sans duplication. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/plugins-system?lang=fr)
* `--install` : **Assistant de Configuration Interactif.** Exécute une configuration guidée en 4 étapes : télécharge les skill templates, installe les Git Hooks, configure MCP pour les éditeurs détectés et vérifie/demande votre clé API du fournisseur d'IA. Chaque étape demande confirmation avant de continuer.
* `-ih` ou `--installhooks` : Installe automatiquement les **Git Hooks locaux** (`pre-commit` et `prepare-commit-msg`) dans votre dépôt.
* `-s` ou `--skill` : Crée les fichiers de template de contexte IA (`.gitpr.commit.md`, `.gitpr.pr.md`, `.gitpr.review.md`, `.gitpr.filereview.md`, `.gitpr.issue.md`, `.gitpr.blame.md`) et le Linter (`.gitpr.linter.yml`) dans `.gitpr/skill/`.
* `-is` ou `--issue` : Génère automatiquement un brouillon d'une **Issue standardisée** et ouvre une interface interactive (TUI) pour l'édition ou l'envoi direct via l'API REST. Cette fonctionnalité dispose de **4 moteurs de contexte** selon la combinaison de commandes :
  * **Issue de Nouveau Code (`gitpr -is`) :** Lit le `git diff` actuel. **Pourquoi utiliser :** Idéal pour documenter rapidement la tâche que vous venez de programmer, avant de commiter.
  * **Issue d'Épique/Release (`gitpr -is -ht`) :** Lit l'historique complet de la branche actuelle (Git Log + Cache PR). **Pourquoi utiliser :** Idéal pour générer une documentation consolidée d'une release entière ou d'une *feature* importante qui a pris plusieurs jours/commits à terminer.
  * **Issue de Dette Technique/Archéologique (`gitpr -is -b fichier:lignes`) :** Lit la chronologie d'une règle métier spécifique. **Pourquoi utiliser :** Idéal pour documenter la dette technique, en expliquant comment un bloc de code legacy a évolué et pourquoi il doit être refactorisé.
  * **Issue Rétroactive de Pull Request (`gitpr -is --pr [numéro]`) :** Lit une pull request existante (métadonnées, description et diff), avec un sélecteur interactif lorsque le numéro est omis. **Pourquoi utiliser :** Idéal pour documenter rétroactivement une pull request déjà ouverte ou fusionnée. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=fr)
* `-is --parent <N|URL>` / `--remove-from-projects` : **Sous-issues GitHub natives et nettoyage des tableaux de projets.** Modificateurs de `--issue` (ils ne peuvent pas être utilisés seuls) : `--parent` (numéro de l'issue, `#N`, ou URL d'issue GitHub — y compris une issue d'un autre dépôt, auquel cas la question de transfert est ignorée) lie l'issue créée comme sous-issue GitHub native via GraphQL `addSubIssue` ; `--remove-from-projects` la retire de tous les tableaux GitHub Projects v2 où elle a été ajoutée automatiquement. Les deux étapes s'exécutent indépendamment et dégradent gracieusement sur les autres forges. Activez la question dans le formulaire avec l'interrupteur **Demander de créer comme sous-issue** dans `gitpr config` → **Issue** (`issue.sub_issue_enabled` dans `.gitpr/conf/gitpr.config.yml`, repli global `GITPR_ISSUE_SUBISSUE`). 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=fr)
* **Transfert d'Issue entre Dépôts :** Après la création d'une issue avec `gitpr -is`, propose en option de la transférer vers un autre dépôt de la même forge (GitHub et GitLab). Opt-in par dépôt via `issue.transfer_enabled` dans `.gitpr/conf/gitpr.config.yml` (ou `gitpr config` → **Issue**), avec `GITPR_ISSUE_TRANSFER` comme fallback global. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=fr)
* `--explain` : Génère et inclut un guide d'explication du code dans la description de la PR. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/explain-pr?lang=fr)
* `--no-suggest-reviewers` : Désactive les suggestions automatiques de réviseurs basées sur le blame dans le publicateur de PR. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=fr)
* `--close-issue` / `--no-close-issue` : Contrôlent la **fermeture automatique de l'issue**. Une fois que `gitpr -is` a créé une issue sur GitHub, l'exécution suivante de `gitpr` propose d'ajouter `close #N` à la description de la Pull Request — l'enregistrement est conservé dans `.gitpr/conf/github.yml`, que GitPR ajoute automatiquement au `.gitignore`. `--close-issue` accepte sans demander, `--no-close-issue` ignore la vérification pour l'exécution et `GITPR_ISSUE_AUTOCLOSE=false` désactive la fonctionnalité. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=fr)
* **Publicateur de Pull Request (par défaut) :** Exécuter `gitpr` génère la description de la PR avec l'IA, enregistre le fichier `.md` dans `.gitpr/reports/pr_desc/` et ouvre une interface interactive dans le terminal (TUI) pour réviser, éditer et publier la Pull Request directement sur la forge SCM configurée (GitHub, GitLab, Bitbucket Cloud ou Azure DevOps) via l'API REST. Avant la génération, GitPR vérifie la présence de fichiers non suivis (unstaged) et propose un modal pour les gérer, tout en suggérant automatiquement des réviseurs via `git blame`. Utilisez `--no-publish` pour enregistrer uniquement le fichier de la PR localement sans ouvrir le publicateur, ou `--no-edit` pour faire un auto-commit des modifications en attente (avec validation du lint), un auto-push et une publication immédiate — avec gestion des mises à jour des PR existantes, un auto-merge optionnel et un retour d'erreur clair en cas de conflits de merge. Utilisez `--base <branch>` pour changer la branche cible. 📖 [Documentation complète](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=fr)
* `-h` ou `--help` : Affiche l'aide générale avec toutes les options. Utilisez-le avec un autre flag pour une **aide contextuelle** (ex. : `gitpr -h --issue`, `gitpr -h --linter`) avec un lien direct vers la documentation détaillée de chaque fonctionnalité.
* `-u` ou `--update` : Vérifie sur PyPI la version la plus récente de GitPR et indique comment la mettre à jour (Auto-Updater).

> **⚙️ Note Technique (--hook) :** GitPR possède un flag caché `--hook <fichier>` qui est déclenché exclusivement par le système de Git Hooks en arrière-plan. Il permet à l'IA d'injecter le message suggéré directement dans le fichier temporaire de Git, sans encombrer votre terminal.
>
> **⚙️ Note Technique (--pre-save) :** GitPR possède un flag caché de debug `--pre-save` qui peut être combiné avec n'importe quelle commande IA (ex. : `gitpr -c --pre-save`). Avant chaque appel à l'IA, il enregistre le payload complet qui sera envoyé au modèle (system instruction + prompt + compteurs de caractères) dans un fichier `_{action}-{dateheure}.json` dans le dossier actuel, puis poursuit normalement. Utile pour inspecter les prompts très volumineux. Note : lorsque la réponse provient du cache local, aucun appel n'est effectué et aucun fichier n'est généré.

### 📦 Diffs Volumineux (Map-Reduce)

Lorsque le diff est trop volumineux pour un seul appel à l'IA (au-dessus d'environ 90 000 tokens estimés), GitPR le divise automatiquement en lots par fichier, demande à l'IA un résumé technique de chaque partie (Map) et unifie le tout dans le message de commit, la review ou la description de PR finale (Reduce). Aucun flag nécessaire — s'active à la demande et affiche la progression dans la console.

📚 Documentation complète : [gitpr.natanfiuza.dev.br/docs/map-reduce-diff](https://gitpr.natanfiuza.dev.br/docs/map-reduce-diff?lang=fr)

## 🛡️ Linter Local (Analyse Statique et Sécurité)

GitPR CLI vous permet de définir des règles strictes qui seront validées instantanément pendant `--review` ou `--fullreview`, sans dépendre de l'IA. C'est idéal pour empêcher les erreurs courantes (comme `console.log` ou les IP de test) ou les secrets exposés d'atteindre le dépôt. Le moteur inclut une **analyse intégrée de secrets** (clés d'API, tokens, clés privées) et des **ponts SAST** avec des linters externes.

### Comment configurer `.gitpr.linter.yml` :
En exécutant `gitpr --skill`, un template sera généré. Vous pouvez configurer des règles en utilisant des Expressions Régulières (Regex) :

```yaml
rules:
  - name: "check-localhost"
    extensions: ["js", "php"] # Extensions à valider
    regex: 'http(s)?://(localhost|127\.0\.0\.1)' # Ce qu'il faut rechercher
    message: "🚨 Localhost usage detected in file {file_name}"
    ignore_comments: true # Ignore si la ligne est commentée
    ignore_paths: # Dossiers ou fichiers ignorés (accepte *)
      - "vendor/*"
      - "node_modules/*"
```

Le Linter analyse uniquement les **lignes ajoutées** dans votre `git diff`, garantissant une exécution ciblée et extrêmement rapide. S'il y a des violations, elles apparaîtront en évidence en haut de votre fichier de review.

### Linters Externes et Ponts SAST (Bridge via Checkstyle / JSON)

Si votre projet utilise déjà des outils comme ESLint, PHP_CodeSniffer, Stylelint, ou des analyseurs de sécurité (Semgrep, Gitleaks, Bandit), GitPR peut agir comme bridge — en les exécutant en arrière-plan et en filtrant les erreurs **uniquement sur les lignes que vous avez modifiées** dans votre diff actuel. Tout linter qui émet des rapports au format `checkstyle` ou JSON est pris en charge.

Au lieu de configurer le YAML manuellement, utilisez l'assistant interactif :

```bash
gitpr --linter-setup
```

L'assistant affiche des presets préconfigurés (PHPCS, ESLint, Stylelint, Semgrep, Gitleaks, Bandit — contrôlés à distance via `templates/gitpr.linter-presets.json`), vous guide avec la commande d'installation native (ex. : `npm install --save-dev eslint`) et injecte le bloc `external_linters` correct dans votre `.gitpr.linter.yml`.

Chaque exécution — manuelle via `--linter` ou automatique avant les commits — consolide les Règles Regex et les Linters Externes dans un rapport Markdown unique enregistré dans `.gitpr/reports/linter/` (personnalisable via `OUTPUT_FILE_NAME_LINTER`). Le rapport n'est généré que lorsque des violations sont détectées — les exécutions propres ne créent aucun fichier.

## ⚡ Évaluation locale des risques (gitpr risk)

GitPR calcule un score de risque local, déterministe et explicable (de `0.0` à `100.0`) pour chaque fichier modifié individuellement ainsi que pour l'ensemble de la pull request. Il n'effectue aucun appel réseau, ne consomme aucun jeton d'IA et évalue les signaux du dépôt et de Git hors-ligne :

* **Chemins critiques et sécurité (`+25`) :** Authentification, facturation, identifiants et modules opérationnels sensibles.
* **Base de données et infrastructure (`+20`) :** Migrations, définitions de schéma, workflows CI/CD, Docker et configurations Kubernetes.
* **Absence de tests (`+15`) :** Code de production exécutable modifié sans modifications correspondantes de tests dans le diff.
* **Signaux d'historique (`+10` à `+20`) :** Fichiers associés à des corrections de bugs récentes, des réversions ou une forte rotation de commits.
* **Constats :** Constats bloquants (`+25`) ou critiques (`+15`) signalés par les linters statiques ou les scanners de secrets.
* **Présence de tests (`-10`) :** Crédit atténuant lorsque des fichiers de test sont ajoutés ou modifiés aux côtés du code.

### Niveaux de risque et badges

| Niveau | Plage de score | Badge | Signification |
|---|---|---|---|
| **LOW** | 0.0 – 24.0 | `LOW 🟢` | Modifications de routine avec faible probabilité de régression |
| **MEDIUM** | 25.0 – 49.0 | `MEDIUM 🟡` | Modifications modérées nécessitant une vigilance normale en revue |
| **HIGH** | 50.0 – 79.0 | `HIGH 🟠` | Modifications significatives touchant des zones critiques ou manquant de tests |
| **CRITICAL** | 80.0 – 100.0 | `CRITICAL 🔴` | Forte exposition aux régressions, bloqueurs ou impacts architecturaux sensibles |

### Formule d'agrégation (50 / 30 / 20)

Le score agrégé de la PR combine :
* **50%** : Score maximal d'un fichier individuel
* **30%** : Moyenne pondérée des scores par lignes modifiées
* **20%** : Score des constats critiques agrégés

### Intégration dans les revues

Lorsqu'activé (`GITPR_RISK_INCLUDE_IN_REVIEW=true` dans `~/.gitpr/.env`), GitPR ajoute automatiquement une section `## ⚡ Évaluation des risques` aux rapports de revue générés (`-r`, `-f`, `gitpr review-pr`) et oriente le prompt de revue IA vers les zones critiques.

```bash
gitpr risk                        # Calcule le risque pour le diff actuel
gitpr risk --file src/auth.py     # Décompose le risque pour un fichier spécifique
gitpr risk --format json          # Sortie JSON pour les pipelines CI/CD
gitpr risk --base main            # Évalue par rapport à une référence git explicite
```

📖 **Documentation complète :** [gitpr.natanfiuza.dev.br/docs/risk-scoring](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=fr)

## 🧾 Adoption en legacy : baseline et suppressions auditables (gitpr baseline)

Adopter GitPR dans un dépôt qui porte déjà des centaines de constats, c'est le moment où l'outil est le moins utile : le portail échoue sur des problèmes que personne n'a introduits dans ce changement, et les alternatives sont de l'éteindre ou de passer un sprint à corriger du code que personne ne touche. Un **baseline** est le registre de ce que le dépôt a déjà, commité dans Git, pour que chaque exécution classe ce qu'elle trouve au lieu de partir de zéro.

```bash
gitpr baseline create                    # Enregistre les constats du diff actuel
gitpr baseline show                      # Les constats, les décisions et les décomptes
gitpr baseline validate                  # Chaque défaut du fichier — exit 1 sur n'importe lequel
gitpr baseline update                    # Réenregistre le diff du jour, en gardant les décisions
gitpr baseline suppress <id> --reason "…"    # Une décision au sujet d'un constat
gitpr baseline unsuppress <id>           # Retire une décision
```

Une suppression n'est pas un filtre silencieux : elle porte un **motif**, un auteur et une date, et la dette acceptée porte un **responsable** et une **échéance** optionnelle. `--scope finding|line|file|rule` élargit une décision au-delà d'un constat, et tout ce qui est plus large qu'un constat vit dans `.gitpr/baseline.overrides.yml`, où il se relit avec le code. Un checksum sur le registre attrape une modification faite hors de GitPR — `gitpr baseline validate` nomme la divergence au lieu d'appliquer le fichier. Un **Policy Pack** peut porter son propre bloc `baseline:`, appliqué en mémoire et attribué au pack.

Quatre variables dans `~/.gitpr/.env`, également modifiables via `gitpr config`, section **Baseline** :

| Clé | Défaut | Effet |
|---|---|---|
| `GITPR_BASELINE_ENABLED` | `true` | `false` → aucune exécution ne lit le baseline : le comportement de toutes les versions précédentes, octet pour octet |
| `GITPR_BASELINE_PATH` | *(vide)* | `.gitpr/baseline.json` ; un chemin relatif se résout depuis la racine du dépôt |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` | Un checksum divergent rend le registre inutilisable : les flux qui bloquent refusent et sortent avec un code non nul |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` | `false` → `.gitpr/baseline.overrides.yml` n'est pas lu |

Seul un constat de niveau `error` en `new` sort avec un code non nul, et seuls les constats `new` comptent dans le risque — tout le reste arrive au rapport de risque comme preuve à zéro point avec son état. Le baseline n'est jamais envoyé à l'IA, et aucune entrée ne garde de code ni de secret : le fichier est commité, donc seul un digest de la ligne fautive est conservé.

📖 **Documentation complète :** [gitpr.natanfiuza.dev.br/docs/baseline-suppressions](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=fr)

## 🤝 Signature de Co-auteur

Chaque message de commit généré par GitPR porte automatiquement le trailer de co-auteur :

```text
Co-Authored-By: Gitpr-cli <gitpr@natanfiuza.dev.br>
```

Le trailer est ajouté par programmation (jamais par l'IA) dans tous les flux : suggestion en console (`gitpr -c`), hook `prepare-commit-msg`, auto-commit (`--no-edit`), TUI de publication de PR et l'outil MCP `generate_commit_message`. Il est idempotent — jamais dupliqué lorsque le message le contient déjà — et reste masqué sur l'écran d'édition de la TUI, étant injecté uniquement à l'exécution du commit.

📖 **Documentation complète :** [gitpr.natanfiuza.dev.br/docs/commit-message-ia](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=fr)

## 🏷️ Badge de Pull Request

Chaque pull request publiée par GitPR porte un badge au bas du corps, avec ce que le linter local a compté sur ce diff :

```text
GitPR | 0 errors · 2 warnings
```

Il est construit à partir d'une mesure réelle, jamais d'une affirmation : rouge quand un constat bloquant est là, jaune pour l'avertissement, vert quand les règles n'ont rien trouvé — et **aucun badge quand aucune règle de linter n'est configurée**, parce qu'un badge vert sur un diff que personne n'a vérifié dirait quelque chose que GitPR ne peut pas soutenir. Il est actif par défaut ; `GITPR_BADGE=false` le désactive, et `gitpr --skill` est ce qui lui donne des règles à compter.

Pour votre propre README il existe un badge statique. `gitpr badge --readme` affiche la ligne et n'écrit rien — la coller est votre décision :

[![GitPR](https://img.shields.io/badge/GitPR-quality--checked-blue)](https://gitpr.natanfiuza.dev.br/)

📖 **Documentation complète :** [gitpr.natanfiuza.dev.br/docs/badge](https://gitpr.natanfiuza.dev.br/docs/badge?lang=fr)

## 🔗 Fermeture Automatique de l'Issue (--close-issue)

`gitpr -is` crée une issue, et la Pull Request est l'endroit où elle est fermée. Cette fonctionnalité transporte le numéro de l'un à l'autre : lorsque `F3` crée l'issue sur GitHub, GitPR l'enregistre dans `.gitpr/conf/github.yml` (ajouté automatiquement au `.gitignore`) — une issue à la fois, la dernière gagne.

À l'exécution suivante de `gitpr`, avant que la description ne soit générée, GitPR vérifie l'issue enregistrée sur GitHub. Tant qu'elle est ouverte, il propose d'ajouter `close #N` au corps de la Pull Request ; la ligne devient un paragraphe distinct à la fin et n'est jamais dupliquée. Le merge de la Pull Request ferme alors l'issue automatiquement.

| Flag / configuration | Effet |
|---|---|
| `--close-issue` | Ajoute la ligne sans demander (l'issue est toujours vérifiée) |
| `--no-close-issue` | Ignore la vérification pour cette exécution — aucun enregistrement n'est lu et aucun appel au forge n'est effectué |
| `GITPR_ISSUE_AUTOCLOSE=false` | Désactive la fonctionnalité pour toutes les exécutions ; `--close-issue` ne la réactive pas |
| `GITPR_ISSUE_AUTOCLOSE_TIMEOUT` | Secondes d'attente du forge lors de la vérification de l'issue (par défaut `5`) |

GitHub uniquement ; les autres forges ignorent la fonctionnalité en silence. Une exécution sans terminal ne pose pas de question — utilisez `--close-issue` pour participer. L'enregistrement survit à une publication échouée ou annulée et n'est effacé qu'après l'arrivée du corps sur le forge ; une issue fermée, supprimée ou un numéro de pull request s'oublient seuls, et un enregistrement d'un autre dépôt est ignoré et conservé.

📖 **Documentation complète :** [gitpr.natanfiuza.dev.br/docs/issue-autoclose](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=fr)

## 🧠 Architecture Multi-Modèle (IA Agnostic)

GitPR n'est pas lié à une seule Intelligence Artificielle. Lors de la configuration initiale, l'utilisateur peut choisir son moteur par défaut. Nous prenons actuellement en charge :
* **Google Gemini** (Par défaut : `gemini-pro-latest`)
* **DeepSeek** (Par défaut : `deepseek-v4-pro`)
* **Ollama** (Local) — exécutez des modèles localement sans Internet, entièrement compatible avec le format de l'API OpenAI

Vous pouvez changer dynamiquement de modèles en configurant les variables `GEMINI_API_MODEL_PRIMARY` ou `DEEPSEEK_API_MODEL_PRIMARY` dans votre fichier `~/.gitpr/.env`, ou basculer en temps réel en utilisant le flag `--provider`.

## 🎯 Système de "Skills" Personnalisables (Prompt Engineering)

Au lieu de cacher les instructions d'IA dans le code source, GitPR utilise des fichiers Markdown locaux qui agissent comme des *System Instructions*. En exécutant `gitpr -s`, les fichiers suivants sont générés dans `.gitpr/skill/` pour personnaliser la "persona" de l'IA selon les règles métier de votre entreprise :

* `.gitpr.commit.md` : Règles pour générer des messages de commit courts.
* `.gitpr.pr.md` : Structure de rubriques obligatoire pour la description du Pull Request.
* `.gitpr.review.md` : Définit le focus architectural (ex. : SOLID, Clean Code) pour l'analyse du diff.
* `.gitpr.filereview.md` : Définit des règles strictes de cohésion et de couplage pour l'audit complet de fichier (utilisé avec `--input`).
* `.gitpr.issue.md` : Définit la structure et le niveau de détail requis pour générer des Issues standardisées (utilisé avec `--issue`).
* `.gitpr.blame.md` : Définit le focus de l'analyse archéologique pour le traçage de code legacy (utilisé avec `--blame`).

## 🌐 Internationalisation (i18n)

GitPR détecte automatiquement la langue de votre système et affiche les messages dans votre langue maternelle. Le système i18n est inspiré du **helper `__()` de Laravel** :

* **Détection automatique :** Lors de la première exécution, GitPR détecte la langue du système d'exploitation et l'enregistre dans `~/.gitpr/.env` (`GITPR_LANG`).
* **Fichiers de traduction :** Les packs de langue sont téléchargés automatiquement depuis le dépôt officiel vers `~/.gitpr/langs/`.
* **5 langues :** Anglais, Portugais (Brésil), Portugais (Portugal), Espagnol et Français. Les packs sont versionnés (`__lang_version__`) et se mettent à jour automatiquement (OTA) lorsqu'une nouvelle version de traductions est publiée.
* **Fallback en anglais :** Si une traduction est manquante, le texte en anglais est affiché directement.
* **API développeur :** Utilisez `from src.i18n import __` et enveloppez toutes les chaînes d'interface avec `__("Votre texte ici")`.
* **Placeholders :** Prend en charge les paramètres nommés — `__("Téléchargement de {file}...", file="template.md")`.

Pour forcer une langue spécifique, définissez `GITPR_LANG=fr_fr` ou `GITPR_LANG=en` dans `~/.gitpr/.env`.

> 📖 **Guide complet du développeur :** [gitpr.natanfiuza.dev.br/docs/i18n_explanation](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=fr) — architecture, modèles d'utilisation, précautions contre les imports circulaires et comment ajouter de nouvelles langues.

## 🔄 Versionnement et Synchronisation Automatique des Scripts de Hooks

GitPR inclut un système automatique de versionnement pour les scripts de Git hooks (`pre-commit`, `prepare-commit-msg`, `pre-push`, `post-checkout`, `post-merge`). Chaque fois que vous exécutez `gitpr`, le système vérifie silencieusement si vos hooks installés correspondent à la dernière version et les met à jour automatiquement si nécessaire — tout en respectant votre préférence linguistique.

**Fonctionnement :**
1. Lit `SCRIPTS_VERSION` et `SCRIPTS_INSTALLED_LANG` depuis `~/.gitpr/.env`
2. Compare avec la dernière version (`__scripts_version__`) livrée avec votre version de GitPR, et avec la langue que vous avez demandée (`SCRIPTS_LANG`, vide = suit la langue de l'interface)
3. Si les versions ou la langue diffèrent → télécharge et met à jour les hooks automatiquement
4. Si tout correspond → ignore complètement (simple lecture du `.env`, zéro E/S réseau)

**Exemple :**
```bash
# Première exécution — aucun hook installé
$ gitpr --installhooks
📥 Téléchargement de pre-commit...
📥 Téléchargement de prepare-commit-msg...
✅ Scripts synchronisés avec succès !

# Exécutions suivantes — vérifications silencieuses
$ gitpr  # (aucune sortie = hooks à jour)
```

Le système prend en charge **5 langues** : Anglais (défaut), Portugais (Brésil), Portugais (Portugal), Français et Espagnol. Les scripts sont des thin shims — la logique réelle réside dans le CLI, donc même des hooks légèrement obsolètes continuent de fonctionner correctement.

📚 [Documentation Complète](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=fr)

## 🔌 Intégration MCP (Model Context Protocol)

GitPR peut s'exécuter en tant que **serveur MCP**, exposant ses capacités d'IA comme des outils que l'assistant IA de votre éditeur peut invoquer directement — sans avoir besoin du terminal. Cela permet un flux de travail totalement intégré où vous pouvez générer des messages de commit, réviser du code, exécuter des linters, tracer les origines du code et créer des issues sans quitter votre IDE.

### Éditeurs Compatibles

| Éditeur | Fichier de Configuration |
| ------- | ------------------------ |
| **VS Code** | `.vscode/mcp.json` |
| **Cursor** | `.cursor/mcp.json` |
| **Claude Code** | `.mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Zed** | `settings.json` |

### Configuration Rapide

Utilisez l'installateur intégré pour configurer votre éditeur automatiquement :

```bash
gitpr-mcp --install vscode    # Crée .vscode/mcp.json
gitpr-mcp --install cursor      # Crée .cursor/mcp.json
gitpr-mcp --install claude-code # Crée .mcp.json
gitpr-mcp --install claude      # Met à jour la config de Claude Desktop
gitpr-mcp --install zed         # Met à jour la config de Zed
gitpr-mcp --install auto      # Auto-détecter et installer pour tous
```

L'installateur crée le répertoire de config si nécessaire, fusionne avec toute
config existante (ne remplace jamais les autres serveurs) et peut être exécuté
plusieurs fois en toute sécurité.

> La configuration manuelle est également prise en charge — voir [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=fr)
> pour le format JSON de chaque éditeur.

Une fois configuré, utilisez le langage naturel dans le chat IA de votre éditeur :

   * *"Révise mes modifications actuelles"* → appelle `review_code`
   * *"Génère un message de commit"* → appelle `generate_commit_message`
   * *"Crée une description de PR"* → appelle `generate_pr_description`
   * *"Exécute le linter sur mon diff"* → appelle `run_linter`

### Outils MCP Disponibles

| Outil | Description |
| ----- | ----------- |
| `get_git_context` | Branche actuelle, nom du dépôt et URL du remote |
| `analyze_diff` | Diff git des modifications non commitées |
| `get_full_diff` | Diff complet par rapport à origin/main |
| `generate_commit_message` | Message Conventional Commits généré par IA |
| `review_code` | Code review IA des modifications locales |
| `full_review` | Code review IA de toutes les modifications depuis origin/main |
| `generate_pr_description` | Description complète de PR (titre + corps) |
| `run_linter` | Linter statique basé sur `.gitpr.linter.yml` |
| `analyze_blame` | Git blame + classification par IA |
| `generate_issue` | Issue structurée à partir du diff, de l'historique ou du blame |
| `list_unstaged_files` | Modifications non commitées catégorisées (nouveaux/modifiés/supprimés) |
| `analyze_unstaged_diff` | Diff unstaged uniquement (working tree vs index) |
| `list_fix_candidates` | Candidats de correction de la dernière revue : patch, classification, id (lecture seule) |
| `review_remote_pr` | Revue IA d'une pull request déjà ouverte sur la forge, récupérée par numéro (lecture seule) |
| `run_check` | Porte de qualité structurée pour CI/Éditeur renvoyant des constats normalisés et un statut |
| `publish_pull_request` | Publie ou met à jour une Pull Request sur la forge distante à partir d'un titre et d'un corps |
| `get_baseline_status` | Résumé de la baseline technique : comptages par statut, principales règles, dette supprimée et acceptée avec responsables et échéances, dette en retard et état du checksum (lecture seule) |
| `get_usage_metrics` | Registre local d'utilisation sur une fenêtre : exécutions, coût par modèle, modules touchés, fournisseurs et taux de qualité (lecture seule) |

### Invocation Directe par CLI

Tous les outils MCP de GitPR peuvent être invoqués directement depuis le terminal sans démarrer le serveur stdio :

```bash
# Lister tous les outils disponibles avec leurs signatures
gitpr-mcp --tool

# Invoquer un outil spécifique
gitpr-mcp --tool get_git_context
gitpr-mcp --tool review_code
gitpr-mcp --tool generate_commit_message --tool-args '{"diff_text":"..."}'
gitpr-mcp --tool analyze_blame --tool-args '{"file_path":"src/main.py","start_line":"270","end_line":"284"}'
```

Idéal pour les scripts, les pipelines CI/CD et les requêtes ponctuelles où vous n'avez pas besoin d'un serveur MCP persistant. La sortie JSON va vers stdout ; tous les messages de diagnostic vont vers stderr — sûr pour les pipes.

📖 **Documentation complète :** [gitpr.natanfiuza.dev.br/docs/mcp-integration](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=fr) — disponible en 5 langues (EN, PT-BR, PT-PT, ES, FR).

> 🧩 **Extension Officielle pour VS Code et Cursor** — Vous préférez des commandes natives dans l'éditeur, des boutons dans la barre Source Control et des diagnostics inline dans l'onglet `Problems` ? Installez l'extension thin-client dans [`extensions/vscode/`](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=fr), propulsée par `gitpr-mcp`.

> 💬 **MCP Prompts** — GitPR expose également 7 modèles de message prédéfinis (prompts) pour les flux courants comme « Réviser la PR », « Générer un Message de Commit » et « Créer une Issue depuis le Diff ». Consultez le [guide MCP Prompts](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=fr) pour la liste complète.

## 🎯 Smart Excludes (Optimisation des Tokens)

GitPR supprime automatiquement les fichiers non-code de votre `git diff` avant de les envoyer à l'IA — réduisant la consommation de tokens et les coûts d'API sans aucune configuration requise.

**Deux couches d'exclusions :**
- **Lockfiles et fichiers générés :** `package-lock.json`, `*.min.js`, `*.map`, `*.pyc`, `*.svg` et plus de 30 autres motifs définis dans [`gitpr.smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.smart-excludes.json)
- **Documentation en prose :** `*.md`, `*.txt`, `*.rst`, `*.adoc`, `*.tex` et plus de 20 autres extensions définis dans [`gitpr.docs-smart-excludes.json`](https://github.com/gitpr-cli/gitpr.git/blob/main/templates/gitpr.docs-smart-excludes.json)

**Suivi de la documentation :** Même si le contenu de la documentation est exclu du diff, GitPR indique toujours à l'IA _quels_ fichiers de documentation ont été modifiés en injectant leurs chemins comme métadonnées dans les instructions système. L'IA dispose ainsi du contexte complet sur les mises à jour de documentation sans consommer de tokens sur leur prose.

**Avantages :**
- ✅ Jusqu'à **98 % de réduction de tokens** sur les branches riches en documentation
- ✅ **Réponses plus rapides de l'IA** — moins de texte à traiter par appel API
- ✅ **Analyse de meilleure qualité** — l'IA se concentre sur le code, pas sur le balisage
- ✅ **Zéro configuration** — fonctionne automatiquement à chaque exécution, géré à distance

**Configuration locale du projet :** Chaque projet peut définir des exclusions supplémentaires dans `.gitpr/conf/gitpr.smart-excludes.json`. Le fichier est créé automatiquement à la première exécution et fusionné avec la liste globale à l'exécution :

```json
{
  "_comment": "Exclusions spécifiques au projet.",
  "excludes": [
    "dist/",
    "*.pyc",
    "build/",
    "node_modules/"
  ]
}
```

Ajoutez des artefacts de build spécifiques à un framework, des dossiers générés ou tout motif qui ne s'applique qu'à ce projet. Le fichier peut être versionné — votre équipe reçoit les mêmes exclusions.

> 📖 **Documentation complète :** [gitpr.natanfiuza.dev.br/docs/smart-excludes](https://gitpr.natanfiuza.dev.br/docs/smart-excludes?lang=fr) — disponible en 5 langues (EN, PT-BR, PT-PT, FR, ES).

## 📁 Structure des Répertoires de Sortie

Par défaut, GitPR enregistre tous les fichiers générés dans le répertoire `.gitpr/reports/`, organisés par type d'artefact :

| Artefact | Emplacement par défaut |
| ------- | ----------------------- |
| Description de PR | `.gitpr/reports/pr_desc/` |
| Code Review | `.gitpr/reports/review/` |
| Full Review | `.gitpr/reports/full_review/` |
| File Review | `.gitpr/reports/file_review/` |
| Rapport de Blame | `.gitpr/reports/blame/` |
| Brouillon d'Issue | `.gitpr/reports/issue/` |
| Rapport du Linter | `.gitpr/reports/linter/` |

Les répertoires sont créés automatiquement lors de la première utilisation. **Rétrocompatible :** si votre `.env` contient déjà des chemins personnalisés avec des séparateurs de répertoires (ex. : `OUTPUT_FILE_NAME=/home/user/prs/my_pr.md`), ils sont respectés tels quels — GitPR ne redirige que les noms de fichiers simples vers `.gitpr/reports/`.

## 📚 Documentation Technique et Guides Avancés

Pour garder ce README concis, nous détaillons les implémentations les plus avancées axées sur le **DevOps** et l'**Intégration Continue** dans des documents séparés.

Si vous souhaitez implémenter GitPR comme une barrière de qualité automatisée dans votre équipe, consultez les guides ci-dessous.

> 🌐 Chaque guide est disponible en **5 langues** — ajoutez `.pt_br`, `.pt_pt`, `.fr_fr` ou `.es_es` avant l'extension `.md` pour les versions traduites (ex. : `docs/understanding_chat_functionality.fr_fr.md`). L'anglais est la langue par défaut sans suffixe.

### Chat et Fonctionnalités Interactives

* [**🧠 Chat Interactif (Pair Programming)**](https://gitpr.natanfiuza.dev.br/docs/understanding_chat_functionality?lang=fr) — Comment utiliser le chat IA avec mémoire, commandes slash, auto-patch et exportation de session.

### DevOps & CI/CD

* [**Git Hooks Locaux (Shift-Left)**](https://gitpr.natanfiuza.dev.br/docs/git-hooks-locais?lang=fr) — Comment utiliser `gitpr --installhooks` pour créer des barrières de qualité sur la machine du développeur et utiliser l'IA pour générer automatiquement des messages de commit.
* [**Versionnement et Synchronisation des Scripts de Hooks**](https://gitpr.natanfiuza.dev.br/docs/hooks-versioning?lang=fr) — Comment le système de versionnement automatique et de synchronisation avec support i18n maintient vos Git hooks à jour.
* [**Linter Statique Personnalisable**](https://gitpr.natanfiuza.dev.br/docs/linter-regras-customizadas?lang=fr) — Comment créer des règles de validation dans `.gitpr.linter.yml`, intégrer des linters externes (ESLint, PHPCS, Stylelint) et générer des rapports Markdown pour le CI/CD et les hooks de pre-commit.
* [**Guide Pratique des Expressions Régulières**](https://gitpr.natanfiuza.dev.br/docs/guia-regex-gitpr?lang=fr) — Comment écrire des règles regex performantes dans `.gitpr.linter.yml` en évitant le *catastrophic backtracking*.
* [**Intégration CI/CD (GitHub Actions)**](https://gitpr.natanfiuza.dev.br/docs/github-ci-linter?lang=fr) — Comment exécuter GitPR dans le pipeline pour bloquer le "Merge" des PR avec des violations.
* [**Détection de Secrets Intégrée**](https://gitpr.natanfiuza.dev.br/docs/secret-scanning?lang=fr) — Les sept règles regex intégrées livrées avec le linter (clés AWS, GitHub, Slack et Google, clés privées, URL de base de données et identifiants génériques), comment le ruleset est empilé et comment le désactiver avec `GITPR_LINTER_SECURITY`.
* [**Bridges SAST (Semgrep, Gitleaks, Bandit)**](https://gitpr.natanfiuza.dev.br/docs/sast-bridges?lang=fr) — Comment les bridges opt-in lancent des outils de sécurité externes sur les fichiers modifiés, normalisent leurs findings et fusionnent les secrets confirmés avec le ruleset regex.
* [**Tests et CI**](https://gitpr.natanfiuza.dev.br/docs/testing-and-ci?lang=fr) — Comment lancer la suite pytest, les pins d'environnement et les gardes réseau de `tests/conftest.py`, et ce que vérifie chaque workflow GitHub Actions.

### Fonctionnalités Principales

* [**Visite Guidée (gitpr demo)**](https://gitpr.natanfiuza.dev.br/docs/demo?lang=fr) — Comment le sous-commande `gitpr demo` parcourt le message de commit, la revue de code et la description de la pull request sur un exemple enregistré, sans clé d'API, sans dépôt et sans réseau.
* [**Badge de Pull Request**](https://gitpr.natanfiuza.dev.br/docs/badge?lang=fr) — Ce que dit le badge que GitPR attache aux pull requests publiées, où il est attaché, quand il est omis et comment imprimer le statique pour votre propre README.
* [**Spinner Animé**](https://gitpr.natanfiuza.dev.br/docs/animated-spinner?lang=fr) — Comment le spinner en braille et ses mots de réflexion sont chargés, affichés pendant les appels IA et maintenus en synchronisation par OTA.
* [**Smart Cache (MD5)**](https://gitpr.natanfiuza.dev.br/docs/smart-cache?lang=fr) — Comment les réponses de l'IA sont mises en cache localement par prompt, source du diff et portée de policy pour que les réexécutions ne dépensent pas deux fois les tokens.
* [**Pull Request (Mode par Défaut)**](https://gitpr.natanfiuza.dev.br/docs/pr-descricao-padrao?lang=fr) — Flux complet pour générer des descriptions de PR sans flags.
* [**Éditeur de Pull Request (TUI)**](https://gitpr.natanfiuza.dev.br/docs/pull-request-publication?lang=fr) — Comment réviser et publier des Pull Requests directement sur GitHub depuis le terminal.
* [**Code Review avec IA**](https://gitpr.natanfiuza.dev.br/docs/code-review-ia?lang=fr) — Guide des modes de review (`--review`, `--fullreview`), d'audit de fichiers (`--input`) et de revue de pull request distante (`gitpr review-pr`).
* [**Revue de Pull Request Distante (gitpr review-pr)**](https://gitpr.natanfiuza.dev.br/docs/review-pr?lang=fr) — Comment la sous-commande `gitpr review-pr` examine une pull request déjà ouverte sur la forge, en récupérant son diff depuis l'API sans extraire sa branche.
* [**Messages de Commit avec IA**](https://gitpr.natanfiuza.dev.br/docs/commit-message-ia?lang=fr) — Comment générer des messages au standard Conventional Commits et les intégrer avec Git Hooks.
* [**Génération d'Issues et Interface TUI**](https://gitpr.natanfiuza.dev.br/docs/issue-tui-help?lang=fr) — Comment utiliser l'interface graphique de terminal (TUI) et les 3 moteurs de contexte pour gérer des Issues structurées.
* [**Options de Génération d'Issues (gitpr -is)**](https://gitpr.natanfiuza.dev.br/docs/gitpr-issue-option?lang=fr) — Comment le moteur de contexte triple (`gitpr -is`, `-is -ht`, `-is -b`) génère des issues standardisées au format Quoi/Pourquoi/Où/Comment.
* [**Fermeture Automatique de l'Issue (--close-issue)**](https://gitpr.natanfiuza.dev.br/docs/issue-autoclose?lang=fr) — Comment l'issue créée par `gitpr -is` est enregistrée dans `.gitpr/conf/github.yml`, l'ordre des portes qui décide quand la prochaine Pull Request propose `close #N`, pourquoi l'enregistrement survit à une publication échouée et comment la ligne est empêchée d'être dupliquée.
* [**Issues à partir de Pull Requests (gitpr -is --pr)**](https://gitpr.natanfiuza.dev.br/docs/issue-by-pr?lang=fr) — Comment générer des issues rétroactives à partir d'une pull request existante par numéro ou via le sélecteur TUI interactif sans écrire dans le registre local de fermeture automatique.
* [**Sous-issues GitHub Natives (gitpr -is --parent)**](https://gitpr.natanfiuza.dev.br/docs/sub-issues?lang=fr) — Comment lier les issues créées comme sous-issues GitHub natives et les retirer des tableaux GitHub Projects v2.
* [**Transfert d'Issue entre Dépôts**](https://gitpr.natanfiuza.dev.br/docs/issue-transfer?lang=fr) — Comment `gitpr -is` propose de transférer une issue nouvellement créée vers un autre dépôt de la même forge, comment la fonctionnalité s'active par dépôt, quels fournisseurs prennent en charge le transfert natif et comment la fermeture automatique suit l'issue transférée.
* [**Archéologue de Code (Git Blame)**](https://gitpr.natanfiuza.dev.br/docs/blame-arqueologo?lang=fr) — Comment tracer l'origine des règles métier avec `git blame` et l'IA.
* [**Système de Skills et Templates**](https://gitpr.natanfiuza.dev.br/docs/skill-template?lang=fr) — Comment personnaliser le comportement de l'IA avec les fichiers `.gitpr.*.md`.
* [**Notes de version et changelog (gitpr release)**](https://gitpr.natanfiuza.dev.br/docs/release-notes?lang=fr) — Comment le sous-commande `gitpr release` génère le changelog / les notes de version d'un dépôt, suggère la prochaine version sémantique et publie les releases sur la forge.
* [**Commande Fix (gitpr fix)**](https://gitpr.natanfiuza.dev.br/docs/fix-command?lang=fr) — Comment la sous-commande `gitpr fix` transforme les constats de la dernière revue en patches que vous lisez avant qu'ils ne touchent votre arbre, classe chacun par sécurité et annule un patch appliqué à la demande.
* [**Mode Mentor Junior (gitpr mentor)**](https://gitpr.natanfiuza.dev.br/docs/mentor-mode?lang=fr) — Explications pédagogiques additives et optionnelles (`--mentor` ou `gitpr mentor`) avec analogies et concepts clés d'ingénierie.
* [**Commande Split (gitpr split)**](https://gitpr.natanfiuza.dev.br/docs/split-command?lang=fr) — Comment la sous-commande `gitpr split` lit un arbre de travail comportant plusieurs préoccupations, regroupe les hunks par intention avec l'IA et les transforme en commits atomiques ordonnés, sans jamais écrire dans vos fichiers.
* [**Évaluation locale des risques (gitpr risk)**](https://gitpr.natanfiuza.dev.br/docs/risk-scoring?lang=fr) — Comment la commande `gitpr risk` évalue les risques de régression, décompose les signaux (formule 50/30/20) et met en évidence les zones à haut risque dans les revues hors-ligne.
* [**Policy Packs (gitpr policy)**](https://gitpr.natanfiuza.dev.br/docs/policy-packs?lang=fr) — Comment un dépôt adopte un Policy Pack versionnable qui transporte ensemble skills, règles de linter, overrides de sévérité, chemins critiques et poids de risque, l'échelle de précédence qui combine les packs, le lockfile que l'équipe commite et les trois échecs qui abandonnent au lieu de dégrader en silence.
* [**Baseline et Suppressions Auditables (gitpr baseline)**](https://gitpr.natanfiuza.dev.br/docs/baseline-suppressions?lang=fr) — Comment un dépôt legacy enregistre les constats qu'il a déjà, comment chaque exécution les classe en `new`, `existing`, `resolved`, `ignored` ou `accepted_debt`, pourquoi seul `new` bloque, ce que le fingerprint hache et ce qu'il laisse volontairement de côté, les quatre portées d'une suppression, le checksum qui attrape une modification manuelle et le bloc `baseline:` qu'un Policy Pack peut porter.
* [**Comportement avec les Fichiers Untracked**](https://gitpr.natanfiuza.dev.br/docs/untracked-files?lang=fr) — Pourquoi GitPR ignore par défaut les fichiers non suivis pour des raisons de sécurité, d'économie de tokens et d'alignement avec le cycle de vie Git.

### Configuration et Infrastructure

* [**Extension pour Éditeurs (VS Code et Cursor)**](https://gitpr.natanfiuza.dev.br/docs/editor-extension?lang=fr) — Extension VSIX thin-client pilotant `gitpr-mcp` via stdio pour la génération de commits dans Source Control, les code reviews en Markdown, la publication de PR en deux étapes et les diagnostics inline dans l'onglet `Problems`.
* [**Guide de Publication sur le Marketplace**](https://gitpr.natanfiuza.dev.br/docs/marketplace-publishing-guide?lang=fr) — Automatisation de release étape par étape pour publier l'extension d'éditeur GitPR sur Visual Studio Marketplace et Open VSX Registry.
* [**Écran de Configuration Interactif (gitpr config)**](https://gitpr.natanfiuza.dev.br/docs/config-tui?lang=fr) — Interface de terminal master-detail pour inspecter, modifier et valider les paramètres dans `~/.gitpr/.env`.
* [**Intégration Multi-Forge SCM**](https://gitpr.natanfiuza.dev.br/docs/scm-multiforge?lang=fr) — Couche unifiée de fournisseurs SCM pour GitHub, GitLab, Bitbucket Cloud et Azure DevOps avec assistant `--init`.
* [**Réviseurs Suggérés**](https://gitpr.natanfiuza.dev.br/docs/suggested-reviewers?lang=fr) — Suggestion automatique de réviseurs via `git blame` des lignes modifiées mappées aux identifiants de la forge.
* [**Télémétrie d'Utilisation et Journal d'Audit**](https://gitpr.natanfiuza.dev.br/docs/usage-log?lang=fr) — Journalisation locale des invocations et historique d'audit pour suivre les exécutions de la CLI.
* [**Assistant d'Installation**](https://gitpr.natanfiuza.dev.br/docs/install-wizard?lang=fr) — Configuration guidée étape par étape pour installer GitPR dans un nouveau projet.
* [**Fournisseurs d'IA**](https://gitpr.natanfiuza.dev.br/docs/providers-ia?lang=fr) — Configuration et sélection entre Google Gemini, DeepSeek et Ollama.
* [**Auto-Updater**](https://gitpr.natanfiuza.dev.br/docs/auto-update?lang=fr) — Comment fonctionnent la mise à jour automatique et le blocage obligatoire de mise à jour de GitPR.
* [**Marqueurs de Version (Ressources OTA)**](https://gitpr.natanfiuza.dev.br/docs/version-markers?lang=fr) — Comment les marqueurs de version dans `~/.gitpr/.env` suivent et actualisent les traductions OTA, mots du spinner, smart excludes, presets du linter et scripts de hooks.
* [**Optimisation des Tokens dans les Fichiers de Contexte**](https://gitpr.natanfiuza.dev.br/docs/otimizacao-de-tokens?lang=fr) — Normes pour maintenir les instructions `.gitpr.*.md` sous les 150 tokens afin de réduire la latence et les hallucinations.
* [**Architecture**](https://gitpr.natanfiuza.dev.br/docs/ARCHITECTURE?lang=fr) — Architecture du projet, patrons de conception et aperçu de la stack technique.
* [**Token GitHub (PAT) — Intégration et Sécurité**](https://gitpr.natanfiuza.dev.br/docs/github-pat-integration?lang=fr) — Comprenez comment GitPR crée des issues directement dans le dépôt avec authentification.
* [**Internationalisation (i18n)**](https://gitpr.natanfiuza.dev.br/docs/i18n_explanation?lang=fr) — Architecture, modèles d'utilisation et comment ajouter de nouvelles langues.
* [**Intégration MCP**](https://gitpr.natanfiuza.dev.br/docs/mcp-integration?lang=fr) — Connectez GitPR à VS Code, Cursor et Claude Desktop via le Model Context Protocol.
* [**MCP Prompts**](https://gitpr.natanfiuza.dev.br/docs/mcp-prompts?lang=fr) — Modèles de message prédéfinis (7 prompts, 35 variantes linguistiques) pour les flux courants dans le chat IA de votre éditeur.
* [**MCP Tool Annotations**](https://gitpr.natanfiuza.dev.br/docs/mcp-annotations?lang=fr) — Conseils d'intégration avec les IDEs (`readOnlyHint`, `destructiveHint`) pour un comportement UI plus intelligent et une exécution sécurisée des outils.
* [**Métriques et Télémétrie**](https://gitpr.natanfiuza.dev.br/docs/metricas-telemetria?lang=fr) — Analytics local hors ligne pour les métriques d'utilisation d'équipe, rapports CSV exportables et tableau de bord TUI interactif.

## ⚡ Système de Cache Local (Économie de Quota)

GitPR dispose d'un moteur de cache intelligent basé sur **MD5**. Chaque fois que vous exécutez une commande (`--review`, `--commit`, etc.), l'outil génère un hash exact de votre code actuel (diff) et des instructions.
Si vous exécutez à nouveau la même commande sans modifier le code, GitPR intercepte la requête et renvoie le résultat instantanément (en millisecondes) depuis le dossier `~/.gitpr/cache/prompts/`, vous faisant gagner du temps et économisant vos quotas d'API Gemini !

## 🔄 Auto-Updater (Mise à Jour Over-The-Air)

Ne vous souciez plus jamais de télécharger manuellement les nouvelles versions. GitPR dispose d'un Gardien de Connexion et d'un outil de mise à jour intégré :
* Il vérifie la disponibilité du réseau avant de démarrer pour ne pas bloquer votre flux de travail hors ligne.
* À chaque exécution, il vérifie sur PyPI si une version plus récente a été publiée (mise en cache de 24 heures).
* Lorsqu'une version plus récente existe, il **bloque l'exécution** et demande d'exécuter `pip install --upgrade gitpr-cli`.
* Vous pouvez forcer la vérification à tout moment avec `gitpr --update` ou `gitpr -u` — il affiche la commande de mise à jour sans rien installer.
* Les scripts, les Git hooks, le serveur MCP et l'aide contextuelle ne sont jamais bloqués.

## Publication sur PyPI

```bash
pipenv run python -m build
pipenv run twine upload dist/*
```
## **🤝 Comment Contribuer**

Les contributions sont les bienvenues ! Pour contribuer :

1. Faites un fork du projet.
2. Créez une branche pour votre *feature* (git checkout -b feature/NouvelleFonctionnalite).
3. Faites commit de vos modifications (git commit -m 'feat: ajoute nouvelle fonctionnalité'). Astuce : Utilisez GitPR lui-même pour générer ce message ! 😄
4. Faites push vers la branche (git push origin feature/NouvelleFonctionnalite).
5. Ouvrez un Pull Request.

## **✨ Remerciements et Paternité**

Projet conçu et développé par :

**Natan Fiuza** - [contato@natanfiuza.dev.br](mailto:contato@natanfiuza.dev.br)

## **📄 Licence**

Ce projet est sous licence **GNU Lesser General Public License v2.1 (LGPL-2.1)**. Consultez le fichier LICENSE pour plus de détails.
