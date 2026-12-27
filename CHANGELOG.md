# Changelog

## [1.10.1] - 2026-12-26

### Summary
This release adds native support for linking sub-issues and cleaning up GitHub Project boards, with an opt-in switch for sub-issues and support for parent issue links across repositories. Board removal is now paginated and sub-issue cleanup runs independently, and the automation waits for GitHub Projects to finish before removing sub-issues. Displayed text is now localized with enforced translation coverage, and new documentation covers sub-issue linking and project cleanup options.

### ✨ Features
- localize displayed text and enforce coverage ([c0cce58](https://github.com/gitpr-cli/gitpr/commit/c0cce58e9b1970f93323e3a293804c865878d890)) · 2026-12-26
- add opt-in sub-issue switch and cross-repo parent URLs ([db0b1c3](https://github.com/gitpr-cli/gitpr/commit/db0b1c36948cb97d7c2b3d90d4f4e8fe87de438a)) · 2026-12-25
- add native GitHub sub-issue linking and Project board cleanup ([07e67fb](https://github.com/gitpr-cli/gitpr/commit/07e67fb0d1428c6d62eef73f104c575852dfeea4)) — issue · [#350](https://github.com/gitpr-cli/gitpr/pull/350) · 2026-12-23

### 🐛 Fixes
- paginate board removal and decouple sub-issue cleanup ([e765050](https://github.com/gitpr-cli/gitpr/commit/e765050e64c7d572c6938f3ac195782d44bb50cb)) · 2026-12-24
- wait for GitHub Projects automation before cleaning up sub-issue ([bb7c35b](https://github.com/gitpr-cli/gitpr/commit/bb7c35bff5632353ce16b4e6fa4b0a172fca90a5)) — issue · [#351](https://github.com/gitpr-cli/gitpr/pull/351) · 2026-12-24

### 📚 Docs
- document sub-issue linking and project cleanup options ([52a1f2d](https://github.com/gitpr-cli/gitpr/commit/52a1f2da08bd59074bca277ed3dcc00a3c8b3578)) — issue · [#350](https://github.com/gitpr-cli/gitpr/pull/350) · 2026-12-23

**Contributors:** [@natanfiuza](https://github.com/natanfiuza), [@nicollasfigueredodelima](https://github.com/nicollasfigueredodelima)

## [1.10.0] - 2026-12-20

### Summary
This release expands issue management by allowing issues to be created retroactively from existing pull requests and supporting issue transfers across repositories. Issue creation output now includes a documentation link to learn more. Badge rendering has been migrated to BadgeForge, and a new status report has been published. The release also includes a version bump to 1.9.0.

### ✨ Features
- add learn more doc link to issue creation output ([305c15e](https://github.com/gitpr-cli/gitpr/commit/305c15ec37f9939268b81711443938685b5779c4)) · 2026-12-20
- create retroactive issues from existing pull requests ([86af6ed](https://github.com/gitpr-cli/gitpr/commit/86af6edb110e3c3086a9e21dd46332abe31fb175)) · 2026-12-20
- add cross-repository issue transfer support ([a68aa7d](https://github.com/gitpr-cli/gitpr/commit/a68aa7db5d6ada3858e63ca81578a3c33dacba9a)) · 2026-12-19
- migrate badge rendering from shields.io to BadgeForge ([78ed60c](https://github.com/gitpr-cli/gitpr/commit/78ed60cfedf722b5eb78d7900248ed36b37db8ba)) · [#339](https://github.com/gitpr-cli/gitpr/pull/339) · 2026-11-20

### 📚 Docs
- add status report v0.0.26 ([6c7cd90](https://github.com/gitpr-cli/gitpr/commit/6c7cd90d09fd8546bf24975e88f05fe0b624e86f)) · [#337](https://github.com/gitpr-cli/gitpr/pull/337) · 2026-11-15

### 🔧 Chores
- bump version to 1.9.0 ([3aee652](https://github.com/gitpr-cli/gitpr/commit/3aee65205927af8ebb690ef2297696a8e0f2357b)) · [#336](https://github.com/gitpr-cli/gitpr/pull/336) · 2026-11-15

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.9.0] - 2026-11-15

### Summary
This release adds Portuguese (Portugal) localization to the VS Code extension and introduces support for GitHub Enterprise remote URLs, improving the experience for international users and enterprise teams. Translation coverage is now enforced more consistently, and new documentation parity checks help keep project configuration guidance aligned. The release is version 1.8.0, with version references updated for consistency.

### ✨ Features
- add pt-pt l10n for VSCode extension ([5b44c0b](https://github.com/gitpr-cli/gitpr/commit/5b44c0bca2e07c024620bbc9b8172971db481967)) · 2026-11-15

### 🐛 Fixes
- parse GitHub Enterprise remote URLs in parse_repo_ref ([5bbb499](https://github.com/gitpr-cli/gitpr/commit/5bbb49936bf2621769d05434e02b1e129177204c)) · 2026-11-15

### 📚 Docs
- align current version 1.8.0 in CLAUDE.md and GEMINI.md ([9ad079d](https://github.com/gitpr-cli/gitpr/commit/9ad079de2e468fd11a4c421e05d1b4c2c78714c8)) · 2026-11-15

### 🔧 Chores
- bump version to 1.8.0 ([92605b9](https://github.com/gitpr-cli/gitpr/commit/92605b928a57a918dbd3092d5c509c7ebd6af53f)) · [#325](https://github.com/gitpr-cli/gitpr/pull/325) · 2026-11-14

### 📦 Other Changes
- add scm multiforge docs parity assertions ([af5fad0](https://github.com/gitpr-cli/gitpr/commit/af5fad0637716f0c296f171bd74d4b67f25f1dca)) · 2026-11-15
- remove en-only exemption from translation parity ([5eed732](https://github.com/gitpr-cli/gitpr/commit/5eed7329487d8398827394aafb75f0384de18d10)) · 2026-11-15
- add project config seed docs parity tests ([47f506d](https://github.com/gitpr-cli/gitpr/commit/47f506de00dae6f8ffbf0aabb854ff97d7d4fcac)) · 2026-11-15

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.8.0] - 2026-11-14

### Summary
Version 1.8.0 improves usability, documentation, and setup workflows. It adds a warning when a repository remote does not match a known forge, introduces per-provider token thresholds for map-reduce workflows, and adjusts the Windows headless flow to avoid the internet check. Documentation updates cover the dashboard charts tab, localized metrics charts for token trends and latency, marketplace publishing and credentials setup, update-check migration, and per-repository source-control provisioning guidance, with added translation and parity checks. The release also removes an outdated provider reference from an earlier report and refreshes the changelog and version information.

### ✨ Features
- warn when origin remote names no known forge ([c3da6ba](https://github.com/gitpr-cli/gitpr/commit/c3da6ba5e9a576c25e7838f17ea0651233f29b77)) · 2026-11-14
- add per-provider map-reduce token thresholds ([c7d95d7](https://github.com/gitpr-cli/gitpr/commit/c7d95d79a3f6822df47706cfabf676a7efdfb8ff)) · 2026-11-12
- add marketplace credentials setup wizard script ([a9544f3](https://github.com/gitpr-cli/gitpr/commit/a9544f3c19a2e971db251ca83790445f47cc5682)) · 2026-11-11

### 📚 Docs
- document dashboard charts tab and add translation parity guard ([0f2f0d4](https://github.com/gitpr-cli/gitpr/commit/0f2f0d40de0c9d8c4ae90b4c0e903740e54b06c0)) · 2026-11-14
- remove Anthropic Claude provider reference from v0.0.24 report ([faeecb8](https://github.com/gitpr-cli/gitpr/commit/faeecb82202615a57781bdcb2503a75717deaeb3)) · 2026-11-12
- sync token trend and latency charts in localized metrics docs ([0b3b899](https://github.com/gitpr-cli/gitpr/commit/0b3b89901dc7077a33a00636420dd941a66e4e9c)) · 2026-11-12
- translate marketplace publishing guide and add parity tests ([6b47f04](https://github.com/gitpr-cli/gitpr/commit/6b47f042fe72bcd494133bbcfced19e352e99f11)) · 2026-11-10
- document per-repo SCM provisioning migration note and ADR-0020 ([05df908](https://github.com/gitpr-cli/gitpr/commit/05df908970021113ed9179a5bfbaa2f1ff4939ae)) · 2026-11-10
- update changelog ([6d1f1dc](https://github.com/gitpr-cli/gitpr/commit/6d1f1dc89bbe7a17d84595beabdbb745531c3ae9)) · [#309](https://github.com/gitpr-cli/gitpr/pull/309) · 2026-11-10

### 🔧 Chores
- bump version to 1.7.0 and lang to v0.0.42 ([2354a30](https://github.com/gitpr-cli/gitpr/commit/2354a3085fa76e9195b469fda68816d557a639f5)) · 2026-11-10

### 📦 Other Changes
- skip headless flow on win32 and mock internet check ([3d80bb1](https://github.com/gitpr-cli/gitpr/commit/3d80bb1fc6656994705c05c7dc27854e3665fd3c)) · 2026-11-12
- add docs parity checks for update check migration ([77230b0](https://github.com/gitpr-cli/gitpr/commit/77230b04877b9c35c775a3aa69f7ac8cc7f42a39)) · 2026-11-11

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.7.0] - 2026-11-10

### Summary
This release improves the dashboard with ASCII charts and tabbed navigation, making status information easier to scan. It adds support for binary extensions and more resilient handling of change groups, while separating extension release publishing from broader release steps and introducing a more granular marketplace gate. Project configuration gains a new floating-point option and token pricing fields, along with documentation for configuration seed segregation, language fallback, audit closures, and migration guidance. Documentation and release guidance were also updated to clarify unified checks, interactive breaking changes, and language declarations.

### ✨ Features
- add ASCII charts and tabbed navigation to dashboard ([07822f7](https://github.com/gitpr-cli/gitpr/commit/07822f7c2bc88dce9d069ae6cc997f1f44f3d5a4)) · 2026-11-10
- add binary extensions and defensive hunk collapse ([c1cddbb](https://github.com/gitpr-cli/gitpr/commit/c1cddbb15fbe60ad63053b21021ce4b899b4149c)) · 2026-11-09
- decouple extension VSIX GitHub release and implement granular marketplace gate ([3bcc6c9](https://github.com/gitpr-cli/gitpr/commit/3bcc6c97736900f67cd3882f8660d76ebbc7839f)) · 2026-11-09
- add float config kind and token pricing fields ([c5485dd](https://github.com/gitpr-cli/gitpr/commit/c5485dd07ee0ce387b596727a534b1ab1d60e4dc)) · 2026-11-08
- add language declaration to release skill front matter ([b277632](https://github.com/gitpr-cli/gitpr/commit/b277632c4dde7eed0bb184d729d927f56894a750)) · [#292](https://github.com/gitpr-cli/gitpr/pull/292) · 2026-11-07

### 📚 Docs
- formalize project configuration seed segregation in ADR 0019 ([98b23cc](https://github.com/gitpr-cli/gitpr/commit/98b23cc3ed97b2e6283bdf7be1f64806527754ee)) · 2026-11-10
- formalize documentation site language fallback contract in ADR 0017 ([80378b0](https://github.com/gitpr-cli/gitpr/commit/80378b05835ad62caeb16ac0cf7d5ec8352a6819)) · 2026-11-10
- document unified check migration in action.yml ([7bd6678](https://github.com/gitpr-cli/gitpr/commit/7bd6678cd7b8de1d99480277f36b6d7fcf8ebe5e)) · 2026-11-09
- document audit and formal closure of config tui debts ([8886976](https://github.com/gitpr-cli/gitpr/commit/8886976cef6799a6c466b9c0ec90d2a6b274c31c)) · 2026-11-09
- document audit and formal closure of smart excludes config tui item ([a7c316a](https://github.com/gitpr-cli/gitpr/commit/a7c316a4b7912f91727f49df35bf38f89ed54511)) · 2026-11-09
- document interactive commit breaking change migration note ([1995213](https://github.com/gitpr-cli/gitpr/commit/1995213d1e0fc27752c09d49d7c9806ec8a7bc4d)) · 2026-11-09
- document project config seed migration and CI/monorepo opt-out ([7cf4ac8](https://github.com/gitpr-cli/gitpr/commit/7cf4ac830cc9860b343412fd2a90e277cac0ea01)) · 2026-11-09
- add project status report v0.0.23 ([00d5644](https://github.com/gitpr-cli/gitpr/commit/00d564416f40d4635e5bd9622a06e4845f5310a8)) · [#293](https://github.com/gitpr-cli/gitpr/pull/293) · 2026-11-08

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.6.0] - 2026-11-07

### Summary
This release improves configuration management and issue automation, including source-control settings scoped per repository and platform, along with automatic issue closing support across multiple forges. The commit experience is now safer in environments without an interactive terminal, while review suggestions now consider files both with and without authorship history. New capabilities let projects seed their configuration files, add token trend and latency charts, and configure smart exclusions through a dedicated interface with per-project overrides and centralized defaults. Help and documentation also improved, with language-aware links, clearer direction to the issue autoclose documentation, collapsed binary hunks, and broader smart exclusions. Extension publishing was hardened with marketplace metadata, and the version was bumped to 1.6.0.

### ⚠️ Breaking Changes
- **Composite Action (`action.yml`)**: Modern versions run the unified `gitpr check` pipeline producing SARIF 2.1.0/JSON/JUnit artifacts instead of legacy `*_PR_FULLREVIEW.txt` text files. See the migration guide in [`docs/check-ci.md`](docs/check-ci.md#7-migration-guide) and [ADR-0011](docs/adr/0011-action-unified-check-migration.md).

### ✨ Features
- scope SCM forge settings per repository and forge ([ee012fa](https://github.com/gitpr-cli/gitpr/commit/ee012fa51c1b8b353f58ebb61dbb9a337e1538d6)) · 2026-11-07
- add multiforge issue autoclose support ([fe35c96](https://github.com/gitpr-cli/gitpr/commit/fe35c969b150f2f1c3127ec7f38409bae7c5c115)) · 2026-11-07
- track files with and without blame in reviewer suggestions ([405dc7c](https://github.com/gitpr-cli/gitpr/commit/405dc7c1114f2854e02127ae91906ef0b6f4d862)) · 2026-11-05
- add seed command for project configuration files ([d934f21](https://github.com/gitpr-cli/gitpr/commit/d934f2142160592b5f5b3a050eb3309e10d14e58)) · 2026-11-05
- add token trend and latency histogram charts ([67a9e77](https://github.com/gitpr-cli/gitpr/commit/67a9e77d1a388dad9ce297beeb69422382144a98)) · 2026-11-05
- add locale-aware docs site links in help screens ([ffa9b9e](https://github.com/gitpr-cli/gitpr/commit/ffa9b9e55ad11b61e43e79eb4f4513f2ae134be1)) · 2026-11-05
- collapse binary hunks and expand smart excludes ([988dbbc](https://github.com/gitpr-cli/gitpr/commit/988dbbc6dbe0da4ae76c87fa1350e0325f4178b4)) · 2026-11-05
- add check config category and centralize defaults ([74f8c38](https://github.com/gitpr-cli/gitpr/commit/74f8c38478d2bef4dcf8065d6ab3fdaf269de713)) · 2026-11-05
- add Smart Excludes config TUI with project overrides ([b3e547d](https://github.com/gitpr-cli/gitpr/commit/b3e547dfdc7e9ae18980df9131e81b25fea455be)) · 2026-11-04

### 🐛 Fixes
- avoid interactive commit TUI without a TTY ([869e2a1](https://github.com/gitpr-cli/gitpr/commit/869e2a18811d21ab328654b4f17f450d2a5fa181)) · 2026-11-06
- stabilize commit app headless test flow ([f57e869](https://github.com/gitpr-cli/gitpr/commit/f57e869a84a197bf5ca41f7c9708be3b88bee677)) · 2026-11-05
- point close-issue help links to autoclose docs ([a33bbbb](https://github.com/gitpr-cli/gitpr/commit/a33bbbb1b6f1f2fa39fb4b8f15b59d006adc3339)) · 2026-11-04

### 📚 Docs
- document action.yml contract break and migration in ADR-0011 · 2026-11-09
- add project status report v0.0.22 ([4723bd5](https://github.com/gitpr-cli/gitpr/commit/4723bd59d86696554a4303e052171b88bdb7b96d)) · 2026-11-04

### 🔧 Chores
- bump version to 1.6.0 and lang to v0.0.41 ([fedebfd](https://github.com/gitpr-cli/gitpr/commit/fedebfdba72772f9ccad8b4ee223539862846d4b)) · 2026-11-07

### 📦 Other Changes
- harden extension publish workflow and add marketplace metadata ([613af18](https://github.com/gitpr-cli/gitpr/commit/613af1800edeac8fa624f1ce0102a5e3eb583a14)) · 2026-11-05
- add docs parity tests for check ci migration ([d1a06f3](https://github.com/gitpr-cli/gitpr/commit/d1a06f3ca96acdad2d2d107961f31e89aae09493)) · 2026-11-05

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.5.0] - 2026-11-03

### Summary
This 1.5.0 release introduces automatic issue closure: the system records the created GitHub issue, verifies whether the pull request should close it, and inserts the closing line into the pull request body exactly once, complete with dedicated configuration and metrics. It also boosts delivery reliability with version consistency across configuration and documentation, risk file path resolution, baseline exit code coverage, and a fix when reading missing legacy reviewers. Usability and internationalization enhancements were added, including subcommand help, translations of the technical pull request review documentation into European Portuguese, Spanish, and French, as well as newly translated help texts. The release also includes project-local base branch configuration for pull requests, status reports, automatic exit following a successful commit displaying its output, expanded secret ruleset detection coverage, and an automated PyPI release workflow. Finally, metrics export artifacts are no longer tracked and the version was bumped to 1.4.4.

### ✨ Features
- add issue autoclose metric ([857692c](https://github.com/gitpr-cli/gitpr/commit/857692cc4da1e463c51209f8c2dcc3eb32d411bb)) · 2026-11-03
- add issue autoclose configuration ([18d4e4c](https://github.com/gitpr-cli/gitpr/commit/18d4e4cb8678384005755f82c648a1815c9d61cc)) · 2026-11-03
- wire issue autoclose into the PR flow ([cd9f721](https://github.com/gitpr-cli/gitpr/commit/cd9f7213de18ac21158fdd0ca9f6c00fd88cc2ea)) · 2026-11-02
- insert closing line into PR body once ([cc59bdb](https://github.com/gitpr-cli/gitpr/commit/cc59bdbece526b6b871532d5ece10ceab5c1b60b)) · 2026-11-02
- resolve whether a pull request should close the recorded issue ([499c003](https://github.com/gitpr-cli/gitpr/commit/499c003944ffb0a5246cafb1d5df8fb008a25a78)) · 2026-11-02
- record created GitHub issue for automatic closure ([4309268](https://github.com/gitpr-cli/gitpr/commit/4309268349152c75efa4ebe469594bbb47ec2344)) · 2026-11-02
- add issue readback and local issue registry ([7287251](https://github.com/gitpr-cli/gitpr/commit/7287251788416ac65d34b159f0e704d0408d2439)) · 2026-11-02
- extend secret ruleset detection coverage ([9dd149a](https://github.com/gitpr-cli/gitpr/commit/9dd149a0650dc4b94014266415bc9fd43d807408)) · 2026-10-31
- add translations and translate MCP help ([96526b9](https://github.com/gitpr-cli/gitpr/commit/96526b970fa8af217356a32ed0227186e4125ea1)) — i18n · 2026-10-30
- add project-local PR base branch config ([2eff88b](https://github.com/gitpr-cli/gitpr/commit/2eff88bf97306e95eb2719a17f32d29c22e01e10)) · 2026-10-30
- auto-exit after successful commit and show output ([709f4f8](https://github.com/gitpr-cli/gitpr/commit/709f4f801fcdd8b98d1b6c3a3a931fea4d141ef1)) · [#231](https://github.com/gitpr-cli/gitpr/pull/231) · 2026-10-29

### 🐛 Bug Fixes
- show subcommand help when -h precedes command ([ce52558](https://github.com/gitpr-cli/gitpr/commit/ce52558949281546788aa19833e7887f7fea6f34)) · 2026-11-01
- resolve risk file paths and cover baseline exit codes ([3e6f97a](https://github.com/gitpr-cli/gitpr/commit/3e6f97a5dfa118b35ec4ec22f2e883085a178f97)) · 2026-10-31
- correct get_git_diff mock patch target in tests ([90fd76c](https://github.com/gitpr-cli/gitpr/commit/90fd76ce526e13b7a4241479ddda3c639c7758d8)) · 2026-10-30

### 📚 Documentation
- document issue autoclose ([eca21e8](https://github.com/gitpr-cli/gitpr/commit/eca21e86d670b0d17d3ae0399903b2cca8ac8af2)) · 2026-11-03
- records investigation T0 of automatic issue closure ([5c7aa3d](https://github.com/gitpr-cli/gitpr/commit/5c7aa3d2cbc4129297e55a039f583d768abb43c0)) — specs · 2026-11-02
- translate review-pr technical documentation to PT-PT, ES and FR ([8cdd1fc](https://github.com/gitpr-cli/gitpr/commit/8cdd1fc1a820ebe54326f31c6d7acafc874b7649)) · 2026-10-31

### ♻️ Refactoring
- replace regex i18n key extraction with AST ([694a640](https://github.com/gitpr-cli/gitpr/commit/694a6401f1df9cc2fcac483446380a9e2630b38d)) · 2026-11-01
- handle legacy None reviewer read-back ([149fb49](https://github.com/gitpr-cli/gitpr/commit/149fb49190944c3e3ab7c187fdf92408de47f551)) · 2026-10-31

### 🔧 Chores
- untrack gitpr metrics export artifacts ([e4f455b](https://github.com/gitpr-cli/gitpr/commit/e4f455beb097ce327f80627934db2a4da497dee0)) · 2026-10-31
- bump version to 1.4.4 ([80cb849](https://github.com/gitpr-cli/gitpr/commit/80cb8496dd343f0e8cfe6c36e8b95399ab19a273)) · [#231](https://github.com/gitpr-cli/gitpr/pull/231) · 2026-10-29

### 📦 Other Changes
- enforce version SSOT consistency across config and docs ([ed7e888](https://github.com/gitpr-cli/gitpr/commit/ed7e8882b15662b794ab70a4491ce56cd3f91460)) · 2026-10-31
- add automated PyPI release workflow ([d401931](https://github.com/gitpr-cli/gitpr/commit/d401931f7226210a1629c921c784bcfb9f78859e)) · 2026-10-31
- add status report ([652e99c](https://github.com/gitpr-cli/gitpr/commit/652e99c4bf58a8202be6a1d0551bccfb174ce93a)) · 2026-10-29
- update status report ([c22a4dc](https://github.com/gitpr-cli/gitpr/commit/c22a4dcd6f94426a2e3615420ed8669edf7c1346)) · 2026-10-29

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.4.4] - 2026-10-29

### Summary
This release introduces an interactive terminal interface for creating commits, making the process more guided and accessible directly from the command line. Instead of relying on manual parameters, users can now compose and confirm their commits through a step-by-step experience right in the terminal. The change simplifies the daily workflow and reduces the chance of errors when recording changes to the repository.

### ✨ Features
- add interactive commit TUI for gitpr commit ([9bd2038](https://github.com/gitpr-cli/gitpr/commit/9bd203896456edcfa3cf79a0796eca6a010d97ce)) · 2026-10-29

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.4.3] - 2026-10-27

### Summary
This 1.4.3 release fixes the mandatory update gate missing a version published after the first check of the day. The PyPI answer used to be cached until local midnight, so a release published later that same day was never seen; the cache is now a rolling one-hour window and `gitpr -u`/`--update` always queries PyPI. The gate also covers subcommands when the run is interactive, while CI, pipes, hooks and the MCP server are never blocked. Remote pre-releases are ignored for stable installs, invalid remote versions are treated as unknown, and the skip switch now accepts only explicit true values.

### 🐛 Bug Fixes

- refresh the update cache on a one-hour rolling TTL instead of a local calendar date
- make `gitpr -u` bypass the cache and query PyPI on every invocation
- enforce the update gate for interactive subcommands (release, fix, review-pr, ...)
- ignore remote pre-releases for stable installs and treat invalid versions as unknown
- compare versions with PEP 440 and bound the PyPI fetch with `bounded_urlopen`
- write the update cache atomically and parse `GITPR_SKIP_UPDATE_CHECK` as a strict boolean

### 🔧 Chores

- bump version to 1.4.3

## [1.4.2] - 2026-10-27

### Summary
This 1.4.2 release fixes a silent failure when GitPR read the branch diff of a repository holding legacy non-UTF-8 (Latin-1) content. A single invalid byte killed the subprocess reader thread, the diff came back empty, and the run reported "no new code found" instead of the branch changes. Every git call captured as text now decodes as UTF-8 with replacement, and the pull request, review and commit flows now exit non-zero when the diff cannot be computed instead of pretending the branch is empty.

### 🐛 Bug Fixes
- decode git output as UTF-8 with replacement so legacy Latin-1 content no longer breaks the diff
- fail the pull request, review and commit flows when the diff cannot be computed

## [1.4.1] - 2026-10-18

### Summary
This 1.4.1 release brings a language pack update and a series of improvements focused on user experience and integration with development workflows. The merge process now displays a progress modal with localized messages, providing clear feedback on the operation's status. Context loading has been made more robust: corrupted artifacts no longer cause failures and are automatically discarded. A VS Code extension and new MCP tools for checking and publishing pull requests have also been added, expanding editor integration capabilities. For teams using continuous integration, there is a new unified check command that generates reports in multiple formats, making it easier for different tools to consume the results. Finally, the changelog documentation has been updated to reflect these changes.

### ✨ Features
- add merge progress modal with i18n feedback ([8557125](https://github.com/gitpr-cli/gitpr/commit/8557125561bf1baab3b380b4bdae8a8b19db5f0d)) · 2026-10-18
- add VS Code extension and MCP check/publish tools ([b6382b5](https://github.com/gitpr-cli/gitpr/commit/b6382b5f7e05df162a99b6b0a9f27edfa558191f)) · 2026-10-16
- add gitpr check unified CI command with SARIF/JSON/JUnit output ([a50f21c](https://github.com/gitpr-cli/gitpr/commit/a50f21c835a717a9933138939356b93634f42a5f)) · 2026-10-15

### 🐛 Bug Fixes
- strip corrupted PR skill artifact when loading context ([525a1ec](https://github.com/gitpr-cli/gitpr/commit/525a1ecf8309f8888fdb055ab76da9455e860176)) · 2026-10-17

### 📚 Documentation
- update changelog file ([fc9d400](https://github.com/gitpr-cli/gitpr/commit/fc9d4007cf61c02195ec837bb6024d1d06f874fb)) · 2026-10-12

### 🔧 Chores
- bump version to 1.4.1 and lang to v0.0.35 ([46c25c1](https://github.com/gitpr-cli/gitpr/commit/46c25c137b0a71c33cdccdbf650a0c20077564ff)) · 2026-10-18

### 📦 Other Changes
- update changelog file ([1abb1b5](https://github.com/gitpr-cli/gitpr/commit/1abb1b5cde042025174407edb534a4ee0aaed601)) · 2026-10-12

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.4.0] - 2026-10-12

### Summary
This release marks version 1.4.0 and brings significant improvements for reviewing and tracking code changes. You can now persistently suppress known warnings across both the CLI and review workflows, and apply configurable policy packs with multi-language support. Risk evaluation for changes and reviews is now deterministic, delivering consistent and predictable results, while a new mentoring mode helps explain code reviews in a more educational style, ideal for early-career developers. Telemetry history has been migrated to a more robust and reliable local storage, and release notes are now linked and anchored to the changelog, making it easier to track what has changed. The documentation has also been updated to reflect all these new features.

### ✨ Features
- add baseline suppressions with CLI, MCP and PR support ([8450186](https://github.com/gitpr-cli/gitpr/commit/84501867ef98a7b44ead0495842665874cd376bf)) · 2026-10-10
- add policy packs with CLI, i18n and tests ([4d42d56](https://github.com/gitpr-cli/gitpr/commit/4d42d56736e857c91385ec49da1e98a79286a12d)) · 2026-10-10
- add deterministic risk scoring for diffs and reviews ([c46440f](https://github.com/gitpr-cli/gitpr/commit/c46440f9a0b94a8303dd69231cfd97a7de8c8227)) · 2026-10-08
- add junior mentor mode for code review explanations ([57c5140](https://github.com/gitpr-cli/gitpr/commit/57c51400bb3362f65ff2ed398df018b77a3a3569)) · 2026-10-07
- replace JSON telemetry with SQLite ledger ([811651f](https://github.com/gitpr-cli/gitpr/commit/811651f040b80db3250d91e377f4c1cb5f27ac59)) — metrics · 2026-09-29
- add linked release notes anchored on the changelog ([c561664](https://github.com/gitpr-cli/gitpr/commit/c561664916900e46e06eba920da558a810ba1b1b)) · 2026-09-23

### 📚 Documentation
- update docs files ([e1cfb11](https://github.com/gitpr-cli/gitpr/commit/e1cfb11bca4c420b76810d983c17869f5746fc20)) · 2026-10-09
- update docs files ([4380ce8](https://github.com/gitpr-cli/gitpr/commit/4380ce82818d84bec727f2bef98c9c446a596f89)) · 2026-09-24
- update docs files ([64a406f](https://github.com/gitpr-cli/gitpr/commit/64a406f4d02274d6f5576be9bc727ae644f768f1)) · 2026-09-24

### 🔧 Chores
- bump version to 1.4.0 and update lang/scripts versions ([af35270](https://github.com/gitpr-cli/gitpr/commit/af352702ff60abbf7b4ebc9f8c2ed574377611fa)) · 2026-10-12

**Contributors:** [@natanfiuza](https://github.com/natanfiuza)

## [1.3.0] - 2026-09-23

### SUmmary
This release significantly expands the features supporting the pull request workflow and code quality. Commands have been added that automatically generate AI-powered test suites, break changes into atomic commits, and provide a reviewer guide, in addition to strengthening security with static analysis checks and secret detection built into the linter. The presentation experience is also improved, with an identification badge included in pull requests and READMEs, a guided demo tour based on recorded examples, and an automatic update tutorial. Finally, the documentation has been revised and updated to reflect all these new features.

### ✨ Features
- add reviewer guide explain command and PR section ([6138cf1](https://github.com/gitpr-cli/gitpr/commit/6138cf1e5fe2001fb4be89b604f564f188ff5612)) · 2026-09-23
- add AI-powered test suite generation command ([7d84daf](https://github.com/gitpr-cli/gitpr/commit/7d84daf7ff8a8d5acf924547297c10b259ce1fff)) · 2026-09-22
- add Semgrep, Gitleaks and Bandit SAST bridges ([a799664](https://github.com/gitpr-cli/gitpr/commit/a799664dd0e79b8b1d81dc7985afb035780001f3)) — linter · 2026-09-22
- add embedded secret scanning ruleset to linter ([47784a7](https://github.com/gitpr-cli/gitpr/commit/47784a751cab2bb673be481c0046461e0e287d4c)) · 2026-09-21
- add command to split changes into atomic commits ([c38aed2](https://github.com/gitpr-cli/gitpr/commit/c38aed23a30d02e41a1de1e49157dba86c89ece3)) — split · 2026-09-21
- add GitPR badge to PR bodies and README snippet ([69f41ec](https://github.com/gitpr-cli/gitpr/commit/69f41ecd7f7bf7228959bfc83460e6572404039f)) · 2026-09-19
- add gitpr demo guided tour over recorded examples ([da162d0](https://github.com/gitpr-cli/gitpr/commit/da162d0d705664b5a710adf6b7d385b1fd7f22b3)) · 2026-09-18

### 📚 Documentation
- add auto update tutorial ([8920d13](https://github.com/gitpr-cli/gitpr/commit/8920d13e1bd58c80ac9c35ad7c2d2df4c0b1844d)) · 2026-09-18
- update docs files ([4218b5a](https://github.com/gitpr-cli/gitpr/commit/4218b5aae99adc6092315254b2090bf3e6084073)) · 2026-09-17

**Collaborators:** [@natanfiuza](https://github.com/natanfiuza)

## [1.2.0] - 2026-09-17

### Summary
This release consolidates version 1.1.0 and expands workflows with Git and pull requests, including remote PR review, suggestion of resolved reviewers for GitHub logins, publishing, tracking of existing PRs, and merging with success and failure states. It also adds secure patch correction with rollback, changelog generation, interactive configuration, installation wizard, support for multiple SCM providers, and MCP integration for editors. Internationalization has been expanded with translations, key adjustments, and text normalization, while metrics, telemetry, and export features offer greater visibility into usage, lint, blame, and hooks. There are security and stability improvements, such as prevention of injection into linters, limitation of network and DNS timeouts, correction of MCP server crashes, and more robust handling of files and append errors. Finally, the technical documentation has been updated, and the distribution now requires updates via PyPI, without binary release, in addition to cache cleanup and packaging adjustments.

### ✨ Features
- add review-pr command to review remote pull requests (a8a7770)
- add gitpr fix subcommand with safe patch apply and rollback (f4d5186)


### ⚡ Performance
- adiciona filtro smart para reduzir tokens da IA (f7ce5c0)

### 📚 Documentation
- update technical documentation (b9dd930)


### ♻️ Refactoring
- hide coauthor trailer from TUI (d65c175)
- format codebase for consistency (c67ab6a)
- remove unused FileStageScreen and update translations (4570646)
- centralize output path resolution (cae5be5)
- extract MCP prompts to template files (2c3fb5b)
- remove fallback pipenv e adiciona errors='replace' (aa675a7)

### 🔧 Chores
- remove pip and pypa caches committed by mistake (f5bed07)

**Contributors:** Nataniel Fiuza

## [1.1.0] - 2026-09-13

### Summary

This release significantly expands the GitPR assistant, adding editor integration, template‑based prompts, an interactive configuration and installation wizard, and terminal chat support with multiple providers, including Ollama. The pull‑request workflow has been reinforced with publishing, push, handling of existing PRs, merging and suggested reviewers, while standardized issue generation and code archaeology have gained new screens and features. A global plugin system, map‑reduce processing for large diffs, smart filters and local/remote exclusions to reduce token usage, as well as metrics and telemetry with export and dashboard, have also been introduced. Multilingual experience has been expanded and fixed, with i18n key internationalization, translations for several languages, and consistency adjustments. Finally, security and reliability improvements include shell‑injection prevention, network and DNS limits, better handling of commits and errors, and the distribution now requires updates via PyPI, dropping binary releases.

### ✨ Features
- enforce mandatory update via PyPI and drop binary release (f108c4c)
- add interactive config TUI, usage log and i18n keys (bf9f1b9) — config


## [1.0.0] - 2026-09-10

### Summary
This version brings a wide range of new features focused on internationalization, supporting various version control providers and significant improvements to the user experience. Users can now take advantage of a global plugin system, integration with editors, a metrics and telemetry dashboard with data export, and automated workflows for publishing and merging pull requests. Large difference processing has been optimized with map reduction, and security has been strengthened with shell injection prevention and network time limits. The command-line interface has also been enhanced with interactive configuration wizards, multi-language support, and improvements in issue generation and commit messages.

### ✨ Features
- add gitpr release subcommand for changelog (b0e5d92)
- add suggested reviewers to PR flow (c7148ed)
- add multi-forge SCM providers, migrate tests, expand translations (dd2ecef)
- add i18n translations and enhance issue/blame skill loading (9a9affb)
- add metrics export (f78970c)
- add coauthor trailer to commits (4bf8e48)
- add external linter support and setup wizard (97e584a)
- add metrics export (397ba94)
- add status translations for languages (b0ac04d) — i18n
- handle PR merge success and failure states (600a6a1)
- add mcp tool cli flag (1cc4545)
- add CLI version option (8a1adb3)
- add project-local smart excludes (86194ef)
- add unstaged files handling and telemetry exports (d3129e3)
- add global plugin system (6210d97)
- add map-reduce for large diff processing (f91af9e)
- add map-reduce for large diff issue generation (15b01ed)
- add pull request merge flow (d8283dd)
- add option to push to existing PR (744fc15)
- add existing PR handling on publish (47a9004)
- enhance progress screen with initial status (3ff5820)
- add git push before PR publishing (886c835)
- add PR publisher with TUI and auto-commit (02aa34e)
- add docs smart excludes (9a297d3)
- add i18n and automatic hook sync (6743691)
- add metrics for linter, blame, and git hooks (f509662)
- add i18n cache, sync script, and expanded translations (26c2628)
- track AI call duration and enhance metrics dashboard (1e1bfdc)
- add repo-scoped metrics dashboard and token reauth (08ba813)
- add metrics and telemetry system with CSV export and TUI dashboard (7876914)
- add MCP Tool Annotations and template-based prompts (5efd7cb)
- add adaptive speed to spinner and expand thinking words (5e3b3dc)
- add MCP prompts for common GitPR workflows (bb8287d)
- add interactive setup wizard (--install) (d69fa13)
- add MCP config installer and Claude Code support (b42ce80)
- add MCP server integration for editor support (9a25d81)
- add map-reduce, remote smart excludes, and --pre-save flag (67b300d)
- add interactive chat TUI, --lang flag, and Ollama support (d6fca4f)
- internacionaliza skills, spinner e documentação (bf46833)
- adds support for the Ollama provider (1655b95)
- adota inglês como idioma padrão e implementa i18n com  es, fr, pt_pt (f4c718c)
- implementa internacionalização com suporte a pt-BR e en-US (a1d6692)
- adiciona spinner animado com braille e palavras de pensamento (c9cdbf9)
- adiciona suporte a múltiplos repositórios no cache (9dc242c)
- adiciona ajuda contextual e documentação técnica (ad72ca2)
- adiciona motor triplo de contexto para criação de issues (ce86bcb)
- atualiza pyproject.toml (4844eb7)
- adiciona geração de issues padronizadas com TUI e integração GitHub (c76f9ae)
- adiciona geração de issues padronizadas com TUI e integração GitHub (cd458b8)
- adiciona módulo de arqueologia de código com git blame (ad4f3f4)
- adiciona suporte a PyPI e aviso de atualização (4118639)
- prepara projeto para distribuicao no PyPI (38e2e37)
- adiciona alerta de arquivos não monitorados no git diff e documentação (e56ff7a)
- adiciona suporte multi-modelo e auditoria de arquivos completos (dc1fba1)
- adiciona modo de revisão de arquivo completo via --input (4a4f53b)

### Fixes
- silence CLI tool output and bound DNS resolution (681a7fa)
- prevent shell injection in linters and bound network timeouts (7324ff2)
- resume commit flow after linter --no-verify (3d2a63a)
- translate untranslated keys and normalize newlines (e2f0fa0) — i18n
- offload MCP tool handlers from the event loop to fix server hangs (9d4d58c)
- generate linter report only on violations (eebd507)
- make sync script extraction capture only the string literal (4dc5119) — i18n
- repair 51 mangled translation keys, prune dead keys, bump lang version to v0.0.16 (2ea73ce) — i18n
- improve git add error handling and file selection (4302b58)
- skip AI commit message on git-generated sources (merge, squash, amend) (827b77c)
- change thinking words delimiter to semicolon and sync translations (9db4a29)

### Performance
- adiciona filtro smart para reduzir tokens da IA (f7ce5c0)

### Docs
- update technical documentation (61226b3)
- update technical documentation: Suggested Reviewers (a645def)
- update technical documentation (ddc8fff)
- update technical documentation (1b090f2)
- update technical documentation (43ab597)
- change GEMINI.md and CLAUDE.md files (7ae8a5c)
- updates readme (77b63bc)
- updates pr desc reports (dfd7684)
- update technical documentation (a755237)
- add plan and completion report for i18n mangled keys cleanup (46c4f6b)
- update README.md (6ba6ccb)
- atualiza memória do projeto (9b00eda)
- document merge-source skip in git-hooks-locais docs (7e28aeb)
- add Claude memory index and pattern docs (8637209)
- add v0.0.6 status report and bump version to 0.0.31 (cb5bc77)
- enhance MCP prompts docs with template info and resources (e6f0556)
- finaliza traduções multilingues e adiciona plano de chat (f8f54a2)
- reestrutura documentação e destaca ajuda contextual (aaf7330)

### Refactoring
- hide coauthor trailer from TUI (d65c175)
- format codebase for consistency (c67ab6a)
- remove unused FileStageScreen and update translations (4570646)
- centralize output path resolution (cae5be5)
- extract MCP prompts to template files (2c3fb5b)
- remove fallback pipenv e adiciona errors='replace' (aa675a7)

### Chores
- update repo URL and localize issue prompts (fa4bac1)
- bump versions to 0.0.32 and v0.0.10 (4c0d05e)
- derive version from updater and update pt_PT (25e3103)
- update lang version and refine spinner output (5dad289)
- delete exported chat log files (60ea186)
- atualiza versão para 0.0.23 (1e2e752)
- atualiza versão para 0.0.18 e corrige empacotamento (d77132a)

### Other Changes
- guard against mangled keys and enforce language parity (9ca8146) — i18n
- Create other lenguages to plugins-system doc (52229a9)
- Add tokenizer.json (1560d4f)
- Adiciona lista Thinking Words (9485cd4)
- AJustes finais (38e62d4)
- Update to 0.0.14 (60fb15f)
- Retira índice de comantários (306dc11)
- Update linter-regras-customizadas.md (1689e6e)
- Remove arquivos desnecessários (b55df27)

**Contributors:** Nataniel Fiuza

---

## [Unreleased]

### Added
- **Multi-Forge SCM abstraction** (`src/infrastructure/scm/`): single `ScmProvider` interface over GitHub, GitLab, Bitbucket Cloud and Azure DevOps — pull requests, issues, diffs, comments, merges and connection checks behind one contract (`base.py`, `factory.py`, one provider module per forge).
- **`--init` flag**: Interactive SCM forge wizard (`core.run_scm_init_wizard()`) — detects the forge from the origin remote, validates the access token (`test_connection`, up to 3 attempts, 401 re-prompt) and persists configuration **only on success** (`GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN_ENCRYPTED` via Fernet, plus provider extras).
- **GitLab, Bitbucket Cloud and Azure DevOps providers**: PR create/check/update/merge, diff, comments, issue creation (Bitbucket requires the Issue Tracker enabled; Azure DevOps raises not-supported for issues — Work Items depend on the process template).
- **SCM configuration keys**: `GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN` (CI/raw), `GITPR_SCM_TOKEN_ENCRYPTED`, `GITPR_SCM_BASE_URL`, `GITPR_SCM_ORGANIZATION`, `GITPR_SCM_PROJECT`, `GITPR_SCM_USERNAME` in `DEFAULT_CONFIG`/`setup_environment`.

### Changed
- Providers now **raise** `ScmProviderError(provider, http_status, message)` instead of swallowing failures (`http_status` 0 = network); the legacy `(ok, data, status)` mapping lives at the UI call sites.
- Repository addressing goes through `parse_repo_ref()` → `RepoRef` (GitHub owner / GitLab namespace / Bitbucket workspace / Azure display-only `org/project`); the TUI publisher, the issues TUI and the direct publish flow resolve the provider from config.
- i18n dictionaries expanded to 675 keys per language (6 files).
- **Updates are now mandatory**: when a version newer than `__version__` is published on PyPI, the startup gate in `cli()` blocks the run, prints the `pip install --upgrade gitpr-cli` command and exits non-zero. `-u`/`--update` checks PyPI and prints the upgrade command **without installing anything**. The gate never fires in `--quiet`, `--hook` or `--mcp` mode, for `-u`/`--update`, for contextual help, or when the published version cannot be determined (offline).

### Deprecated
- `src/github_api.py` is now a deprecated shim delegating to `GitHubProvider` (same 4 signatures, same `(ok, data, status)` tuples, `DeprecationWarning`); no internal code imports it anymore.

### Removed
- **Standalone binary distribution**: the PyInstaller pipeline and its `gitpr.exe` release asset are gone. GitPR is distributed exclusively through PyPI (`pip install gitpr-cli`).
- **Hot-swap auto-updater**: `_perform_hot_swap()` in `src/updater.py`, the `is_compiled` branch, the `GITHUB_API_URL` release lookup and the `.old` cleanup block in `src/main.py` were deleted. The download had no timeout or checksum and the next run removed the `.old` backup unconditionally, making a truncated download unrecoverable. No fallback, flag or compatibility mode keeps the binary available.
- **Build tooling**: `gitpr.spec` and `icon.ico` deleted, `pyinstaller` dropped from the `Pipfile` dev-packages.
- **Documentation**: every reference to `gitpr.exe` as an install method or release artifact removed from the five README variants and `docs/` (ARCHITECTURE, auto-update, mcp-integration, version-markers, testar_sem_usar_pypi).

### Documentation
- [docs/plans/glossary-scm-multiforge.md](docs/plans/glossary-scm-multiforge.md) — canonical Multi-Forge vocabulary.
- [docs/plans/ADR-001-scm-abstraction.md](docs/plans/ADR-001-scm-abstraction.md) — decision record with the 10 approved deviations from the spec.

---

## [0.0.33] — 2026-08-09

### Added
- **PR Publisher TUI** (`gitpr` default): Interactive terminal interface to review, edit, and publish Pull Requests directly to GitHub via REST API. Includes title, body, and base branch editing with F1 help, F2 save, F3 publish, and Esc exit bindings.
- **`--no-publish` flag**: Generate PR description and save locally without opening the interactive editor.
- **`--no-edit` flag**: Skip the TUI entirely — auto-commit pending changes (with lint validation), auto-push, and publish directly to GitHub. Ideal for CI/CD pipelines.
- **`--base <branch>` flag**: Override the target branch for the Pull Request.
- **Auto-commit flow**: When `--no-edit` or F3 is used with uncommitted changes, GitPR runs the static linter, generates an AI commit message (Conventional Commits), confirms with the user, and executes `git commit` before publishing.
- **TUI commit dialogs**: `CommitConfirmScreen`, `FileStageScreen`, `CommitProgressScreen`, `CommitMessageScreen`, `LinterErrorScreen`, and `ErrorScreen` modals for a rich commit experience inside the terminal.
- **Unstaged files management**: At startup, GitPR checks for unstaged files and offers a `StageFilesApp` TUI modal to select, skip, or cancel before PR generation.
- **Existing PR handling**: When a PR already exists for the current branch, the TUI offers to push changes to the existing PR (updating its body via PATCH) or create a new one.
- **Auto-upstream on push**: When `git push` fails due to missing upstream, GitPR automatically retries with `--set-upstream origin <branch>`.
- **"Nothing to commit" detection**: Commit failures due to no staged changes are now treated as success — the flow continues to PR publication instead of erroring.
- **Merge flow**: After PR creation or update, GitPR can optionally merge the PR. Controlled by `GITPR_AUTO_MERGE` env var.
- **Centralized output paths**: All generated files now default to `.gitpr/reports/` organized by artifact type (`pr_desc/`, `review/`, `full_review/`, `file_review/`, `blame/`, `issue/`). Custom directory paths in `.env` are honored as-is for full backward compatibility.
- **`GITPR_AUTO_COMMIT`** env var: Skip commit confirmation prompt during auto-commit.
- **`GITPR_SKIP_LINT`** env var: Skip linter validation during auto-commit.
- **`GITPR_AUTO_STAGE`** env var: Automatically stage all unstaged files without showing the selection modal.
- **`GITPR_SKIP_UNSTAGED_CHECK`** env var: Skip the unstaged files check entirely at startup.
- **`GITPR_SHOW_LOGS`** env var: Control commit/push progress log display in the TUI.
- **`GITPR_AUTO_MERGE`** env var: Auto-merge PRs after creation/update without prompting.
- **Multi-language technical documentation**: `docs/pull-request-publication.md` in 5 languages (EN, PT-BR, PT-PT, ES, FR).
- **GitHub API module** (`src/github_api.py`): Shared functions for `create_pull_request()`, `update_pull_request()`, and `merge_pull_request()`.

### Changed
- **Default behavior**: Running `gitpr` now opens the TUI publisher by default (was: save file and exit).
- **Output directory**: Files now save to `.gitpr/reports/{type}/` by default instead of the project root. Backward compatible.
- **README**: Updated with PR publisher features, output directory structure, and documentation links in all 5 languages.

### Fixed
- `OSError: [Errno 9] Bad file descriptor` when Textual TUI calls `click.secho()` by adding `_with_real_stdout()` wrapper.
- PR body sent to GitHub now contains only the TextArea content — no wrapper or commit message prefix.
- Error screen modal sizing: capped at `max-height: 80%` with `overflow-y: auto` for large error outputs.

---

## [0.0.32] — 2026-08-06

### Added
- **i18n coverage expanded to 491 keys** (+44 from v0.0.31): Full synchronization of `__()` calls in `core.py`, `main.py`, and `linter_engine.py` with translation dictionaries. New `tests/sync_i18n.py` script to detect orphaned translation keys in any source file.
- **Smart Excludes for documentation files**: Pathspec filter now detects and excludes documentation files (`.md`, `.rst`, `.txt`) from diffs, with visual notification (`📄 {count} documentation file(s) excluded`) and documentation link.
- **Git Hooks auto-sync with versioning**: `__scripts_version__` (v0.0.1) independent version marker for hook scripts. Running `--installhooks` automatically checks and updates hooks when the remote version changes, with language-aware template download.
- **Metrics for Linter, Blame, and Git Hooks**: a single writer — `log_local_metric()`, reached through `log_command_metric()` — covers hook events, standalone linter runs, and code archaeology, all with duration, error counts, and repo-scope.
- **Cache i18n indexing**: AI response cache now includes the current language in the MD5 key, preventing collisions between responses generated in different languages.
- **Centralized versioning**: `__version__` and `__lang_version__` now derived exclusively from `src/updater.py` (single source of truth), eliminating duplication with `pyproject.toml`.
- **Architecture patterns memory index**: 14 documented patterns extracted from 36 task reports, covering cache, spinner, MCP, metrics, UI, versioning, and other subsystems.

### Changed
- **Language dictionaries**: `__lang_version__` updated to v0.0.10.
- **Test suite**: Expanded to 12 test files with 131 scenarios (100% pass rate).

---

## [0.0.31] — 2026-08-03

### Added
- **Dashboard TUI reformulated with repo-scope**: Isolated metrics by repository (`repo_filter`), asynchronous unlimited cache file scanning (`~/.gitpr/cache/prompts/`), visual overlay with `ProgressBar`, unified token totals per project, processed cache file tracking (`./.gitpr/metrics/{repo}/processed_cache.json`).
- **Wall-clock duration tracking**: `duration_ms` injected via `time.perf_counter()` in all LLM responses, persisted through cache, and displayed in the metrics dashboard.
- **Local export per project**: `gitpr --metrics --export` now generates CSV and JSON reports in the local project folder (`./.gitpr/metrics/export/`) filtered by the active repository.
- **GitHub Token auto-reauth on 401**: PAT validation via `GET /user`, pre-validation before TUI issues (`gitpr -is`), and graceful HTTP 401 recovery without losing drafts.
- **Quick Start in READMEs**: Installation instructions (`pip install gitpr-cli` and `gitpr --install`) added to all 5 language READMEs.
- **`GEMINI.md` guide**: Complete architectural guide, code conventions, command pipeline, and report patterns for Gemini-based development.

### Changed
- **Thinking Words delimiter**: Changed phrase separator from comma (`,`) to semicolon (`;`), allowing complex phrases with internal commas without breaking parsing.
- **Test suite**: 10 test files with 114 scenarios.

### Fixed
- **Dashboard F5 refresh**: Fixed duplicate column bug on refresh by using single-initialization (`_setup_columns()`).

---

## [0.0.30] — 2026-07-26

### Added
- **Metrics & Telemetry system** (`src/metrics.py`, `src/ui/metrics_app.py`): Local offline fire-and-forget event collection in `~/.gitpr/metrics/{owner}/{branch}/`. Each CLI command generates an async JSON event with timestamp, command, status, provider, tokens, duration, repo, and branch.
- **CSV/JSON export**: `gitpr --metrics --export` consolidates all unexported events with `click.progressbar()`, generating `gitpr_metrics_YYYY-MM-DD.csv` and `.json`.
- **Metrics purge**: `gitpr --metrics --purge` removes metrics files after user confirmation.
- **Dashboard TUI**: `gitpr --metrics --dashboard` opens an interactive Textual interface with DataTable (last 100 events), summary bar (totals, errors, tokens, top commands/providers), and F5/Esc bindings.
- **Git Hooks for telemetry**: `post-checkout`, `pre-push`, `post-merge` hooks for behavioral telemetry, installed via `--installhooks`.
- **`--install` flag**: Guided 4-step wizard that downloads skill templates, installs Git Hooks, configures MCP in editors, and validates API keys.
- **Expanded Thinking Words**: 263 entries per language (31 "Sussing" + 31 "Cerebrating" phrases added to the existing 201 entries).

### Changed
- **i18n expanded**: 447 translation keys per language (+83 from v0.0.29: 16 metrics CLI + 20 dashboard TUI + 47 incremental).
- **Language dictionaries**: `__lang_version__` updated to v0.0.8.
- **Code cleanup**: All comments and docstrings in `src/metrics.py`, `src/main.py`, and `src/ai_providers.py` translated to English.

### Fixed
- **Spinner flickering**: Replaced `ljust(70)` with ANSI `\033[K` (clear to end of line) to eliminate visual artifacts when switching from long to short phrases.

---

## [0.0.29] — 2026-07-25

### Added
- **MCP Prompts with templates**: 7 MCP prompts with content externalized into 35 template files (7 prompts × 5 languages) in `templates/gitpr.prompt.*.md`, with automatic language fallback.
- **MCP Tool Annotations**: All 10 MCP tools annotated with `readOnlyHint`, `destructiveHint`, and `idempotentHint` for better IDE integration (3 read-only, 7 with side effects).
- **MCP Prompt resources**: 8 new `prompt://` resources (7 templates + `prompt://list`) exposed via MCP server.
- **Expanded Thinking Words**: 201 entries per language (84 words + 117 phrases), with creative phrases merged from `words_happy.md`.
- **Adaptive spinner speed**: Long phrases (36+ characters) revealed faster (1 frame/letter, 0.04s) to display full text before switching words. Short words maintain original speed.

### Changed
- **MCP Resources**: Increased from 7 to 15 (skills + linter + prompts).
- **Documentation**: 110+ pages across 5 languages (+2 new topics: `mcp-prompts.md`, `mcp-annotations.md`).
- **Test suite**: 8 test files with 165+ scenarios.

---

## [0.0.28] — 2026-07-24

### Added
- **MCP Server integration** (`src/mcp_server.py`): GitPR now operates as an MCP (Model Context Protocol) server, exposing all AI capabilities as tools directly inside editors like VS Code, Cursor, and Claude Desktop — no terminal needed.
- **10 MCP Tools**: `get_git_context`, `analyze_diff`, `get_full_diff`, `generate_commit_message`, `review_code`, `full_review`, `generate_pr_description`, `run_linter`, `analyze_blame`, `generate_issue`.
- **7 MCP Resources**: Skill templates (`skill://pr`, `skill://commit`, etc.) + linter config (`linter://config`).
- **MCP Installer** (`gitpr-mcp --install`): Automatic configuration for 6 editors (VS Code, Cursor, Claude Code, Claude Desktop, Zed) with intelligent JSON merge — idempotent and safe.
- **`gitpr-mcp` entry point**: Dedicated console script registered in `pyproject.toml` for MCP transport.
- **`--mcp` flag**: Alias via main CLI (`gitpr --mcp`) to start the MCP server on stdio transport.
- **MCP output isolation**: Monkey-patching system that redirects all terminal output (banners, spinners, colors) to stderr, keeping stdout clean for the JSON-RPC 2.0 protocol.

### Changed
- **i18n expanded**: 364 translation keys per language (+42 MCP-related keys).
- **Test suite**: 8 test files with 160+ scenarios (new: `test_mcp_server.py` with 33 scenarios).

---

## [0.0.27] — 2026-07-19

### Added
- **Ollama provider support**: Local AI models via Ollama's OpenAI-compatible API, joining existing Gemini and DeepSeek providers.
- **Multi-language support**: 5 languages — en_us, pt_br, pt_pt, es_es, fr_fr — with automatic OS locale detection and English fallback.
- **Interactive Chat TUI** (`src/ui/chat_app.py`): Textual-based chat interface with branch-persistent memory (`src/chat_memory.py`), slash commands (`/explain`, `/tests`, `/optimize`, `/clear`), auto-patching (F5), diff reload (F2), and session export (F6).
- **Smart Excludes**: Remote pathspec filter (`gitpr.smart-excludes.json`) downloaded from GitHub with versioning (`SMART_EXCLUDES_VERSION`), excluding irrelevant files (lock files, build artifacts, binary assets) from diffs.
- **Pre-save debug flag** (`--pre-save`): Hidden flag that saves the complete AI payload (system instruction + prompt) in JSON before each AI call.
- **Contextual help**: `-h --flag` displays feature-specific documentation with language-aware GitHub links.
- **`--lang` flag**: Force interface language for the current execution without persisting the change.
- **`--provider` flag**: Force AI provider (`gemini`, `deepseek`, `ollama`) for the current execution.
- **Map-reduce for large diffs**: Automatic chunking when diff exceeds ~90k tokens, with safe split at `diff --git` boundaries, rate limiting (`time.sleep(1)`), and progress display.
- **CI/CD integration**: GitHub Actions workflow (`pr-review.yml`) and `action.yml` for external pipeline use.
- **Git Hooks**: `pre-commit` (linter) and `prepare-commit-msg` (AI message generation), installable via `--installhooks`.
- **Multi-language templates**: Skill templates (commit, PR, review, file review, blame, issue, linter) available in 5 languages.
- **Website**: [gitpr.natanfiuza.dev.br](https://gitpr.natanfiuza.dev.br/)

### Changed
- **Skills organization**: Templates migrated to `.gitpr/skill/` folder with `resolve_skill_path()` auto-migration from legacy root files.
- **Cache**: JSON cache now includes `repo` field for multi-project filtering.
- **Test suite**: 7 test files with 130+ scenarios.
- **Documentation**: 95+ pages across 5 languages (19 topics).

---

## [0.0.26] — 2026-07-18

### Added
- **Core CLI** (`src/main.py`, `src/core.py`): Click-based command routing for PR descriptions, commit messages, and code review using AI (Google Gemini + DeepSeek).
- **AI Providers** (`src/ai_providers.py`): Multi-model architecture with structured JSON output, temperature 0.0, and automatic fallback between providers.
- **Static Linter** (`src/linter_engine.py`): YAML-based regex rules for offline analysis of added lines in git diff.
- **Security** (`src/security.py`): Fernet encryption for API keys at rest.
- **Auto-Updater** (`src/updater.py`): Hot-swap binary updates from GitHub Releases with rollback capability.
- **Issue TUI** (`src/ui/issue_app.py`): Textual-based issue editor with 3 context engines (diff, history, blame), F1 help, F2 save, F3 publish to GitHub.
- **Blame Engine** (`src/blame_engine.py`): Code archaeology with git blame + AI, classifying commits as `ORIGIN` or `REFACTORING`.
- **i18n Engine** (`src/i18n.py`): Laravel-inspired `__()` function with named placeholders.
- **Spinner** (`src/spinner.py`): Animated braille spinner with thinking words during AI calls.
- **Cache** (`src/cache.py`): MD5-based local response cache to avoid redundant AI calls.
- **Skills system** (`--skill`): Downloadable AI system instruction templates from GitHub.

---

For versions prior to 0.0.26, see the [GitHub Releases page](https://github.com/gitpr-cli/gitpr.git/releases).
