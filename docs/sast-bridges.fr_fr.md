# 🛡️ Bridges SAST — Semgrep, Gitleaks et Bandit

GitPR peut appeler trois outils de sécurité externes comme bridges SAST : Semgrep (analyse statique multilingue), Gitleaks (détection de secrets) et Bandit (sécurité Python). Ils sont opt-in — aucun ne s'exécute avant d'être activé dans la configuration — et chacun lance le binaire déjà installé sur la machine, trouvé dans le `PATH`. Les bridges vivent dans `src/infrastructure/linter/external/` au-dessus de la classe de base `ExternalLinterBridge`. Les findings reviennent sous forme d'enregistrements `NormalizedFinding` et sont fusionnés avec les alertes regex du moteur de linter après déduplication.

---

## 1. La Classe de Base des Bridges

- **Contrat de résultat :** `ExternalLinterResult` porte `tool_name`, `available`, `findings` (une liste de `NormalizedFinding`), `raw_output`, `exit_code` et `warnings`.
- **Découverte sans exécution :** `is_available()` et `resolve_binary_path()` passent tous deux par `shutil.which(binary_name)` — la sonde n'exécute jamais l'outil.
- **Exécution durcie :** `_execute_subprocess(argv, cwd=None, timeout=60)` lance une liste d'arguments avec `shell=False`, `stdin=subprocess.DEVNULL`, `capture_output=True`, `text=True`, `encoding="utf-8"`, `errors="replace"` et un `timeout` strict ; il renvoie `(stdout, stderr, returncode, error)` et transforme un timeout ou un binaire manquant en chaîne `error` plutôt qu'en exception.
- **Deux méthodes par bridge :** chaque bridge concrète implémente `run(target_files, repo_path=".", diff_only=True, timeout=60)` et `parse_output(raw_output, repo_path=".")` ; `parse_output` avale `json.JSONDecodeError` et renvoie les findings déjà interprétés.

---

## 2. Les Trois Bridges

| Bridge | Binaire | Timeout par défaut | Fichiers cibles | Source / catégorie |
| :--- | :--- | :--- | :--- | :--- |
| `SemgrepBridge` | `semgrep` | 60 s | fichiers existants dans `target_files` | `semgrep` / `security/sast` |
| `GitleaksBridge` | `gitleaks` | 30 s | un fichier par invocation | `gitleaks` / `security/secret` |
| `BanditBridge` | `bandit` | 45 s | uniquement les fichiers `.py` existants | `bandit` / `security/python` |

- **Semgrep :** `semgrep --config auto --json --timeout <timeout> <files>` lancé dans `repo_path` avec un timeout de sous-processus de `timeout + 15` secondes ; la sévérité mappe `ERROR`/`CRITICAL`/`BLOCKER` vers `error`, `WARNING`/`WARN` vers `warning`, le reste vers `info` ; `rule_id` est le `check_id` de Semgrep.
- **Gitleaks :** `gitleaks detect --source <file> --no-git --report-format json --report-path <tmp> --exit-code 0`, une invocation par fichier dans un `tempfile.TemporaryDirectory` ; `--no-git --source <file>` garde l'analyse sur le fichier cible plutôt que sur l'historique git. Chaque finding est `error` ; le message est `"<description> [<valeur masquée>]"`, où `mask_secret_value()` renvoie `[MASKED]` pour un secret vide, `****` pour jusqu'à 4 caractères, et les 4 premiers caractères plus jusqu'à 12 `*` sinon.
- **Bandit :** `bandit -f json <py_files>` ; une sévérité `HIGH` avec une confiance `HIGH` devient `error`, `HIGH`/`MEDIUM` devient `warning`, le reste `info` ; le message est `"{message} (confidence: {confidence})"`.

---

## 3. Configuration

```yaml
sast:
  semgrep:
    enabled: true
    timeout_seconds: 60
  gitleaks:
    enabled: true
    timeout_seconds: 30
  bandit:
    enabled: true
    timeout_seconds: 45
```

- **Valeurs par défaut :** les trois outils sont désactivés (`enabled: False`) ; les timeouts par défaut sont 60 s (Semgrep), 30 s (Gitleaks) et 45 s (Bandit), et Bandit déclare aussi `only_if_python_detected: True`.
- **Fichier du projet :** `load_sast_config()` lit le bloc `sast` du `.gitpr.linter.yml`, avec `linter.external` en repli ; le dict de chaque outil est fusionné par-dessus les valeurs par défaut.
- **Environnement :** `GITPR_SAST_SEMGREP_ENABLED`, `GITPR_SAST_GITLEAKS_ENABLED` et `GITPR_SAST_BANDIT_ENABLED` ne sont vrais que pour `true`, `1`, `yes` ou `y` ; `GITPR_SAST_<TOOL>_TIMEOUT` accepte un entier positif. Les trois clés `_ENABLED` sont enregistrées dans `src/config_schema.py` avec la valeur par défaut `false`.

---

## 4. Quand les Bridges s'Exécutent (et Quand Non)

- **Répartition :** `_run_sast_bridges()` dans `src/linter_engine.py` itère sur `semgrep`, `gitleaks` et `bandit` ; un outil désactivé est ignoré, et un outil activé dont le binaire est absent du `PATH` ajoute l'avertissement `⚠️ SAST tool '{tool}' is enabled in config but was not found in PATH.` et continue.
- **Mode diff :** les cibles sont les fichiers modifiés dans le diff, avec `allowed_lines_by_file` contenant les numéros de ligne ajoutés (`+`) par chemin normalisé ; un finding dont `line_start` est hors de ces lignes est écarté, et les avertissements des bridges sont ajoutés aux avertissements du linter.
- **Mode fichier entier (`--input`) :** le fichier unique est analysé avec `diff_only=False` et sans filtre de lignes.
- **S'exécutent par défaut :** `gitpr --linter`, les flux de revue locaux (`-r`, `-f`, `-i`) et le flux d'auto-commit appellent `parse_diff_and_lint()` avec `skip_external=False` ; `gitpr check` atteint le même moteur via `collect_linter_findings()` → `lint_findings()`.
- **Ignorés :** `skip_external=True` désactive les bridges (et les linters externes). La revue de PR distante (`src/review/remote_pr.py`), la commande `risk` (`src/main.py`) et le comptage du badge (`src/branding/badge_data.py`) le passent — un bridge exécute un binaire contre des fichiers sur disque et ne peut parler que de l'arbre de travail.

---

## 5. Normaliser et Fusionner les Findings

- **Format du message :** `format_finding_message()` rend `🚨 [<Source><:rule_id>] <message> (<file_path>, Line <line_start>)`, avec le libellé de la source capitalisé et le suffixe `:rule_id` seulement quand le finding a un id de règle.
- **Déduplication :** `deduplicate_secret_findings(regex_alerts, sast_findings)` indexe les alertes regex par `(file_path, line)` — chemin en minuscules avec barres obliques — lu depuis le motif `in <file> (Line N)` ; quand un finding Gitleaks tombe sur le même fichier et la même ligne qu'une alerte regex, l'alerte regex est retirée et le finding est réécrit avec la source `gitleaks+regex` et le suffixe `(Confirmed by Gitleaks + Static Regex)`.
- **Identité dans le baseline :** `snippet_hash` et `rule_version` voyagent avec le finding fusionné, donc la confirmation par un second outil ne change pas son identité dans le baseline.
- **Findings structurés :** quand l'appelant passe `findings_out`, les findings fusionnés y sont ajoutés comme enregistrements `NormalizedFinding` et le finding regex derrière une alerte fusionnée est retiré, gardant une entrée par alerte.

---

## 6. Documentation Connexe

- [secret-scanning.fr_fr.md](secret-scanning.fr_fr.md) — le ruleset regex intégré que Gitleaks confirme.
- [linter-regras-customizadas.fr_fr.md](linter-regras-customizadas.fr_fr.md) — les règles du linter, les rapports et les linters externes.
- [check-ci.fr_fr.md](check-ci.fr_fr.md) — le kit CI qui exécute le pipeline du linter.
- [baseline-suppressions.fr_fr.md](baseline-suppressions.fr_fr.md) — comment les findings sont fingerprintés et supprimés dans le baseline.
- [ARCHITECTURE.fr_fr.md](ARCHITECTURE.fr_fr.md) — carte des modules et vue d'ensemble de la conception.
