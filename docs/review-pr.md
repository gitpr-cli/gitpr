# Technical Documentation: Remote Pull Request Review (gitpr review-pr)

`gitpr review-pr <number>` reviews a pull request that is already open on the forge, fetching its diff straight from the API. The branch under review does not have to exist on your machine — the command never checks it out, never fetches it, never switches branches and never modifies your working tree. It is the mode for the reviewer who was invited to someone else's pull request, where the code to read lives on the other side of the network.

The review itself is not a second engine: it is `gitpr -r` with the diff coming from somewhere else. The same AI call, the same `.gitpr.review.md` skill (plus the active policy context), the same linter rules and the same report rendering — which is why a remote review and a local one of the same diff read alike. Since baseline and policy were added to every review flow, the remote review also resolves the active policy and enforces the baseline before any network call (§4), adds a risk assessment to the `.txt` (§5) and, with `--post-comment`, publishes only part of the report (§7).

---

## 1. Overview

The subcommand is an addition to the CLI, not a change to it: every legacy option keeps its meaning, and the local flows (`gitpr -r`, `gitpr -f`, `gitpr fix`) are untouched by it. Reading is the default — with no flags the forge is only ever *read*, and nothing is published anywhere.

The run resolves things in a fixed order: the active policy (§4.1), the forge and its token (§3), the baseline gate before the first network request (§4.2), then the pull request and its diff, the AI call, the linter (YAML rules only), and — only when `--post-comment` is given — the comment.

### 1.1 Command Reference — `gitpr review-pr`

All options of the subcommand, as shown by `gitpr review-pr -h` (or `--help`):

```bash
gitpr review-pr 123                    # review the pull request and save the .txt
gitpr review-pr 123 --provider deepseek  # review with a specific AI engine
gitpr review-pr 123 --post-comment     # also publish the review on the pull request
```

| Option | Description |
| --- | --- |
| **`<number>`** | The pull request number as shown on the forge (`123`). Required, and an integer — a non-numeric argument is a usage error |
| **`--provider <name>`** | Forces the AI engine for this run (`gemini`, `deepseek` or `ollama`). Without it the configured default is used |
| **`--post-comment`** | Publishes the review as a comment on the pull request. **Without it the forge is never written to** |

| Characteristic | Description |
| --- | --- |
| **Data source** | The diff served by the forge API for that pull request — never your working tree's diff |
| **Forge** | Whatever `gitpr --init` configured (GitHub, GitLab, Bitbucket). Azure DevOps is refused — see §3 |
| **AI call** | One call, on the advanced model of the configured provider, cached under `review/`; the cache key is scoped by pull request number and by the active policy (§2.4) |
| **Files written** | `{branch}_{datetime}_PR_REVIEW.txt` in `.gitpr/reports/review/` (or wherever `OUTPUT_FILE_NAME_REVIEW` points) |
| **Published** | Nothing, unless `--post-comment` is given — and the comment is created only after the review succeeded |
| **Local tree** | No checkout, no fetch, no branch switch, no modification. One shared step still reads the local working tree: the changed documentation file names used as prompt metadata (§2.3) |
| **Policy and baseline** | Resolved before the network; an invalid policy or an unusable baseline stops the run with exit code 1 (§4) |
| **Risk assessment** | Computed after the review and written only into the `.txt`, never into the comment (§5) |
| **Exit code 1** | Invalid policy, no forge configured or unresolvable forge, forge without a reviewable diff, unusable baseline, pull request that does not exist, is not open or cannot be read, empty or fully filtered diff, an unreachable API, no AI key, the AI returning nothing, or a comment that could not be posted |

---

## 2. What a Remote Review Is

### 2.1 The Diff Comes from the API

The forge is asked for the pull request metadata first, then for its diff:

| Step | What it establishes |
| --- | --- |
| `get_pull_request` | That the number exists, what state it is in, and which branches it joins |
| `get_pull_request_diff` | The unified diff to review |

Resolving the number directly is what makes "does not exist" distinguishable from "was merged last week": listing open pull requests returns only open ones, so a number missing from that list could be either. The metadata also supplies the two branches the report needs to name.

The metadata request is not decoration — it is what keeps a stale number from spending tokens (§6.2).

### 2.2 The Diff Is Normalized

A diff that never passed through git arrives in whatever shape the forge chose to send. Four things are settled before the AI sees it:

| Step | Why |
| --- | --- |
| **Line endings unified to LF** | GitLab and Bitbucket serve CRLF on Windows-authored branches, and the chunker splits on `^diff --git a/`, which a stray `\r` throws off |
| **The content is confirmed to be a diff** | A provider that claims to serve diffs but answers with prose stops here instead of being reviewed as if it were code; anything with a `diff --git` or `@@` line passes |
| **Binary hunks collapsed** | Surviving sections pass through `collapse_binary_hunks`, so a binary blob that slipped past the path globs never reaches the model as a stream of U+FFFD characters |
| **Smart excludes applied** | The lockfiles and minified assets are filtered out of the *reviewed* diff, not out of a local one (§2.3) |

### 2.3 Smart Excludes Run in Python Here

Every local diff gets its smart-excludes applied by git itself, as `:(exclude)` pathspecs. A diff that arrives over the API never passes through git, so the same patterns are applied in Python, one file section at a time, and the files that were dropped are named in a warning:

```text
⚠️  3 file(s) skipped by the smart excludes: package-lock.json, poetry.lock, dist/app.min.js
```

The pattern list is the same one the local flows use (`~/.gitpr/conf/gitpr.smart-excludes.json`, merged with the project-local `.gitpr/conf/gitpr.smart-excludes.json` when present), and `GITPR_SKIP_SMART_EXCLUDES` disables it here too. A pull request whose every file is a lockfile has nothing left to review, and says so rather than sending an empty diff to the model.

The shared engine does look at the local repository for one piece of metadata. With `action_type="review"`, `generate_pr_content` calls `get_changed_docs_list()`, which runs `git diff --name-only HEAD --` on the local tree and filters the result by the documentation patterns. When the local tree has at least one changed documentation file, the run prints:

```text
📄 2 documentation file(s) excluded from diff (Smart Excludes).
📚 Learn more: https://gitpr.natanfiuza.dev.br/docs/smart-excludes
```

Those file names — names only, never their content — are prepended to the system instruction under `Changed documentation (content excluded from diff):`. This is local metadata and has no effect on which diff is reviewed: the diff still comes from the API, and a clean local tree (or one with no changed `.md` files) prints nothing extra.

### 2.4 It Is Cached Apart from the Local Review

The MD5 cache key is built from the prompt, and a prompt is built from the diff — so a remote review of a branch that happens to be checked out locally would produce a byte-identical prompt and be answered by the cached local review. The remote flow therefore appends a scope to the cache key:

```text
::diff-source::pr-123
```

The full key is `prompt + cache_scope + policy.cache_scope()`: while a policy pack is active, the policy contributes `::policy::<name>@<version>::<checksum>` as well (§4.1). The scope is added to the cache key **only** — never to the text sent to the AI. The consequence for an installed user is zero: the local flows pass an empty scope, so their keys are byte-identical to the ones they have always had, and no existing cache entry is invalidated. A cache hit prints `⚡ Response retrieved from local cache.` and skips the AI call.

### 2.5 The Reviewed Diff Is Recorded

The review is stored in the cache with the diff it was produced from, which is what lets `gitpr fix` patch the revision that was actually reviewed instead of re-deriving a diff from your tree. For a remote review this is not a convenience but the only correct source: the branch may not exist locally at all. See the [Fix Command documentation](fix-command.md) for what reads it back.

The record is filed under the repository and the branch **you are on** — the same fields every cached review carries, because that is what `gitpr fix` resolves to find it. The pull request's own branches are recorded inside the entry (as the `{branch}` of the report name and in the diff source), but they do not address it: reviewing PR #123 while on `develop` files the review under `develop`.

---

## 3. Which Forges Can Be Reviewed

A review needs a unified diff, and not every forge serves one.

| Forge | Remote review | Why |
| --- | --- | --- |
| **GitHub** | Yes | `GET /repos/{owner}/{repo}/pulls/{n}` with `Accept: application/vnd.github.v3.diff` |
| **GitLab** | Yes | `GET merge_requests/{id}/changes`, with the file headers synthesized (§3.1) |
| **Bitbucket** | Yes | `GET .../pullrequests/{n}/diff` with `Accept: text/plain` |
| **Azure DevOps** | **No** | Its API returns a list of changed files with line counts, not a unified diff. Refused before any network call, with a message pointing to the local review |

The capability is declared by the provider itself (`supports_reviewable_diff` on the `ScmProvider`), so a forge added later states its own answer rather than being guessed at. Behind that flag sits a second, cheaper net: the fetched content is checked for actual diff structure, so a provider that declares the capability and then answers with a file summary is caught anyway (§2.2).

### 3.1 GitLab: The File Headers Are Synthesized

The GitLab API returns each changed file's `diff` field as a bare hunk, with the file's identity in separate `old_path` / `new_path` fields. Read as-is, the review would have been handed anonymous hunks — the AI could not say which file a change belonged to, and neither the smart-excludes filter nor the chunker could work, since both key off the `diff --git a/…` line. The provider rebuilds that header before each hunk:

```diff
diff --git a/src/app.py b/src/app.py
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,2 @@
```

GitLab also flags when it truncated a diff for being over the API's size limit (`overflow: true`). A truncated diff is not a diff, so it is refused outright — `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` — rather than being reviewed halfway and the result published as if it were whole.

---

## 4. Policy and Baseline

Policy packs and the technical baseline are part of every GitPR review flow, and the remote review participates in both without taking a single new flag.

### 4.1 The Active Policy Is Resolved First

Before the forge is touched, the CLI resolves the active policy from the repository's `.gitpr/policy.lock.yml`. A policy that cannot be resolved stops the run: `❌ {error}` on stderr and exit code 1. When a pack is active, the command prints `🧭 Policy: {name}@{version}` in blue, the review skill receives the pack's `review` context appended to its instruction, and the cache key gains the policy scope (§2.4). `GITPR_POLICY_ENABLED=false` turns the feature off; the full pack model is in the [Policy Packs documentation](policy-packs.md).

### 4.2 The Baseline Gate Runs Before the Network

The baseline is resolved inside the use case, before `get_pull_request`: `load_baseline(required=True)` runs first. When the gate is enabled (the default) and `.gitpr/baseline.json` — or `GITPR_BASELINE_PATH` — exists, it is read together with the local overrides in `.gitpr/baseline.overrides.yml` when `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` is on. An unusable baseline (ill-formed, refused checksum, malformed overrides) raises `BaselineError` and stops the run with exit code 1 before any token is spent. With `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` off, a file whose checksum diverges is applied anyway and a warning reports the divergence (§6.3). A repository with no baseline file runs with an inactive gate: no annotations, no `🧾` line, and no risk findings from the baseline.

### 4.3 Annotated Alerts and the Baseline Line

When the gate is active and the linter produced findings, every finding is classified against the baseline and each alert line is prefixed with its status in square brackets:

| Prefix | Meaning |
| --- | --- |
| `[new]` | The finding is not recorded in the baseline — this change's debt |
| `[existing]` | The finding is recorded in the baseline as already known |
| `[ignored]` | A baseline decision ignores this finding |
| `[accepted_debt]` | The finding is recorded as accepted technical debt (with an owner and due date) |

A `resolved` entry — a baseline finding that no longer appears — never prefixes an alert; it appears only in the counts line. An alert with no classified match keeps its original text. The statuses travel with the alert into both the `.txt` and the comment.

Two things are built from the same classification: the CLI prints the counts line `🧾 Baseline: {counts}` (blue, dim) on the terminal — for example `Baseline: 1 new, 3 existing` — and the `.txt` risk section starts with a bold copy of that line. Only the new findings (`is_blocking`) feed the risk score; the rest (existing, ignored, accepted debt) are attached to the risk assessment as zero-point informational evidence, so legacy debt does not inflate the score. The baseline model is described in the [Baseline Suppressions documentation](baseline-suppressions.md).

---

## 5. Risk Assessment

### 5.1 The Section in the `.txt`

When `GITPR_RISK_INCLUDE_IN_REVIEW` is on (the default), the CLI calculates the pull request risk after the review returns and writes a `## ⚡ Risk Assessment` section into the report, before the linter block and the AI review:

| Element | Content |
| --- | --- |
| Risk level and score | `**Risk Level:** \`LEVEL\` \| **Score:** \`{score}/100\` (v{version})` plus the bold baseline line when the gate classified findings |
| Top contributing risk factors | Up to five evidence lines, `+N pts` for positive contributors |
| Critical / High-risk files | Up to eight file paths (plus a count of the rest) |
| Notices | A warning when no related tests were detected in the diff, and the signal notices of the analysis |

The risk calculation never raises an unhandled exception: if it fails, the report is still rendered without the section.

### 5.2 The Risk Context in the AI Prompt

The engine also computes a risk assessment for the prompt itself. Inside `generate_pr_content` with `action_type="review"`, when `GITPR_RISK_INCLUDE_IN_REVIEW` is on, the engine builds a `DiffSource` whose origin is `remote_pr` (the cache scope starts with `::diff-source::`) and calls `execute_calculate_risk(..., include_history=False)` — the remote diff has no local git history to walk. The compact summary is appended to the system instruction:

```text
[GitPR Deterministic Risk Assessment]
Score: 42/100 (MEDIUM)
Key Factors: ...
Critical Files: ...
Tests Detected: No
Note: This score is pre-computed locally. Do not alter this score. Prioritize review scrutiny on critical files.
```

A failure in this step is swallowed silently; it never blocks the review. The remote review's own risk assessment in §5.1 is a separate calculation run later, with the baseline findings passed in (`new_findings`) and the full local history available (`include_history=True`).

### 5.3 It Is Not in the Comment

The risk section exists only in the `.txt`. The posted comment never carries it — see the gap note in §7.

---

## 6. The Report, Warnings and Failures

### 6.1 The Report

The output is the same file the local review writes, through the same rendering code — the risk section (remote), the linter block and the AI review — with one difference in the name: the `{branch}` slot carries the pull request's **source** branch, sanitized for the filesystem (`feature/login` becomes `feature-login`), because the report belongs to the revision being reviewed and not to whatever branch you happen to have checked out. A pull request whose branch is unnamed falls back to `pr-123`.

```text
✅ Code Review successfully generated: 'feature-login_20260917143210_PR_REVIEW.txt'
```

The file is written to `.gitpr/reports/review/` under the current directory (or wherever `OUTPUT_FILE_NAME_REVIEW` points). Besides that final success line, a run prints the following:

| Line | When |
| --- | --- |
| `🧭 Policy: {name}@{version}` | A policy pack is active (§4.1) |
| Warnings from the forge resolution | Printed while the forge is resolved, before the pipeline (§6.3) |
| `🧠 File {file} (Skill) found and loaded!` | A review skill file was found and loaded (§8) |
| `📄 {count} documentation file(s) excluded from diff (Smart Excludes).` and `📚 Learn more: …` | The local tree has changed documentation files (§2.3) |
| `⚡ Response retrieved from local cache.` | The review came from the cache and no AI call was made (§2.4) |
| `📦 Huge diff detected! Processing in {count} batches (Map-Reduce)...`, `📚 Understand why: …` and `⏳ Analyzing batch {i}/{n}...` | The diff was split into batches (only on a cache miss) |
| `🧾 Baseline: {counts}` | The baseline gate classified at least one finding (§4.3) |
| `⚠️ Attention! Found {count} alerts in the Linter rules.` or `✅ Local Linter passed with no rule violations!` | The linter verdict |
| `✅ Code Review successfully generated: '{output_filename}'` | The report was written |

The review text itself is never echoed to the terminal, exactly as in the local flows. Messages that come from the CLI are localized by the interface language; the ones quoted in this document are the English originals.

### 6.2 Rejections That Cost Nothing

Everything the user can act on is refused **before** the AI is called, so a bad number, a closed pull request or a forge with the wrong token costs no tokens:

| Situation | Message |
| --- | --- |
| The active policy cannot be resolved | `❌ {error}` on stderr, exit 1 |
| The repository has no origin remote | `❌ Remote repository not identified to create the pull request via API.` |
| The forge cannot be resolved or the remote cannot be parsed | `⚠️ {error}`, exit 1 |
| The baseline exists but cannot be applied | The baseline gate's message (`BaselineError`), exit 1 |
| The forge does not serve a reviewable diff | `{provider} does not serve a reviewable diff: its API returns a list of changed files instead of a unified diff. Review this pull request locally, or use a forge that serves diffs.` |
| The number does not exist | `Pull request #123 was not found in {repo}.` |
| The token cannot read it (401/403) | `No permission to read pull request #123 in {repo}. Check the token configured for {provider} (gitpr --init).` |
| Any other error reading the pull request | `Could not read pull request #123: {error}` |
| It is closed or merged | `Pull request #123 is not open (state: closed). Only open pull requests can be reviewed.` |
| The diff could not be fetched | `Could not fetch the diff of pull request #123: {error}` |
| GitLab truncated the diff | `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` |
| The diff came back empty | `Pull request #123 has no diff to review.` |
| It came back as a file summary | `{provider} returned a file summary instead of a diff for pull request #123. It cannot be reviewed.` |
| Every file matched the smart excludes | `Every file of pull request #123 matches the smart excludes — nothing left to review.` |
| The model returned nothing usable | `The AI returned no review for pull request #123.` |
| The comment could not be posted | The forge's `ScmProviderError` message, exit 1, no report written (§7) |

The open states across the supported forges — GitHub `open`, GitLab `opened`, Azure `active`, Bitbucket `OPEN` — are compared case-folded, so one check covers them all. A provider that reports no state at all is let through rather than refused over a field it never promised.

### 6.3 Warnings

Warnings are things the user should know that did not stop the run. They are collected in the result's `warnings` list and printed on the terminal as `⚠️  {warning}` (yellow) after the run succeeds. They are **not** published inside the comment — the comment body is only the annotated alerts, the AI review and the footer (§7). Forge-resolution warnings are printed as soon as settings are resolved, before the pipeline.

| Warning | When |
| --- | --- |
| `{path} does not match its own checksum and was applied anyway because GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH is off.` | A baseline file with a divergent checksum was applied because the guard is disabled (§4.2) |
| `{count} file(s) skipped by the smart excludes: {files}` | The filter dropped at least one file |
| `Large diff: processed in {count} batches (map-reduce).` | The diff is big enough for the engine to split it |
| `Review published as a comment on pull request #123.` | `--post-comment` posted the comment successfully |
| Warnings from the forge resolution (for example, an unrecognised host falling back to GitHub) | Printed while the forge is resolved; repeated on every run until `gitpr --init` records an override |

The batch count is asked of the chunker rather than observed from the engine's terminal line, because the MCP tool has no terminal to read it from. A chunker that fails to answer is not a failure: the warning is a courtesy and never the reason a run dies.

### 6.4 A Failed Run Writes Nothing

Any failure exits with code 1, prints the reason to stderr, and writes **no report** — a `.txt` on disk means a review exists, and "the review failed" is never allowed to look like "the review found nothing". The command also never retries: the pipeline raises before the engine, so there is no second call to pay for. A failed comment follows the same rule: the error propagates before the report is rendered, so the `.txt` is not written either (§7).

---

## 7. Publishing — `--post-comment`

With `--post-comment`, the review is posted as a comment on the pull request itself. It is one comment, created after the review succeeded and the linter has run, and it is **always a new comment** — an earlier review by the same tool is left where it is, because overwriting a comment somebody may have replied to is not this command's decision to make.

The body is composed from the annotated linter alerts and the AI review by the same `compose_review_content` the local review uses, plus a footer:

```markdown
## 🚨 Local Static Analysis Alerts (YAML Rules)

- [new] 🚨 console.log usage detected in app.js (Line 42)

---

## 🤖 AI Code Review

…

---

*Automated review by GitPR 1.10.1 — AI provider: Gemini. AI-generated content: verify before acting on it.*
```

The footer exists because the comment lands on **someone else's** pull request: a reader who never ran the command has no other way to know a model wrote it. Its version is the installed `__version__`, the provider name is capitalized (`gemini` becomes `Gemini`), and the sentence is localized like every other GitPR message. The alert lines carry the `[status]` baseline prefix when the gate classified them (§4.3).

The comment is **not** the whole report. Only the annotated alerts, the review and the footer are published; the rest exists only in the `.txt`:

| Report-only content | Why it is not in the comment |
| --- | --- |
| `## ⚡ Risk Assessment` | Computed on the CLI side and passed only to the report renderer (§5) |
| `🧾 Baseline: {counts}` line | Printed by the CLI and prefixed (in bold) to the `.txt` risk section (§4.3) |
| Warnings (`⚠️  {warning}`) | Printed on the terminal only (§6.3) |
| `🧭 Policy: {name}@{version}` | Printed on the terminal only (§4.1) |

Closing that gap would be a change to the comment builder, not to this documentation; this note describes the behavior as it is today.

No commit SHA appears anywhere in it. The forge result carries none, and inventing one on a public comment would be worse than omitting it.

If the review fails, nothing is posted — the comment exists only downstream of a review that produced something. If the *comment* fails (a token that can read but not write), the `ScmProviderError` propagates, the CLI prints `❌ {exc}` on stderr and exits 1, and — because the report is rendered only after `review_remote_pr` returns — no `.txt` is written: the review stays in the cache but was neither published nor saved.

---

## 8. Skill Template — `.gitpr.review.md`

The remote review uses the same system instruction as the local one: `.gitpr.review.md` (persona and review focus), downloaded by `gitpr --skill` — language-aware and never overwriting an existing file. When the file is found, the run prints `🧠 File {file} (Skill) found and loaded!`; with no `.gitpr.review.md`, the legacy `.gitpr.md` in `.gitpr/skill/` is used as fallback, and with neither the engine falls back to its built-in reviewer persona. While a policy pack is active, the pack's review context is appended to the skill instruction (§4.1), and the deterministic risk context is appended too (§5.2). There is no remote-specific skill type; a review that read differently depending on where the diff came from would defeat the point of sharing the engine.

---

## 9. MCP Integration

`review_remote_pr` is the 14th MCP tool and is **read-only**: it reviews an open pull request and returns the review and the linter alerts, and it has no way to publish anything. There is no `post_comment` argument, on purpose — a tool an agent calls on its own must not be able to write to somebody's pull request.

```json
{"status": "success", "pr_number": 123, "pr_url": "…", "head_branch": "feature/login",
 "base_branch": "main", "origin": "remote_pr", "linter": {…}, "warnings": [], "review": "…"}
```

Unlike the CLI it writes no `.txt` — MCP tools do not write artefacts — and it resolves the forge itself, so a repository with no forge configured answers with a JSON error naming `gitpr --init` instead of a terminal message: `Remote repository not identified. Run 'gitpr --init' to configure the SCM forge.` or `No {provider} token is configured for this repository. Run 'gitpr --init' here to add one.` A non-numeric `pr_number` answers `'{pr_number}' is not a pull request number.` The status is `error` with a `message` for every rejection in §6.2; the baseline gate still runs inside the use case, and its errors come back as error JSON. The MCP tool does not run the CLI's policy resolution step, so it prints no `🧭 Policy:` line. The `linter` payload carries the `[status]` annotations when the gate classified the alerts, and the terminal lines of §6.1 are never printed. See the [MCP Integration documentation](mcp-integration.md).

---

## 10. Environment Variables

The remote review introduces **no dedicated variable**. It reads what the rest of the CLI reads:

- The forge comes from `scm.provider` in `.gitpr/conf/gitpr.config.yml` → detection from the origin remote (`gitlab`, `bitbucket`, `dev.azure.com`/`visualstudio.com`, `github`; a host that names no forge falls back to `github` with a warning on every run until `gitpr --init` records an override) → `github`.
- The token comes from the slot of the chosen forge, with the raw `GITPR_SCM_TOKEN` tried first for every forge. The retired legacy names (`GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN_ENCRYPTED`, `GITPR_SCM_BASE_URL`) are migrated once into the slot of the forge they name; no reader uses them anymore.

| Variable | Purpose |
| --- | --- |
| `GITHUB_TOKEN_ENCRYPTED` / `GITLAB_TOKEN_ENCRYPTED` / `BITBUCKET_TOKEN_ENCRYPTED` / `AZURE_DEVOPS_TOKEN_ENCRYPTED` | Per-forge token slot written by `gitpr --init` (Fernet-encrypted); a token of one forge never answers for another |
| `GITHUB_BASE_URL` / `GITLAB_BASE_URL` / `BITBUCKET_BASE_URL` / `AZURE_DEVOPS_BASE_URL` | API base URL per forge (self-hosted instances) |
| `GITPR_SCM_TOKEN` | Raw, global token tried first for every forge (CI/CD override) |
| `GITPR_SCM_ORGANIZATION` / `GITPR_SCM_PROJECT` | Azure DevOps organization and project (required by that provider) |
| `GITPR_SCM_USERNAME` | Bitbucket username (App Password = HTTP Basic) |
| `GITPR_SCM_PROVIDER` / `GITPR_SCM_TOKEN_ENCRYPTED` / `GITPR_SCM_BASE_URL` | Retired legacy names, migrated once into the slot of the forge they name (the migration never overwrites an existing slot) |
| `OUTPUT_FILE_NAME_REVIEW` | Name of the report (default `{branch}_{datetime}_PR_REVIEW.txt`, under `.gitpr/reports/review/`) |
| `DEFAULT_AI_PROVIDER` | AI engine used when `--provider` is not given |
| `GITPR_SKIP_SMART_EXCLUDES` | Disables the smart-excludes filter, local or remote |
| `GITPR_BASELINE_ENABLED` | `true` by default; `false` skips the baseline gate entirely |
| `GITPR_BASELINE_PATH` | Baseline file path (default `.gitpr/baseline.json`, relative to the repository root) |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` by default; a divergent checksum makes the baseline unusable, off applies it with a warning |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` by default; `false` ignores `.gitpr/baseline.overrides.yml` |
| `GITPR_POLICY_ENABLED` | `true` by default; `false` stops following the active policy pack |
| `GITPR_POLICY_CONTEXT_MAX_CHARACTERS` | Cap on the policy context appended to the review skill |
| `GITPR_RISK_INCLUDE_IN_REVIEW` | `true` by default; `false` disables the risk section in the report and the risk context in the prompt |
| `GITPR_MAP_REDUCE_MAX_TOKENS` / `GITPR_MAP_REDUCE_MAX_TOKENS_<PROVIDER>` | Provider-specific map-reduce total budget (default 90,000) |
| `GITPR_MAP_REDUCE_MAX_PART_TOKENS` / `GITPR_MAP_REDUCE_MAX_PART_TOKENS_<PROVIDER>` | Provider-specific per-batch budget (default 50,000, capped at the total) |

---

## 11. Related Documentation

* [baseline-suppressions.md](baseline-suppressions.md) — the baseline gate, the statuses and the decisions behind it.
* [policy-packs.md](policy-packs.md) — the versioned policy manifest the remote review runs under.
* [risk-scoring.md](risk-scoring.md) — the deterministic risk score shown in the report.
* [scm-multiforge.md](scm-multiforge.md) — the multi-forge abstraction, per-forge credentials and the `--init` wizard.
* [map-reduce-diff.md](map-reduce-diff.md) — how huge diffs are split into batches.
* [code-review-ia.md](code-review-ia.md) — the local review modes that share this engine.
* [fix-command.md](fix-command.md) — what consumes the recorded diff of a review.
* [mcp-integration.md](mcp-integration.md) — the MCP server and the `review_remote_pr` tool.
* [smart-excludes.md](smart-excludes.md) — the exclusion patterns applied to the reviewed diff.
