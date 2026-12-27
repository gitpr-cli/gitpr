# ⚡ Smart Cache (MD5)

GitPR caches every AI answer locally so that repeating the same command on the same code costs nothing: the cached response comes straight from disk and the AI provider is never called. The engine lives in `src/cache.py`; the orchestration that builds the key and stores the record lives in `generate_pr_content()` in `src/core.py`.

---

## 1. Where the Cache Lives

```text
~/.gitpr/cache/prompts/
├── pr_desc/<md5>.json
├── commit/<md5>.json
├── review/<md5>.json
└── misc/<md5>.json
```

- **Base directory:** `get_cache_base_dir()` returns `~/.gitpr/cache/prompts`.
- **One JSON per answer:** the file name is the MD5 of the key (`generate_md5(text)`), inside the folder of the action.
- **Silent failures:** an unwritable file never crashes the tool — saving is best effort.

---

## 2. Action Folders

`generate_pr_content()` maps the action to a folder before reading or writing:

| Action | Folder |
| :--- | :--- |
| `pr` | `pr_desc` |
| `commit` | `commit` |
| `review`, `fullreview` | `review` |
| `filereview` | `review` |
| anything else | `misc` |

---

## 3. The Cache Key

The key is the string `prompt + cache_scope + policy_scope` — `core.py` computes `cache_key_scope = cache_scope + get_active_policy().cache_scope()` and hashes `prompt + cache_key_scope`.

- **Prompt:** the localized instruction produced with `__()` plus the diff under analysis.
- **Diff source scope:** `DiffSource.cache_scope` in `src/review/diff_source.py` — empty for a local diff and `::diff-source::pr-<number>` for a remote pull request (`src/review/remote_pr.py`).
- **Policy scope:** `EffectivePolicy.cache_scope()` in `src/domain/policy/policy_types.py` — empty with no pack and `::policy::<name>@<version>::<checksum>` when a Policy Pack is active.
- **What stays out:** the system instruction (`instrucao_sistema`) is a separate argument and never reaches the MD5 — which is why the active pack contributes through its own `policy_scope` instead.

---

## 4. Cache Hit and `--pre-save`

A hit is resolved by `get_cached_response(action_folder, prompt + cache_key_scope)`:

- `core.py` prints the localized "⚡ Response retrieved from local cache." line, records a metric with `cache_hit=True` and returns the stored response immediately — **before** `call_ai_model()` is reached.
- The `--pre-save` payload dump lives inside the provider layer (`src/ai_providers.py`, gated by `PRE_SAVE_ENABLED`), so a cache hit never writes a pre-save file: the provider never runs.
- On a miss the provider is called and `save_cached_response()` writes the record; the reviewed diff is stored when the caller asks for it.

---

## 5. Record Contents

| Field | Meaning |
| :--- | :--- |
| `md5` | Hash of the key, also the file name |
| `repo` | `owner/repo` of the repository |
| `branch` | Branch checked out when the answer was saved |
| `author_name` | Git `user.name` |
| `author_email` | Git `user.email` |
| `datetime` | `YYYY-MM-DD HH:MM:SS` local time |
| `action_type` | `pr`, `commit`, `review`, `fullreview`, `filereview`, … |
| `prompt` | The full text that was hashed (prompt + scopes) |
| `response` | The parsed AI response |
| `meta_raw` | Raw provider payload, when given |
| `diff` | Reviewed diff, when given (`reviewed_diff`) |

---

## 6. Reading the Cache

- `resolve_last_review(repo_name, branch_name)` — the newest `review/` record for that repository and branch whose `action_type` is `review` or `fullreview` and whose response carries a review text; it is the entry point of `gitpr fix` and `gitpr mentor`.
- `get_cached_pr_descriptions(repo_name, branch_name)` — every `pr_desc` record for the repository **and** branch, sorted chronologically and concatenated as history.
- `scan_cache_files_for_dashboard()` in `src/metrics.py` — reads the cache files to feed the metrics dashboard.

---

## 7. Related Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) — module map and design overview.
- [code-review-ia.md](code-review-ia.md) — the review flows that read and write the cache.
- [fix-command.md](fix-command.md) — how the last cached review feeds reviewable patches.
- [metricas-telemetria.md](metricas-telemetria.md) — cache backfill in the usage ledger and dashboard.
