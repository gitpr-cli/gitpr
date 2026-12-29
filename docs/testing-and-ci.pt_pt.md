# 🧪 Testes e CI

O GitPR traz uma suite pytest simples em `tests/` e quatro workflows GitHub Actions em `.github/workflows/`. A suite é hermética por princípio: o `tests/conftest.py` fixa o ambiente antes de qualquer módulo do projeto ser importado, fixtures autouse protegem o perfil real do programador, e as áreas com mais rede acrescentam as suas próprias guardas de socket. Esta página cobre como correr a suite, o que os pins e fixtures fazem, e o que cada workflow verifica.

---

## 1. A Correr a Suite Localmente

- **Comando:** `python -m pytest tests/ -q` — o comando exato que os workflows correm; instale primeiro o pacote com `pip install -e . && pip install pytest`. O `CLAUDE.md` e o `tests/README.md` também listam `pipenv run pytest -v` e mostram como correr um ficheiro, classe ou teste individual.
- **Perfil novo:** a suite demo (`tests/demo/test_demo_isolation.py`) verifica que `~/.gitpr` existe, por isso uma máquina nova precisa de `mkdir -p ~/.gitpr && touch ~/.gitpr/.env` — o mesmo passo que os dois workflows correm antes do pytest.
- **Sem código de setup:** uma execução normal não precisa de alterações; os pins abaixo vivem no `tests/conftest.py` e são aplicados no import, antes de qualquer módulo do projeto ser carregado.

---

## 2. Os Pins de Ambiente (`tests/conftest.py`)

O conftest raiz define o ambiente no import. Todo `load_dotenv()` do código corre com `override=False`, por isso uma variável já presente no ambiente nunca é sobrescrita pelo perfil real do programador — é isso que faz estes pins valerem para a execução inteira.

- `GITPR_SHOW_LOGS=false` — evita que a suite enterre o histórico real de `~/.gitpr/logs` sob centenas de invocações de teste.
- `GITPR_SKIP_UPDATE_CHECK=true` — silencia o portão obrigatório de atualização; as suites de CLI são classes `unittest.TestCase` que as fixtures autouse nunca alcançam, por isso uma variável de ambiente é o único gancho que as cobre (`tests/test_updater.py` limpa a variável para exercitar o portão em si).
- `GITPR_SKIP_PROJECT_CONFIG_SEED=true` — impede o `cli()` de semear `.gitpr/conf/gitpr.config.yml` no checkout durante os testes com `CliRunner`.
- `GITPR_LANG=en_us` — fixa o idioma em inglês, porque inglês não precisa de ficheiro de tradução e as asserções nomeiam as chaves em inglês; também curto-circuita o `get_translations()` antes do download OTA e do seu `set_key(LANG_VERSION)`.
- `LANG_VERSION=__lang_version__` — definido depois do import de `src.i18n` para o marcador já estar na versão do código; o `get_translations()` passa então a saltar o download para todo o idioma que um teste troque.
- `GITPR_ISSUE_AUTOCLOSE=true` — definido depois do mesmo import para o ecrã de configuração não o marcar como "definido no shell"; mantém os testes de fluxo de PR no caminho de autoclose independentemente do perfil do programador.

---

## 3. Fixtures Autouse e Guardas de Rede

- **`english_interface`** (autouse) — repõe `GITPR_LANG`, `i18n.CURRENT_LANG` e `i18n.TRANSLATIONS` em volta de cada teste, porque o ecrã de configuração e o caminho de ferramentas MCP reaplicam o idioma do perfil a meio da execução e nunca devolvem o valor anterior.
- **`no_hook_script_sync`** (autouse) — troca `src.main.check_and_update_hooks_scripts` por um no-op quando `src.main` já foi importado, por isso um teste de CLI nunca descarrega scripts de hook para `.git/hooks` nem relê o perfil real com `override=True`; importar `src.main` aqui puxaria a pilha de IA para execuções não relacionadas, por isso o atributo só é trocado se o módulo já estiver carregado.
- **Guardas de rede ficam por área:** `tests/demo/conftest.py`, `tests/integration/conftest.py`, `tests/split/conftest.py` e `tests/badge/conftest.py` têm cada um uma fixture autouse `no_network` que bloqueia `socket.socket.connect`, `connect_ex`, `socket.create_connection` e os clientes HTTP, com exceção do loopback; `tests/demo/conftest.py` também define `no_api_keys`, e `tests/badge/conftest.py` uma fixture `no_linter_metrics` que mantém a telemetria do linter fora do perfil real. O conftest raiz não tem guarda de rede própria.

---

## 4. Os Workflows

| Workflow | Ficheiro | Gatilho | O que faz |
| :--- | :--- | :--- | :--- |
| Tests | `tests.yml` | push em `main`/`develop_natan`; PR para `main`/`master` | `ubuntu-latest`, matriz Python 3.10 e 3.13 com `fail-fast: false`: instala o pacote em modo editável mais pytest, cria `~/.gitpr/.env`, corre `python -m pytest tests/ -q` |
| Release | `release.yml` | tag `v*`, PR que altera o workflow, `workflow_dispatch` | jobs `test` → `build` → `publish-pypi` → `github-release` |
| Editor Extension | `extension.yml` | PR que altera `extensions/**` ou o workflow, tag `ext-v*`, `workflow_dispatch` | Python 3.11 + Node 20: instala o pacote em modo editável, corre `npm install`, `npm test` e `npm run package`, envia o VSIX |
| GitPR Review | `pr-review.yml` | PR para `main`/`master` | faz checkout com `fetch-depth: 0` e corre `natanfiuza/gitpr@main` com o provider `deepseek` |

- **Portões de release:** o `release.yml` corre a suite em Python 3.11 e faz o `build` falhar quando uma tag `v*` difere de `v{__version__}`; depois corre `python -m build` e `twine check --strict dist/*`, publica com `pypa/gh-action-pypi-publish@release/v1` (OIDC `id-token: write`, environment `pypi`) e cria a release do GitHub com `softprops/action-gh-release@v2`.
- **Portões da extensão:** o `extension.yml` falha quando uma tag `ext-v*` difere de `ext-v{package.json version}`; o passo de marketplace publica no VS Code e no Open VSX de forma independente, saltando o que estiver sem `VSCE_PAT`/`OVSX_PAT`, e a entrada manual `dry_run` salta a publicação.
- **Revisão no forge:** o `pr-review.yml` delega a revisão do PR para a própria action publicada do GitPR, com a chave lida do secret `DEEPSEEK_API_KEY`.

---

## 5. O Formato da Suite

- **Layout:** `tests/` guarda os testes de CLI e de funcionalidades (`test_*.py`) e espelha a árvore de origem em pacotes — `tests/unit/`, `tests/domain/`, `tests/infrastructure/`, `tests/application/`, `tests/review/`, `tests/scm/`, `tests/fix/`, `tests/split/`, `tests/badge/`, `tests/demo/`, `tests/integration/` e `tests/issue_autoclose/`; o `tests/README.md` descreve como correr a suite e como acrescentar um teste.
- **Guardas estruturais:** `tests/unit/test_docs_translation_parity.py` verifica que todo o tópico de doc de topo tem as suas quatro traduções com a mesma assinatura estrutural (com uma lista de exceções explícita que tem de continuar a divergir), `TestDocsRelativeLinks` em `tests/test_doc_links.py` verifica que todo o link relativo em `docs/*.md` resolve, `TestDisplayedTextUsesI18n` em `tests/test_i18n.py` verifica que o texto exibido passa por `__()`, e `tests/unit/test_version_consistency.py` verifica que as strings de versão concordam.
- **Suite da extensão:** a extensão de VS Code/Cursor mantém os seus próprios testes Mocha em `extensions/vscode/src/test/mcp_client.test.ts` — compilados por `npm run compile` e executados por `npm test` (`tsc && mocha ./out/test/**/*.test.js`); `npm run package` gera o VSIX com `vsce package --no-dependencies`.

---

## 6. Documentação Relacionada

- [check-ci.pt_pt.md](check-ci.pt_pt.md) — o kit de CI para correr o linter do GitPR nos seus próprios pipelines.
- [github-ci-linter.pt_pt.md](github-ci-linter.pt_pt.md) — a integração do linter com GitHub Actions.
- [editor-extension.pt_pt.md](editor-extension.pt_pt.md) — a extensão de VS Code/Cursor entregue pelo `extension.yml`.
- [secret-scanning.pt_pt.md](secret-scanning.pt_pt.md) — o ruleset que a suite desliga com `GITPR_LINTER_SECURITY=false`.
- [ARCHITECTURE.pt_pt.md](ARCHITECTURE.pt_pt.md) — mapa de módulos e visão geral do design.
