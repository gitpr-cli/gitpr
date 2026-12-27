# 🔐 Détection de Secrets Intégrée

GitPR embarque un ensemble de règles de sécurité qui s'exécutent à **chaque** invocation du linter — que vous l'ayez lancée vous-même (`gitpr --linter`), via le hook pre-commit, via le flux de PR ou via la CI — et ne demandent aucun `.gitpr.linter.yml` de votre part. Les règles vivent dans le paquet (`src/security_ruleset.py`), pas dans un template téléchargé, car un gate de secrets doit être identique sur chaque machine et dans chaque exécution de CI : un projet sans aucune règle personnalisée est quand même analysé.

---

## 1. Comment le Ruleset Entre dans le Moteur

- `load_linter_rules(policy=None)` dans `src/config.py` construit le catalogue par couches : règles du `.gitpr.linter.yml` du projet, plugins globaux du linter, le security ruleset intégré, règles du Policy Pack puis, en dernier, les overrides de sévérité du pack.
- Le security ruleset n'est ajouté que tant que `GITPR_LINTER_SECURITY` est activé ; les noms listés dans `GITPR_LINTER_SECURITY_DISABLED_RULES` (séparés par `;`) sont retirés avant l'append.
- L'échelle de précédence, du plus faible au plus fort : ruleset intégré, Policy Pack, `.gitpr.linter.yml` du dépôt, plugins globaux du linter. Un pack ou une règle du projet avec le même `name` redéfinit la règle `sec-*` ; `_merge_rule_layers()` garde la position où le nom est apparu d'abord, donc une règle n'est jamais rapportée deux fois.
- Les overrides de sévérité du pack s'appliquent en dernier, contre le catalogue final.
- Les deux clés sont semées dans `~/.gitpr/.env` au premier lancement et apparaissent dans l'écran de configuration sous la catégorie `linter` (`src/config_schema.py`).

---

## 2. Les Sept Règles

| Règle | Niveau | Motif |
| :--- | :--- | :--- |
| `sec-aws-access-key` | `error` | `(?<![A-Z0-9])(?:AKIA\|ASIA)[0-9A-Z]{16}` |
| `sec-github-token` | `error` | `gh[pousr]_[A-Za-z0-9]{36,}` ou `github_pat_[A-Za-z0-9_]{82,}` |
| `sec-slack-token` | `error` | `xox[baprscd]-[A-Za-z0-9-]{10,}` |
| `sec-google-api-key` | `error` | `AIza[0-9A-Za-z\-_]{35}` |
| `sec-private-key-block` | `error` | `-----BEGIN [A-Z ]*PRIVATE KEY-----` |
| `sec-db-connection-string` | `warning` | `(mysql\|postgres\|postgresql\|mongodb(\+srv)?)://[^:\s]+:[^@\s]+@` |
| `sec-generic-credential-assignment` | `warning` | noms de clé `password`, `senha`, `secret`, `api_key`/`api-key`, `token` affectés avec `:` ou `=` |

- **Pourquoi deux niveaux :** `error` est réservé aux cinq motifs qui se prouvent d'eux-mêmes — une valeur qui ressemble à un credential, plus l'en-tête de clé privée. Les deux formats qui apparaissent aussi légitimement dans les fixtures, les docs et les exemples sont `warning` : ils rapportent sans bloquer. Un troisième niveau entre les deux ajouterait un mot sans ajouter de comportement.
- **Chaque fichier est analysé :** les sept règles utilisent `extensions: ["*"]`, c'est ainsi que `.env`, `id_rsa`, `Dockerfile` et les lockfiles sont couverts — les fichiers d'où les secrets fuient vraiment. Sans la clé d'extension, la correspondance par suffixe laisserait précisément ces fichiers de côté.
- **Ligne par ligne :** le moteur fait un strip de chaque ligne et applique le regex dessus, donc un motif ne traverse jamais les lignes ; `sec-private-key-block` ne correspond qu'à la ligne d'en-tête, car l'en-tête est déjà définitif en soi et le corps base64 n'est jamais lu.

---

## 3. La Règle de Credential Générique

`sec-generic-credential-assignment` est la seule règle avec des garde-fous intégrés au regex lui-même :

- **Noms de clé :** `password`, `senha`, `secret`, `api_key` (aussi `api-key`/`apikey`) et `token`, insensibles à la casse via un `(?i:…)` limité au groupe ; le lookbehind négatif `(?<![a-zA-Z0-9])` donne une frontière gauche au nom, donc `mytoken` est ignoré alors que `db_password`, `user_token` et `api-key` restent inspectés.
- **Affectation :** `:` ou `=`, espaces optionnels, puis soit une valeur entre guillemets d'au moins 6 caractères (guillemets simples ou doubles), soit une valeur sans guillemets d'au moins 6 caractères non-espace jusqu'à `#`, `;` ou `,`.
- **Filtre de placeholder :** les valeurs correspondant à `changeme`, `xxx+`, `your_key_here`/`your_password_here`/`your_secret_here`/`your_token_here`, `placeholder`, `example`/`examples`, `dummy`, `sample` ou `sua_senha` n'alertent jamais.
- **Filtre de runtime (sans guillemets uniquement) :** `true`, `false`, `null`, `none` et les valeurs commençant par `$`, `process.`, `os.` ou `env(` sont ignorés, donc `password = os.getenv("PASSWORD")` ne déclenche rien.

---

## 4. Ce que Contient une Alerte (et ce qu'elle ne Contient Jamais)

- **Aucune valeur n'est répétée :** aucun message de règle n'interpole la valeur correspondante — le moteur ne remplace que `{file_name}` et `{line_number}`, donc une alerte nomme la catégorie et l'emplacement. Le message arrive au terminal, au rapport Markdown et, dans le flux de PR, au corps de la pull request ; répéter le secret le copierait dans tous.
- **L'invariant est testé :** `tests/test_security_ruleset.py` (77 tests) couvre les sept règles, leurs filtres de placeholder et de runtime, les traductions de chaque message et maintient l'invariant de non-répétition.

---

## 5. Le Désactiver

```bash
# Désactive le ruleset entier
GITPR_LINTER_SECURITY=false

# Ou retire des règles individuelles par nom, séparées par des points-virgules
GITPR_LINTER_SECURITY_DISABLED_RULES=sec-db-connection-string;sec-slack-token
```

- **Interrupteur fail-open :** le ruleset est activé par défaut et seule une valeur négative reconnue (`false`, `0`, `no`, `off`, `n`) le désactive — une valeur vide ou inconnue le laisse tourner, donc une coquille ne peut pas désactiver l'analyse en silence.
- **Semées et modifiables :** les deux clés sont enregistrées dans `src/config_schema.py` sous la catégorie `linter` et semées dans `~/.gitpr/.env` au premier lancement, donc l'opt-out est une modification d'une ligne et apparaît dans l'écran de configuration.
- **Suite de tests :** `tests/conftest.py` fixe `GITPR_LINTER_SECURITY=false` pour que trois suites continuent à voir une liste de règles vide — le ruleset lui-même est exercé par son propre fichier de test.

---

## 6. Décisions et Historique de Couverture

- **[ADR-0008](adr/0008-secret-ruleset-location-and-severity.md)** — le security ruleset est intégré au paquet et n'utilise que les niveaux `error`/`warning` du moteur.
- **[ADR-0017](adr/0017-secret-ruleset-coverage-extension.md)** — couverture élargie : affectations sans guillemets, `ASIA…`, `github_pat_…`, `xoxc-`/`xoxd-`, la frontière gauche sur le nom de clé et les filtres de placeholder/runtime.
- **[glossary-gitpr-secret-scanning.md](plans/glossary-gitpr-secret-scanning.md)** — vocabulaire canonique de la feature de secret scanning.
- **Docstring du module :** `src/security_ruleset.py` cite l'ADR-0008 et documente les clés du schéma, les deux niveaux et les échappatoires.

---

## 7. Documentation Connexe

- [linter-regras-customizadas.fr_fr.md](linter-regras-customizadas.fr_fr.md) — le catalogue de règles du linter et sa section 7 sur la détection de secrets intégrée.
- [sast-bridges.fr_fr.md](sast-bridges.fr_fr.md) — outils SAST externes ; Gitleaks confirme les alertes regex sur le même fichier et la même ligne.
- [check-ci.fr_fr.md](check-ci.fr_fr.md) — le kit CI et comment le linter tourne en pipeline.
- [git-hooks-locais.fr_fr.md](git-hooks-locais.fr_fr.md) — le hook pre-commit qui bloque les cinq règles `error`.
- [ARCHITECTURE.fr_fr.md](ARCHITECTURE.fr_fr.md) — carte des modules et vue d'ensemble de la conception.
