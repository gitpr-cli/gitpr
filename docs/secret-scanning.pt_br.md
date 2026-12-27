# 🔐 Varredura de Segredos Embutida

O GitPR traz um conjunto de regras de segurança que rodam em **toda** invocação do linter — seja disparada por você (`gitpr --linter`), pelo hook de pre-commit, pelo fluxo de PR ou pela CI — e não precisa de nenhum `.gitpr.linter.yml` seu. As regras moram no pacote (`src/security_ruleset.py`), não em um template baixado, porque um gate de segredos tem de ser idêntico em toda máquina e em toda execução de CI: um projeto com zero regras próprias ainda é varrido.

---

## 1. Como o Ruleset Entra no Motor

- `load_linter_rules(policy=None)` em `src/config.py` monta o catálogo em camadas: regras do `.gitpr.linter.yml` do projeto, plugins globais do linter, o security ruleset embutido, regras do Policy Pack e, por fim, os overrides de severidade do pack.
- O security ruleset só é anexado enquanto `GITPR_LINTER_SECURITY` estiver ligado; nomes listados em `GITPR_LINTER_SECURITY_DISABLED_RULES` (separados por `;`) são removidos antes do append.
- A escada de precedência, do menor para o maior: ruleset embutido, Policy Pack, `.gitpr.linter.yml` do repositório, plugins globais do linter. Um pack ou uma regra do projeto com o mesmo `name` redefinem a regra `sec-*`; `_merge_rule_layers()` mantém a posição em que o nome apareceu primeiro, então uma regra nunca é reportada duas vezes.
- Os overrides de severidade do pack aplicam por último, contra o catálogo final.
- As duas chaves são semeadas em `~/.gitpr/.env` na primeira execução e aparecem na tela de configuração na categoria `linter` (`src/config_schema.py`).

---

## 2. As Sete Regras

| Regra | Nível | Padrão |
| :--- | :--- | :--- |
| `sec-aws-access-key` | `error` | `(?<![A-Z0-9])(?:AKIA\|ASIA)[0-9A-Z]{16}` |
| `sec-github-token` | `error` | `gh[pousr]_[A-Za-z0-9]{36,}` ou `github_pat_[A-Za-z0-9_]{82,}` |
| `sec-slack-token` | `error` | `xox[baprscd]-[A-Za-z0-9-]{10,}` |
| `sec-google-api-key` | `error` | `AIza[0-9A-Za-z\-_]{35}` |
| `sec-private-key-block` | `error` | `-----BEGIN [A-Z ]*PRIVATE KEY-----` |
| `sec-db-connection-string` | `warning` | `(mysql\|postgres\|postgresql\|mongodb(\+srv)?)://[^:\s]+:[^@\s]+@` |
| `sec-generic-credential-assignment` | `warning` | nomes de chave `password`, `senha`, `secret`, `api_key`/`api-key`, `token` atribuídos com `:` ou `=` |

- **Por que dois níveis:** `error` fica reservado aos cinco padrões que se provam sozinhos — um valor com cara de credencial e o cabeçalho de chave privada. Os dois formatos que também aparecem legitimamente em fixtures, docs e exemplos são `warning`: reportam sem bloquear. Um terceiro nível entre os dois adicionaria uma palavra sem adicionar comportamento.
- **Todo arquivo é varrido:** as sete regras usam `extensions: ["*"]`, que é como `.env`, `id_rsa`, `Dockerfile` e lockfiles ficam cobertos — os arquivos de onde segredos de fato vazam. Sem a chave de extensão, o casamento por sufixo deixaria exatamente esses arquivos de fora.
- **Linha a linha:** o motor faz strip de cada linha e aplica o regex nela, então um padrão nunca atravessa linhas; `sec-private-key-block` casa só a linha de cabeçalho, porque o cabeçalho já é definitivo por si e o corpo base64 nunca é lido.

---

## 3. A Regra de Credencial Genérica

`sec-generic-credential-assignment` é a única regra com proteções embutidas no próprio regex:

- **Nomes de chave:** `password`, `senha`, `secret`, `api_key` (também `api-key`/`apikey`) e `token`, sem diferenciar maiúscula com um `(?i:…)` escopado no grupo; o lookbehind negativo `(?<![a-zA-Z0-9])` dá fronteira à esquerda ao nome, então `mytoken` é ignorado enquanto `db_password`, `user_token` e `api-key` continuam sendo inspecionados.
- **Atribuição:** `:` ou `=`, espaços opcionais, depois um valor entre aspas com pelo menos 6 caracteres (aspas simples ou duplas) ou um valor sem aspas com pelo menos 6 caracteres não-espaço até `#`, `;` ou `,`.
- **Filtro de placeholder:** valores que casam `changeme`, `xxx+`, `your_key_here`/`your_password_here`/`your_secret_here`/`your_token_here`, `placeholder`, `example`/`examples`, `dummy`, `sample` ou `sua_senha` nunca alertam.
- **Filtro de runtime (só sem aspas):** `true`, `false`, `null`, `none` e valores que começam com `$`, `process.`, `os.` ou `env(` são ignorados, então `password = os.getenv("PASSWORD")` não gera nada.

---

## 4. O Que um Alerta Contém (e Nunca Contém)

- **Nenhum valor é ecoado:** nenhuma mensagem de regra interpola o valor casado — o motor só substitui `{file_name}` e `{line_number}`, então um alerta nomeia a categoria e a localização. A mensagem chega ao terminal, ao relatório Markdown e, no fluxo de PR, ao corpo do pull request; ecoar o segredo o copiaria para todos eles.
- **A invariante é testada:** `tests/test_security_ruleset.py` (77 testes) cobre as sete regras, seus filtros de placeholder e de runtime, as traduções de cada mensagem e mantém a invariante de não-eco.

---

## 5. Desligando

```bash
# Desliga o ruleset inteiro
GITPR_LINTER_SECURITY=false

# Ou remove regras individuais por nome, separadas por ponto e vírgula
GITPR_LINTER_SECURITY_DISABLED_RULES=sec-db-connection-string;sec-slack-token
```

- **Chave fail-open:** o ruleset vem ligado por padrão e só um valor negativo reconhecido (`false`, `0`, `no`, `off`, `n`) o desliga — um valor vazio ou desconhecido o mantém rodando, então um erro de digitação não consegue desabilitar a varredura em silêncio.
- **Semeada e editável:** as duas chaves são registradas em `src/config_schema.py` na categoria `linter` e semeadas em `~/.gitpr/.env` na primeira execução, então o opt-out é a edição de uma linha e aparece na tela de configuração.
- **Suíte de testes:** o `tests/conftest.py` fixa `GITPR_LINTER_SECURITY=false` para três suítes continuarem vendo uma lista de regras vazia — o ruleset em si é exercitado pelo próprio arquivo de teste.

---

## 6. Decisões e Histórico de Cobertura

- **[ADR-0008](adr/0008-secret-ruleset-location-and-severity.md)** — o security ruleset é embutido no pacote e usa só os níveis `error`/`warning` do motor.
- **[ADR-0017](adr/0017-secret-ruleset-coverage-extension.md)** — cobertura estendida: atribuições sem aspas, `ASIA…`, `github_pat_…`, `xoxc-`/`xoxd-`, a fronteira à esquerda no nome da chave e os filtros de placeholder/runtime.
- **[glossary-gitpr-secret-scanning.md](plans/glossary-gitpr-secret-scanning.md)** — vocabulário canônico da feature de secret scanning.
- **Docstring do módulo:** `src/security_ruleset.py` cita o ADR-0008 e documenta as chaves do schema, os dois níveis e os escapes.

---

## 7. Documentação Relacionada

- [linter-regras-customizadas.pt_br.md](linter-regras-customizadas.pt_br.md) — o catálogo de regras do linter e sua seção 7 sobre varredura de segredos embutida.
- [sast-bridges.pt_br.md](sast-bridges.pt_br.md) — ferramentas SAST externas; o Gitleaks confirma alertas de regex no mesmo arquivo e linha.
- [check-ci.pt_br.md](check-ci.pt_br.md) — o kit de CI e como o linter roda em pipelines.
- [git-hooks-locais.pt_br.md](git-hooks-locais.pt_br.md) — o hook de pre-commit que bloqueia as cinco regras `error`.
- [ARCHITECTURE.pt_br.md](ARCHITECTURE.pt_br.md) — mapa de módulos e visão geral do design.
