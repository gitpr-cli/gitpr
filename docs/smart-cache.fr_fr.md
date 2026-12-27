# ⚡ Cache Intelligent (MD5)

GitPR met en cache local chaque réponse de l'IA afin que répéter la même commande sur le même code ne coûte rien : la réponse en cache vient directement du disque et le fournisseur d'IA n'est jamais appelé. Le moteur vit dans `src/cache.py` ; l'orchestration qui construit la clé et écrit l'enregistrement vit dans `generate_pr_content()`, dans `src/core.py`.

---

## 1. Où Vit le Cache

```text
~/.gitpr/cache/prompts/
├── pr_desc/<md5>.json
├── commit/<md5>.json
├── review/<md5>.json
└── misc/<md5>.json
```

- **Répertoire de base :** `get_cache_base_dir()` renvoie `~/.gitpr/cache/prompts`.
- **Un JSON par réponse :** le nom du fichier est le MD5 de la clé (`generate_md5(text)`), dans le dossier de l'action.
- **Échecs silencieux :** un fichier non inscriptible ne fait jamais planter l'outil — l'écriture est best effort.

---

## 2. Dossiers par Action

`generate_pr_content()` associe l'action à un dossier avant de lire ou d'écrire :

| Action | Dossier |
| :--- | :--- |
| `pr` | `pr_desc` |
| `commit` | `commit` |
| `review`, `fullreview` | `review` |
| `filereview` | `review` |
| toute autre | `misc` |

---

## 3. La Clé du Cache

La clé est la chaîne `prompt + cache_scope + policy_scope` — `core.py` calcule `cache_key_scope = cache_scope + get_active_policy().cache_scope()` et hache `prompt + cache_key_scope`.

- **Prompt :** l'instruction localisée produite avec `__()` plus le diff analysé.
- **Portée de la source du diff :** `DiffSource.cache_scope` dans `src/review/diff_source.py` — vide pour un diff local et `::diff-source::pr-<number>` pour une pull request distante (`src/review/remote_pr.py`).
- **Portée de la policy :** `EffectivePolicy.cache_scope()` dans `src/domain/policy/policy_types.py` — vide sans pack et `::policy::<name>@<version>::<checksum>` quand un Policy Pack est actif.
- **Ce qui reste dehors :** l'instruction système (`instrucao_sistema`) est un argument séparé et n'atteint jamais le MD5 — c'est pourquoi le pack actif contribue par son propre `policy_scope`.

---

## 4. Cache Hit et `--pre-save`

Un hit est résolu par `get_cached_response(action_folder, prompt + cache_key_scope)` :

- `core.py` imprime la ligne localisée "⚡ Response retrieved from local cache.", enregistre une métrique avec `cache_hit=True` et renvoie immédiatement la réponse stockée — **avant** d'atteindre `call_ai_model()`.
- Le dump de payload de `--pre-save` vit dans la couche des fournisseurs (`src/ai_providers.py`, sous `PRE_SAVE_ENABLED`), donc un cache hit n'écrit jamais de fichier pre-save : le fournisseur ne s'exécute jamais.
- En cas de miss, le fournisseur est appelé et `save_cached_response()` écrit l'enregistrement ; le diff révisé est stocké quand l'appelant le demande.

---

## 5. Contenu de l'Enregistrement

| Champ | Signification |
| :--- | :--- |
| `md5` | Hachage de la clé, aussi le nom du fichier |
| `repo` | `owner/repo` du dépôt |
| `branch` | Branche courante au moment de l'enregistrement |
| `author_name` | `user.name` de Git |
| `author_email` | `user.email` de Git |
| `datetime` | Heure locale `YYYY-MM-DD HH:MM:SS` |
| `action_type` | `pr`, `commit`, `review`, `fullreview`, `filereview`, … |
| `prompt` | Le texte complet haché (prompt + portées) |
| `response` | La réponse de l'IA déjà interprétée |
| `meta_raw` | Payload brut du fournisseur, quand il est fourni |
| `diff` | Diff révisé, quand il est fourni (`reviewed_diff`) |

---

## 6. Lire le Cache

- `resolve_last_review(repo_name, branch_name)` — l'enregistrement le plus récent de `review/` pour ce dépôt et cette branche dont l'`action_type` est `review` ou `fullreview` et dont la réponse porte un texte de revue ; c'est le point d'entrée de `gitpr fix` et de `gitpr mentor`.
- `get_cached_pr_descriptions(repo_name, branch_name)` — tous les enregistrements `pr_desc` du dépôt **et** de la branche, triés chronologiquement et concaténés comme historique.
- `scan_cache_files_for_dashboard()` dans `src/metrics.py` — lit les fichiers de cache pour alimenter le dashboard des métriques.

---

## 7. Documentation Connexe

- [ARCHITECTURE.fr_fr.md](ARCHITECTURE.fr_fr.md) — carte des modules et vue d'ensemble de la conception.
- [code-review-ia.fr_fr.md](code-review-ia.fr_fr.md) — les flux de revue qui lisent et écrivent le cache.
- [fix-command.fr_fr.md](fix-command.fr_fr.md) — comment la dernière revue en cache alimente des patches revus.
- [metricas-telemetria.fr_fr.md](metricas-telemetria.fr_fr.md) — backfill du cache dans le ledger d'usage et dans le dashboard.
