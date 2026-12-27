# Plano Consolidado — Criação da Documentação Faltante dos Módulos (`relatorio_estado_v0.0.28`)

**Data:** 2026-12-27  
**Branch:** `develop_natan`  
**Origem:** Auditoria das 48 seções de *Módulos Implementados e Arquitetura de Arquivos* (`relatorio_estado_v0.0.28.md`) contra `docs/*.md`  
**Objetivo:** Criar os **5 tópicos** de documentação técnica faltantes em `docs/` (cada um nos **5 idiomas** exigidos pela suíte de paridade), atualizar os índices (`README*.md`, `ARCHITECTURE*.md`, relatório v0.0.28) e os cross-links nos docs existentes.

> **Revisão 2026-12-27 (rodada `/grill-with-docs`):** este arquivo foi reescrito para refletir o código, os testes e os sufixos reais do repositório. A versão anterior continha erros factuais (`.es.md`/`.fr.md` inexistentes, caminhos de teste inventados, ADR errado, contagens incorretas e descrições de mecanismo imprecisas). A tabela de discrepâncias está em `docs/survey/20261227_missing_module_docs_surveyfacts.md`. **Código e testes vencem** — nenhuma mudança em código ou templates foi feita.

---

## Decisões do grill (fechadas)

1. **Plano existente:** reescrever o conteúdo deste arquivo com o plano corrigido (em vez de criar um novo).
2. **Escopo:** 5 tópicos × 5 idiomas = **25 arquivos** em `docs/`, com os sufixos reais `.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`.
3. **Verdade:** código e testes vencem — os docs descrevem o comportamento verificado; as correções ficam registradas no survey; **nenhuma alteração em código/templates**.
4. **Índices:** README (5 idiomas), ARCHITECTURE (5 idiomas), relatório v0.0.28 e cross-links nos docs existentes (`version-markers.*`, `check-ci.*`, `linter-regras-customizadas.*`, 5 idiomas cada).

## Regras Globais para Todos os 5 Tópicos

1. **Paridade obrigatória nos 5 idiomas (`tests/unit/test_docs_translation_parity.py`, `_EN_ONLY = {}`):**
   - Criar simultaneamente:
     - `docs/<slug>.md` (inglês — mestre)
     - `docs/<slug>.pt_br.md`
     - `docs/<slug>.pt_pt.md`
     - `docs/<slug>.es_es.md`
     - `docs/<slug>.fr_fr.md`
   - A assinatura estrutural (headings `#`, linhas de tabela `|`, bullets `^\s*[-*]\s`, número de cercas ```) deve ser idêntica entre os 5 arquivos; conteúdo dentro de code fences é ignorado pelo teste.
   - Os 5 tópicos novos **não** entram em `_PARITY_EXCEPTIONS`; as 5 exceções existentes (`check-ci`, `git-hooks-locais`, `git-status`, `linter-regras-customizadas`, `mentor-mode`) precisam continuar divergindo (`test_parity_exceptions_are_still_real`).
2. **Links relativos válidos (`tests/test_doc_links.py` → `TestDocsRelativeLinks`):**
   - Todo link relativo em `docs/*.md` top-level deve existir em disco.
   - Nos docs traduzidos, links para outros docs apontam para o **arquivo traduzido** (`outro.<sufixo>.md`); links para ADRs/glossário apontam para o **mesmo arquivo** em todos os idiomas (ex.: `adr/0017-...md`, `plans/glossary-gitpr-secret-scanning.md`).
3. **Estilo:** H1 com emoji, parágrafo de abertura, `---`, seções `## N. Título` numeradas, tabelas, code fences e seção final `## N. Related Documentation` (traduzida nos demais idiomas, mesma quantidade de bullets).
4. **Índices (`README*.md`):**
   - Adicionar os 5 tópicos nos 5 arquivos `README.md`, `README.pt_br.md`, `README.pt_pt.md`, `README.es_es.md` e `README.fr_fr.md` (URLs `https://gitpr.natanfiuza.dev.br/docs/<slug>`, com `?lang=...` nas traduções).
   - `ARCHITECTURE.*` (5 idiomas): +5 bullets na lista `Detailed Documentation` em cada arquivo (mesma contagem; o teste de paridade cobre ARCHITECTURE).
5. **Validação final no `gitpr`:**
   - `PYTHONIOENCODING=utf-8 python -m pytest tests/unit/test_docs_translation_parity.py tests/test_doc_links.py -q`.
   - Nunca `git add`/`commit`/`push`.

---

## Módulos a Documentar (5 Tópicos)

### 1. §11 — Animated Spinner (`src/spinner.py`)
- **Arquivos:** `docs/animated-spinner.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`
- **Fontes de verdade verificadas:**
  - `src/spinner.py`
  - `templates/gitpr.thinking-words.md` (EN, **264** palavras) e `templates/gitpr.thinking-words{_LANG_SUFFIX}.md` (4 traduções, **263** cada — a EN tem a palavra extra `Wibbling`; sufixo `""` se `lang.startswith("en")`, senão `f".{lang}"`)
  - `docs/version-markers.md` (marcador `THINKING_WORDS_VERSION`)
- **Conteúdo:**
  - Spinner braille `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` em thread background durante chamadas IA (`Spinner(quiet=False)`).
  - Ordem de resolução de palavras em `_load_thinking_words(force=False)`: `.env` válido → download HTTP (`urlopen(..., timeout=10)` de `raw.githubusercontent.com/natanfiuza/gitpr/refs/heads/main/templates/gitpr.thinking-words{_LANG_SUFFIX}.md`, grava `SPINNER_THINKING_WORDS` pipe-joined e `THINKING_WORDS_VERSION`) → `.env` antigo → `_FALLBACK_WORDS` (10 palavras).
  - Gate OTA: `needs_update = force or os.getenv("THINKING_WORDS_VERSION") != __lang_version__`; após download grava `set_key(env_file, "THINKING_WORDS_VERSION", __lang_version__)`.
  - Assinatura real: `reload_thinking_words(lang: str, force: bool = False) -> list` (o plano antigo dizia `reload_thinking_words(force=True)`).
  - Parser: ignora linhas `#`, separa por `;`; `load_dotenv` embrulhado em try/except (falha de leitura do `.env` não impede o spinner).
  - Onde o spinner **não** é usado: a TUI de commit (`CommitApp`, `src/ui/commit_app.py`) exibe `CommitProgressScreen` (`src/ui/pr_publish_app.py:364`) e redireciona `sys.stdout` para `os.devnull` durante o trabalho de IA; `--hook` usa `Spinner(quiet=False)` (`src/main.py:3445-3471`).
  - Variáveis: `SPINNER_THINKING_WORDS`, `THINKING_WORDS_VERSION`.

---

### 2. §13 — Smart Cache (`src/cache.py`)
- **Arquivos:** `docs/smart-cache.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`
- **Fontes de verdade verificadas:**
  - `src/cache.py` (`get_cache_base_dir()`, `generate_md5(text)`, `save_cached_response(..., meta_raw=None, reviewed_diff=None)`, `resolve_last_review`, `get_cached_pr_descriptions`)
  - `src/core.py:1291-1298` (`action_folder_map`), `:1313`, `:1438-1454`, `:1704-1711`
  - `src/review/diff_source.py:64` (`DiffSource.cache_scope`), `src/review/remote_pr.py:269-280`
  - **`src/domain/policy/policy_types.py:186-196`** (`EffectivePolicy.cache_scope()`) — **não existe `src/policy/`**
  - `src/ai_providers.py:120-121, 328-329` (`PRE_SAVE_ENABLED`)
- **Conteúdo:**
  - Localização: `~/.gitpr/cache/prompts/<action_folder>/<md5>.json`, com `md5`, `repo`, `branch`, `author`, `datetime`, `action_type`, `prompt`, `response`, `diff` opcional.
  - `action_folder_map`: `pr→pr_desc`, `commit→commit`, `review|fullreview|filereview→review`, default `misc`.
  - Chave MD5 = `prompt + cache_scope + policy_scope` (`core.py:1313`, `1438`, `1704-1711`), onde `prompt` é a instrução localizada via `__()` + o diff (a instrução de sistema `instrucao_sistema` fica **fora** do MD5); `cache_scope` = `DiffSource.cache_scope` (`""` para LOCAL, `::diff-source::pr-N` para PR remoto — `remote_pr.py` usa `identifier=f"pr-{pr_number}"`); `policy_scope` = `EffectivePolicy.cache_scope()` (`""` ou `::policy::<name>@<version>::<checksum>`).
  - Hit de cache: retorno imediato em `core.py:1438-1454` (log `cache_hit=True`), **antes** de `call_ai_model` — por isso `--pre-save` não grava arquivo em hit; o dump de payload pre-save fica em `src/ai_providers.py` sob `PRE_SAVE_ENABLED`. Não descrever um check explícito em `cache.py`.
  - Economia de cota: reexecuções idênticas não chamam a API.

---

### 3. §31 — Embedded Secrets Scan (`src/security_ruleset.py`)
- **Arquivos:** `docs/secret-scanning.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`
- **Fontes de verdade verificadas:**
  - `src/security_ruleset.py` (`SECURITY_RULES`: 7 regras, todas `extensions: ["*"]`, mescladas ao final de `load_linter_rules()` após regras do projeto e plugins)
  - **`docs/adr/0008-secret-ruleset-location-and-severity.md`** e `docs/adr/0017-secret-ruleset-coverage-extension.md` (o plano antigo citava `0007-*`, que é `split-apply-safety`)
  - `docs/plans/glossary-gitpr-secret-scanning.md`
  - `tests/test_security_ruleset.py` (77 cenários)
  - `src/config.py:832-842`, `src/config_schema.py:988-1007`, `tests/conftest.py` (fixa `GITPR_LINTER_SECURITY=false`)
- **Conteúdo (regras verificadas no regex real):**
  | id | severidade | regex (resumo) |
  |---|---|---|
  | `sec-aws-access-key` | error | `(?<![A-Z0-9])(?:AKIA\|ASIA)[0-9A-Z]{16}` |
  | `sec-github-token` | error | `gh[pousr]_[A-Za-z0-9]{36,}` ou `github_pat_[A-Za-z0-9_]{82,}` |
  | `sec-slack-token` | error | `xox[baprscd]-[A-Za-z0-9-]{10,}` |
  | `sec-google-api-key` | error | `AIza[0-9A-Za-z\-_]{35}` |
  | `sec-private-key-block` | error | `-----BEGIN [A-Z ]*PRIVATE KEY-----` |
  | `sec-db-connection-string` | warning | `(mysql\|postgres\|postgresql\|mongodb(\+srv)?)://[^:\s]+:[^@\s]+@` |
  | `sec-generic-credential-assignment` | warning | `(?i:password\|senha\|secret\|api[_-]?key\|token)` com fronteira à esquerda `(?<![a-zA-Z0-9])`, valor ≥ 6 chars (com/sem aspas), filtro de placeholders (`changeme`, `xxx+`, `your[_-]?(key\|password\|secret\|token)[_-]?here`, `placeholder`, `examples?`, `dummy`, `sample`, `sua[_-]?senha`); sem aspas também exclui `true\|false\|null\|none` e valores que começam com `$`, `process.`, `os.`, `env(` |
  - Cobertura técnica: atribuição sem aspas **é** detectada (`API_KEY=abc123`); prefixos `ASIA`, `github_pat_`, `xoxc-`/`xoxd-` cobertos; fronteira à esquerda impede `mytoken` de casar como `token`; filtros de placeholder e de runtime.
  - Invariante de segurança: mensagens via `__()` com apenas `{file_name}`/`{line_number}` — **nunca ecoam o valor**.
  - Por que vive no pacote (comportamento uniforme; não é substituído por `--skill` nem reescrito pelo wizard) e variáveis: `GITPR_LINTER_SECURITY` (fail-open: só `false/0/no/off/n` desliga; a suíte fixa `false`) e `GITPR_LINTER_SECURITY_DISABLED_RULES` (`;`-separated).

---

### 4. §32 — SAST Bridges — Semgrep, Gitleaks and Bandit (`src/infrastructure/linter/external/`)
- **Arquivos:** `docs/sast-bridges.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`
- **Fontes de verdade verificadas:**
  - `src/infrastructure/linter/external/` (`base_bridge.py`, `semgrep_bridge.py`, `gitleaks_bridge.py`, `bandit_bridge.py`)
  - `src/domain/linter/sast_finding_mapper.py`
  - `src/linter_engine.py` (`_run_sast_bridges` :343, `parse_diff_and_lint` :396, :475-504, :578-611)
  - `src/main.py:11253`, `src/review/remote_pr.py:292` (`skip_external=True`), `src/application/use_cases/run_check.py:118`
  - `src/config.py:909-964` (`load_sast_config`), `src/config_schema.py:1010-1038`
  - `tests/infrastructure/linter/external/` (14 cenários) e `tests/domain/linter/test_sast_finding_mapper.py` (2 cenários)
- **Conteúdo:**
  - Camada **opt-in** que conecta Semgrep, Gitleaks e Bandit ao pipeline do linter e ao `gitpr check`; só executam quando habilitados e **somente sobre os arquivos tocados pelo diff**.
  - Contrato `ExternalLinterBridge`: `is_available()`, `resolve_binary_path()`, `_execute_subprocess(argv, cwd=None, timeout=60)` com `capture_output=True, stdin=DEVNULL, text=True, encoding="utf-8", errors="replace", shell=False`; degradação graciosa com aviso `"⚠️ SAST tool '{tool}' is enabled in config but was not found in PATH."`.
  - Semgrep: `--config auto --json --timeout <t> <files>`, timeout do subprocess = timeout+15, source `semgrep`, categoria `security/sast`.
  - Gitleaks: por arquivo `detect --source <file> --no-git --report-format json --report-path <tmp> --exit-code 0` em `TemporaryDirectory`, severity error, source `gitleaks`, categoria `security/secret`, mensagem `f"{desc} [{masked_val}]"`; `mask_secret_value()` em `gitleaks_bridge.py:13-20` (não em `sast_finding_mapper.py`).
  - Bandit: `-f json <py_files>`, HIGH+HIGH → error; HIGH/MEDIUM → warning; resto info; source `bandit`; só `.py`.
  - `format_finding_message` → `🚨 [{source.capitalize()}{':' + rule_id if rule_id}] {message} ({file_path}, Line {line_start})`.
  - Deduplicação: `deduplicate_secret_findings(regex_alerts, sast_findings)` funde só `source == "gitleaks"` com alerta regex na mesma `(file_path normalizado lower/forward-slash, line_start)` → source **`"gitleaks+regex"`** (renderizado `[Gitleaks+regex:<rule_id>]`) + sufixo `"(Confirmed by Gitleaks + Static Regex)"` (o plano antigo dizia `[Gitleaks + Regex]`).
  - Revisão de PR remoto não roda bridges (`skip_external=True`); `gitpr check` roda.
  - Config em 3 camadas (`load_sast_config`): defaults `semgrep {enabled:False, timeout_seconds:60}`, `gitleaks {enabled:False, timeout_seconds:30}`, `bandit {enabled:False, timeout_seconds:45, only_if_python_detected:True}` → `.gitpr.linter.yml` (`sast` com fallback `linter.external`) → env `GITPR_SAST_{SEMGREP,GITLEAKS,BANDIT}_ENABLED` (verdadeiro só `true/1/yes/y`) e `_TIMEOUT` (int positivo). Schema registra só `_ENABLED` (default `"false"`, não seeded).

---

### 5. §35 — Deterministic Suite and CI (`.github/workflows/tests.yml`, `release.yml`)
- **Arquivos:** `docs/testing-and-ci.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`
- **Fontes de verdade verificadas:**
  - `.github/workflows/tests.yml`, `release.yml`, `extension.yml`, `pr-review.yml`
  - `tests/conftest.py` e sub-conftests (`tests/demo/conftest.py`, `tests/integration/conftest.py`, `tests/split/conftest.py`, `tests/badge/conftest.py`)
  - `tests/unit/test_docs_translation_parity.py` (3 testes), `tests/test_doc_links.py` (14 testes, 3 em `TestDocsRelativeLinks`), `tests/test_i18n.py:495` (`TestDisplayedTextUsesI18n` — **não existe** `tests/test_displayed_text_uses_i18n.py`), `tests/unit/test_version_consistency.py` (5 testes)
  - `extensions/vscode/package.json` e `extensions/vscode/src/test/mcp_client.test.ts`
- **Conteúdo:**
  - Rodar local: `python -m pytest tests/ -q` (CLAUDE.md: `pipenv run pytest -v`); criar perfil limpo `mkdir -p ~/.gitpr && touch ~/.gitpr/.env` (os workflows fazem isso; o conftest não).
  - Pins de import em `tests/conftest.py`: `GITPR_SHOW_LOGS=false`, `GITPR_SKIP_UPDATE_CHECK=true`, `GITPR_SKIP_PROJECT_CONFIG_SEED=true`, `GITPR_LANG=en_us`, `LANG_VERSION=__lang_version__`, `GITPR_ISSUE_AUTOCLOSE=true`; `GITPR_LINTER_SECURITY=false` (detalhe em `docs/secret-scanning.*`).
  - Fixtures autouse `english_interface` e `no_hook_script_sync`; **não há guarda de rede no conftest raiz** — as guardas estão nos sub-conftests: `demo` (com `no_api_keys`), `integration`, `split`, `badge` (com `no_linter_metrics`) bloqueando socket/HTTP com loopback exceto.
  - Workflows: Tests (`tests.yml`, push `main`/`develop_natan`, PR `main`/`master`, ubuntu-latest, matriz `3.10`/`3.13` `fail-fast: false`, `pip install -e . && pip install pytest`, `mkdir -p ~/.gitpr && touch ~/.gitpr/.env`, `python -m pytest tests/ -q`); Release (`release.yml`, tags `v*`, PR mudando o workflow, `workflow_dispatch`; jobs `test` → `build` (Py 3.11, tag `v*` == `v{__version__}`, `python -m build`, `twine check --strict dist/*`) → `publish-pypi` (OIDC `id-token: write`, environment `pypi`, `pypa/gh-action-pypi-publish@release/v1`) → `github-release` (`softprops/action-gh-release@v2`, `contents: write`)); Extension (`extension.yml`, PR em `extensions/**` + workflow, tags `ext-v*`, Py 3.11 + Node 20, `npm install`/`npm test`/`npm run package`, upload VSIX, `publish-marketplaces` com `VSCE_PAT`/`OVSX_PAT` independentes, input `dry_run`); GitPR Review (`pr-review.yml`, PR `main`/`master`, `natanfiuza/gitpr@main`, provider `gemini`, secret `GEMINI_API_KEY`).
  - Guardas estruturais: paridade documental (`_EN_ONLY = {}`, 5 exceções), links relativos (`TestDocsRelativeLinks`), guarda AST de i18n (`TestDisplayedTextUsesI18n`), consistência de versão SSOT (`src.updater.__version__`), suíte Mocha separada da extensão (`npm test` = `tsc && mocha ./out/test/**/*.test.js`, `npm run package` = `vsce package --no-dependencies`).

---

## Arquivos criados / editados

### Criados
- 25 docs: `docs/{animated-spinner,smart-cache,secret-scanning,sast-bridges,testing-and-ci}{,.pt_br,.pt_pt,.es_es,.fr_fr}.md`
- `docs/survey/20261227_missing_module_docs_surveyfacts.md`
- `docs/claude-code/reports/develop_natan/2026-12-27_missing_module_docs.md`

### Editados
- `README.md`, `README.pt_br.md`, `README.pt_pt.md`, `README.es_es.md`, `README.fr_fr.md` — 5 bullets novos (3 em DevOps & CI/CD: `secret-scanning`, `sast-bridges`, `testing-and-ci`; 2 em Core Features: `animated-spinner`, `smart-cache`).
- `docs/ARCHITECTURE.md` + 4 traduções — 5 bullets na lista `Detailed Documentation` (links `slug.md` em todos os idiomas, seguindo a convenção das entradas vizinhas; descrições traduzidas).
- `docs/reports/relatorio_estado_v0.0.28.md` — linha `**Documentado em 5 idiomas:**` nas §11, §13, §31, §32, §35; §31 com artefatos corrigidos para `ADR-0008` + `ADR-0017`; §11 com contagem 264/263; §32 com a descrição correta de `deduplicate_secret_findings()`.
- `docs/version-markers.md` + 4 traduções — 1 bullet para `animated-spinner.<sufixo>.md`.
- `docs/check-ci.md` + 4 traduções — seção final de links relacionados (`secret-scanning.<suf>`, `sast-bridges.<suf>`), estruturalmente idêntica nos 5.
- `docs/linter-regras-customizadas.md` + `.pt_br.md` — tabela de prefixos e placeholders atualizada e seção "Known gaps in this version" / "Lacunas conhecidas nesta versão" substituída por "Coverage notes for the generic rule" / "Notas de cobertura da regra genérica" conforme `src/security_ruleset.py`; todos os 5 idiomas receberam os links para `secret-scanning` e `sast-bridges` (pt_pt/es_es/fr_fr só `---` + 2 bullets, sem novo heading, preservando a exceção de paridade).
- `docs/plans/develop_natan/20261227_missing_module_docs_plansfacts.md` — este arquivo.

## Verificação

- `PYTHONIOENCODING=utf-8 python -m pytest tests/unit/test_docs_translation_parity.py tests/test_doc_links.py -q` → verde (17 testes).
- Contagens: 59 tópicos base em `docs/*.md`, 295 arquivos top-level; cada um dos 5 slugs com os 5 sufixos.
- `git diff --check` limpo; `git status` somente com arquivos esperados, nada staged.
- Relatório v0.0.28 preservado em PT-BR/CRLF com as linhas novas.
- Nenhum link relativo quebrado; links traduzidos apontam para arquivos traduzidos (exceto ADR/glossário e a convenção do ARCHITECTURE).
