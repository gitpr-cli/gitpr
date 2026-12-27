# 🌀 Spinner Animé et Thinking Words

Pendant qu'un appel IA est en cours, GitPR garde le terminal vivant avec un petit spinner animé : un glyphe braille magenta à côté d'un « thinking word » qui se découvre lettre par lettre. Tout l'effet vit dans `src/spinner.py` et s'exécute dans un thread en arrière-plan, il ne retarde donc jamais l'appel qu'il accompagne.

---

## 1. Fonctionnement

`Spinner(quiet=False)` possède un thread daemon. `start()` lance l'animation et `stop()` joint le thread (timeout de 0,5 s) et efface la ligne avec une séquence ANSI d'effacement.

- **Images braille :** le glyphe parcourt `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` en magenta.
- **Découverte du mot :** la partie encore cachée du mot est remplacée par des caractères aléatoires parmi `A-Z`, `0-9` et `!@#$` jusqu'à ce que la lettre soit révélée.
- **Cycle de points :** une fois le mot complet, il affiche `.`, `..`, `...`, puis passe au mot suivant dans l'ordre (avec bouclage) avec une nouvelle couleur de la palette de 10 couleurs `WORD_COLORS`.
- **Vitesse adaptative :** les mots jusqu'à 15 caractères révèlent 4 images par lettre à 0,08 s ; jusqu'à 35 caractères, 2 images à 0,06 s ; les phrases plus longues, 1 image à 0,04 s.
- **Mode silencieux :** `quiet=True` ne démarre aucun thread et n'écrit rien, la sortie lisible par machine (`--format json`, MCP) n'est donc jamais corrompue.

---

## 2. Thinking Words et Langues

Les mots sont téléchargés depuis un modèle par langue ; le suffixe suit la langue de l'interface (`""` pour l'anglais, `.<lang>` pour les autres).

| Langue | Modèle | Mots |
| :--- | :--- | :--- |
| Anglais (`en_us`) | `templates/gitpr.thinking-words.md` | 264 |
| Portugais (Brésil) | `templates/gitpr.thinking-words.pt_br.md` | 263 |
| Portugais (Portugal) | `templates/gitpr.thinking-words.pt_pt.md` | 263 |
| Espagnol (Espagne) | `templates/gitpr.thinking-words.es_es.md` | 263 |
| Français (France) | `templates/gitpr.thinking-words.fr_fr.md` | 263 |

---

## 3. Mise à Jour Over-The-Air (`THINKING_WORDS_VERSION`)

`_load_thinking_words(force=False)` résout la liste dans cet ordre :

1. `SPINNER_THINKING_WORDS` dans `~/.gitpr/.env`, lorsqu'il est non vide et que `THINKING_WORDS_VERSION` égale `__lang_version__`.
2. Téléchargement de `THINKING_WORDS_URL` (timeout de 10 s). En cas de succès, les mots sont réécrits séparés par des pipes dans `SPINNER_THINKING_WORDS` et le marqueur `THINKING_WORDS_VERSION` reçoit `__lang_version__`.
3. Un `SPINNER_THINKING_WORDS` périmé laissé dans `.env` (le téléchargement a échoué).
4. `_FALLBACK_WORDS`, dix mots intégrés localisés avec `__()`.

- Le parseur ignore les lignes commençant par `#` et découpe chaque ligne sur `;` ; la valeur du `.env` accepte aussi `|`.
- `reload_thinking_words(lang, force=False) -> list` recalcule le suffixe, l'URL et `THINKING_WORDS` pour `--lang` ; il doit s'exécuter avant qu'un `Spinner` soit créé. `force=True` retélécharge indépendamment du marqueur — le bouton de l'écran de configuration s'en sert.
- Une erreur de lecture du `.env` est absorbée : le spinner démarre quand même depuis le téléchargement ou la liste de secours.
- Le marqueur est l'un des marqueurs de version OTA documentés dans [version-markers.fr_fr.md](version-markers.fr_fr.md).

---

## 4. Où le Spinner s'Exécute (et Où Il Ne s'Exécute Pas)

| Contexte | Retour |
| :--- | :--- |
| Appels IA dans le terminal (`-r`, `-f`, `-c`, `-is`, `-b`, `release`, …) | Thread `Spinner` à côté de l'appel |
| `--hook` | `Spinner(quiet=False)` dans la branche hook de `src/main.py` — le spinner classique est le seul retour |
| TUI de commit (`CommitApp`) | Modale `CommitProgressScreen` (de `src/ui/pr_publish_app.py`), avec `sys.stdout` redirigé vers `os.devnull` pendant le travail IA |
| Sortie consommée par des machines | `quiet=True` — rien n'est écrit sur stdout |

---

## 5. Personnaliser les Mots

Définissez les deux clés directement dans `~/.gitpr/.env` :

```bash
# Liste personnalisée — séparée par des pipes ou des points-virgules
SPINNER_THINKING_WORDS=Thinking|Analyzing|Reflecting
# Gardez le marqueur égal à __lang_version__ pour que la liste ne soit pas retéléchargée
THINKING_WORDS_VERSION=v0.0.47
```

Quand le marqueur ne correspond pas à `__lang_version__`, l'exécution suivante télécharge de nouveau le modèle et remplace la liste personnalisée.

---

## 6. Documentation Connexe

- [version-markers.fr_fr.md](version-markers.fr_fr.md) — `THINKING_WORDS_VERSION` et les autres marqueurs OTA.
- [config-tui.fr_fr.md](config-tui.fr_fr.md) — l'action de l'écran de configuration qui retélécharge les mots (`force=True`).
- [i18n_explanation.fr_fr.md](i18n_explanation.fr_fr.md) — comment la langue est choisie et la fonction `__()`.
- [ARCHITECTURE.fr_fr.md](ARCHITECTURE.fr_fr.md) — carte des modules et vue d'ensemble de la conception.
