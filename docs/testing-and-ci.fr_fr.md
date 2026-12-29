# 🧪 Tests et CI

GitPR inclut une suite pytest simple dans `tests/` et quatre workflows GitHub Actions dans `.github/workflows/`. La suite est hermétique par conception : `tests/conftest.py` fixe l'environnement avant l'import de tout module du projet, des fixtures autouse protègent le vrai profil du développeur, et les zones les plus réseau ajoutent leurs propres gardes de socket. Cette page couvre comment lancer la suite, ce que font les pins et les fixtures, et ce que vérifie chaque workflow.

---

## 1. Lancer la Suite Localement

- **Commande :** `python -m pytest tests/ -q` — la commande exacte que lancent les workflows ; installez d'abord le paquet avec `pip install -e . && pip install pytest`. `CLAUDE.md` et `tests/README.md` listent aussi `pipenv run pytest -v` et montrent comment lancer un seul fichier, une classe ou un test.
- **Profil neuf :** la suite demo (`tests/demo/test_demo_isolation.py`) vérifie que `~/.gitpr` existe, donc une machine neuve a besoin de `mkdir -p ~/.gitpr && touch ~/.gitpr/.env` — la même étape que les deux workflows exécutent avant pytest.
- **Aucun code de setup :** une exécution normale n'a besoin d'aucune modification ; les pins ci-dessous vivent dans `tests/conftest.py` et s'appliquent à l'import, avant le chargement de tout module du projet.

---

## 2. Les Pins d'Environnement (`tests/conftest.py`)

Le conftest racine définit l'environnement à l'import. Chaque `load_dotenv()` du code s'exécute avec `override=False`, donc une variable déjà présente dans l'environnement n'est jamais écrasée par le vrai profil du développeur — c'est ce qui fait tenir ces pins pendant toute l'exécution.

- `GITPR_SHOW_LOGS=false` — évite que la suite ensevelisse le vrai historique `~/.gitpr/logs` sous des centaines d'invocations de test.
- `GITPR_SKIP_UPDATE_CHECK=true` — coupe la porte de mise à jour obligatoire ; les suites CLI sont des classes `unittest.TestCase` que les fixtures autouse n'atteignent jamais, donc une variable d'environnement est le seul crochet qui les couvre (`tests/test_updater.py` l'efface pour exercer la porte elle-même).
- `GITPR_SKIP_PROJECT_CONFIG_SEED=true` — empêche `cli()` de semer `.gitpr/conf/gitpr.config.yml` dans le checkout pendant les tests `CliRunner`.
- `GITPR_LANG=en_us` — fixe la langue en anglais, car l'anglais n'a besoin d'aucun fichier de traduction et les assertions nomment les clés anglaises ; cela court-circuite aussi `get_translations()` avant le téléchargement OTA et son `set_key(LANG_VERSION)`.
- `LANG_VERSION=__lang_version__` — défini après l'import de `src.i18n` pour que le marqueur soit déjà à la version du code ; `get_translations()` saute alors le téléchargement pour chaque langue vers laquelle un test bascule.
- `GITPR_ISSUE_AUTOCLOSE=true` — défini après le même import pour que l'écran de configuration ne le signale pas comme « défini dans le shell » ; il garde les tests du flux PR sur le chemin d'autoclose quel que soit le profil du développeur.

---

## 3. Fixtures Autouse et Gardes Réseau

- **`english_interface`** (autouse) — réinitialise `GITPR_LANG`, `i18n.CURRENT_LANG` et `i18n.TRANSLATIONS` autour de chaque test, car l'écran de configuration et le chemin des outils MCP réappliquent la langue du profil en cours d'exécution et ne restaurent jamais la valeur précédente.
- **`no_hook_script_sync`** (autouse) — remplace `src.main.check_and_update_hooks_scripts` par un no-op quand `src.main` est déjà importé, si bien qu'un test CLI ne télécharge jamais de scripts de hook dans `.git/hooks` et ne relit pas le vrai profil avec `override=True` ; importer `src.main` ici tirerait la pile IA dans des exécutions sans rapport, donc l'attribut n'est remplacé que si le module est déjà chargé.
- **Les gardes réseau vivent par zone :** `tests/demo/conftest.py`, `tests/integration/conftest.py`, `tests/split/conftest.py` et `tests/badge/conftest.py` portent chacun une fixture autouse `no_network` qui bloque `socket.socket.connect`, `connect_ex`, `socket.create_connection` et les clients HTTP, loopback excepté ; `tests/demo/conftest.py` définit aussi `no_api_keys`, et `tests/badge/conftest.py` une fixture `no_linter_metrics` qui tient la télémétrie du linter hors du vrai profil. Le conftest racine n'a pas de garde réseau à lui.

---

## 4. Les Workflows

| Workflow | Fichier | Déclencheur | Ce qu'il fait |
| :--- | :--- | :--- | :--- |
| Tests | `tests.yml` | push sur `main`/`develop_natan` ; PR vers `main`/`master` | `ubuntu-latest`, matrice Python 3.10 et 3.13 avec `fail-fast: false` : installe le paquet en mode éditable plus pytest, crée `~/.gitpr/.env`, lance `python -m pytest tests/ -q` |
| Release | `release.yml` | tag `v*`, PR modifiant le workflow, `workflow_dispatch` | jobs `test` → `build` → `publish-pypi` → `github-release` |
| Editor Extension | `extension.yml` | PR modifiant `extensions/**` ou le workflow, tag `ext-v*`, `workflow_dispatch` | Python 3.11 + Node 20 : installe le paquet en mode éditable, lance `npm install`, `npm test` et `npm run package`, téléverse le VSIX |
| GitPR Review | `pr-review.yml` | PR vers `main`/`master` | fait le checkout avec `fetch-depth: 0` et lance `natanfiuza/gitpr@main` avec le provider `deepseek` |

- **Portes de release :** `release.yml` lance la suite sur Python 3.11 et fait échouer `build` quand un tag `v*` diffère de `v{__version__}` ; il lance ensuite `python -m build` et `twine check --strict dist/*`, publie avec `pypa/gh-action-pypi-publish@release/v1` (OIDC `id-token: write`, environment `pypi`) et crée la release GitHub avec `softprops/action-gh-release@v2`.
- **Portes de l'extension :** `extension.yml` échoue quand un tag `ext-v*` diffère de `ext-v{package.json version}` ; l'étape marketplace publie sur VS Code et Open VSX indépendamment, en sautant celui qui manque de `VSCE_PAT`/`OVSX_PAT`, et l'entrée manuelle `dry_run` saute la publication.
- **Revue sur le forge :** `pr-review.yml` délègue la revue du PR à l'action GitPR publiée elle-même, avec la clé lue depuis le secret `DEEPSEEK_API_KEY`.

---

## 5. La Forme de la Suite

- **Organisation :** `tests/` contient les tests CLI et de fonctionnalités (`test_*.py`) et reflète l'arbre source en paquets — `tests/unit/`, `tests/domain/`, `tests/infrastructure/`, `tests/application/`, `tests/review/`, `tests/scm/`, `tests/fix/`, `tests/split/`, `tests/badge/`, `tests/demo/`, `tests/integration/` et `tests/issue_autoclose/` ; `tests/README.md` décrit comment lancer la suite et comment ajouter un test.
- **Gardes structurelles :** `tests/unit/test_docs_translation_parity.py` vérifie que chaque sujet de doc de premier niveau a ses quatre traductions avec la même signature structurelle (avec une liste d'exceptions explicite qui doit continuer à diverger), `TestDocsRelativeLinks` dans `tests/test_doc_links.py` vérifie que chaque lien relatif de `docs/*.md` se résout, `TestDisplayedTextUsesI18n` dans `tests/test_i18n.py` vérifie que le texte affiché passe par `__()`, et `tests/unit/test_version_consistency.py` vérifie que les chaînes de version concordent.
- **Suite de l'extension :** l'extension VS Code/Cursor garde ses propres tests Mocha dans `extensions/vscode/src/test/mcp_client.test.ts` — compilés par `npm run compile` et exécutés par `npm test` (`tsc && mocha ./out/test/**/*.test.js`) ; `npm run package` construit le VSIX avec `vsce package --no-dependencies`.

---

## 6. Documentation Connexe

- [check-ci.fr_fr.md](check-ci.fr_fr.md) — le kit CI pour lancer le linter de GitPR dans vos propres pipelines.
- [github-ci-linter.fr_fr.md](github-ci-linter.fr_fr.md) — l'intégration du linter avec GitHub Actions.
- [editor-extension.fr_fr.md](editor-extension.fr_fr.md) — l'extension VS Code/Cursor livrée par `extension.yml`.
- [secret-scanning.fr_fr.md](secret-scanning.fr_fr.md) — le ruleset que la suite désactive avec `GITPR_LINTER_SECURITY=false`.
- [ARCHITECTURE.fr_fr.md](ARCHITECTURE.fr_fr.md) — carte des modules et vue d'ensemble de la conception.
