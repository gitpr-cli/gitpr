# 🌀 Animated Spinner and Thinking Words

While an AI call is in flight, GitPR keeps the terminal alive with a small animated spinner: a magenta braille glyph next to a "thinking word" that is discovered letter by letter. The whole effect lives in `src/spinner.py` and runs in a background thread, so it never delays the call it accompanies.

---

## 1. How It Works

`Spinner(quiet=False)` owns a daemon thread. `start()` launches the animation and `stop()` joins the thread (0.5 s timeout) and clears the line with an ANSI erase sequence.

- **Braille frames:** the glyph cycles through `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` in magenta.
- **Word discovery:** the hidden part of the word is replaced by random characters from `A-Z`, `0-9` and `!@#$` until the letter is revealed.
- **Dot cycle:** once the word is complete it shows `.`, `..`, `...`, then moves to the next word in sequence (wrapping around) with a new color from the 10-color `WORD_COLORS` palette.
- **Adaptive speed:** words up to 15 characters reveal 4 frames per letter at 0.08 s; up to 35 characters, 2 frames at 0.06 s; longer phrases, 1 frame at 0.04 s.
- **Quiet mode:** `quiet=True` starts no thread and writes nothing, so machine-readable output (`--format json`, MCP) is never corrupted.

---

## 2. Thinking Words and Languages

Words are downloaded from a template per language; the suffix mirrors the interface language (`""` for English, `.<lang>` for the others).

| Language | Template | Words |
| :--- | :--- | :--- |
| English (`en_us`) | `templates/gitpr.thinking-words.md` | 264 |
| Portuguese (Brazil) | `templates/gitpr.thinking-words.pt_br.md` | 263 |
| Portuguese (Portugal) | `templates/gitpr.thinking-words.pt_pt.md` | 263 |
| Spanish (Spain) | `templates/gitpr.thinking-words.es_es.md` | 263 |
| French (France) | `templates/gitpr.thinking-words.fr_fr.md` | 263 |

---

## 3. Over-The-Air Refresh (`THINKING_WORDS_VERSION`)

`_load_thinking_words(force=False)` resolves the list in this order:

1. `SPINNER_THINKING_WORDS` in `~/.gitpr/.env`, when it is non-empty and `THINKING_WORDS_VERSION` equals `__lang_version__`.
2. Download of `THINKING_WORDS_URL` (10 s timeout). On success the words are saved back pipe-separated in `SPINNER_THINKING_WORDS` and the marker `THINKING_WORDS_VERSION` is stamped with `__lang_version__`.
3. A stale `SPINNER_THINKING_WORDS` left in `.env` (download failed).
4. `_FALLBACK_WORDS`, ten built-in words localized with `__()`.

- The parser ignores lines starting with `#` and splits each line on `;`; the `.env` value accepts `|` as well.
- `reload_thinking_words(lang, force=False) -> list` recomputes the suffix, the URL and `THINKING_WORDS` for `--lang`; it must run before any `Spinner` is created. `force=True` re-downloads regardless of the marker — the configuration screen button uses it.
- A failure reading `.env` is swallowed: the spinner still starts from the download or the fallback list.
- The marker is one of the OTA version markers documented in [version-markers.md](version-markers.md).

---

## 4. Where the Spinner Runs (and Where It Does Not)

| Context | Feedback |
| :--- | :--- |
| Terminal AI calls (`-r`, `-f`, `-c`, `-is`, `-b`, `release`, …) | `Spinner` thread alongside the call |
| `--hook` | `Spinner(quiet=False)` in the hook branch of `src/main.py` — the classic spinner is the only feedback |
| Commit TUI (`CommitApp`) | `CommitProgressScreen` modal (from `src/ui/pr_publish_app.py`), with `sys.stdout` redirected to `os.devnull` during the AI work |
| Output consumed by machines | `quiet=True` — nothing is written to stdout |

---

## 5. Customizing the Words

Set the two keys directly in `~/.gitpr/.env`:

```bash
# Custom list — pipe- or semicolon-separated
SPINNER_THINKING_WORDS=Thinking|Analyzing|Reflecting
# Keep the marker equal to __lang_version__ so the list is not re-downloaded
THINKING_WORDS_VERSION=v0.0.47
```

When the marker does not match `__lang_version__`, the next run downloads the template again and replaces the custom list.

---

## 6. Related Documentation

- [version-markers.md](version-markers.md) — `THINKING_WORDS_VERSION` and the other OTA markers.
- [config-tui.md](config-tui.md) — the configuration screen action that re-downloads the words (`force=True`).
- [i18n_explanation.md](i18n_explanation.md) — how the language is chosen and the `__()` function.
- [ARCHITECTURE.md](ARCHITECTURE.md) — module map and design overview.
