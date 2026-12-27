# 🔐 Deteção de Segredos Embutida

O GitPR traz um conjunto de regras de segurança que correm em **toda** invocação do linter — seja disparada por si (`gitpr --linter`), pelo hook de pre-commit, pelo fluxo de PR ou pela CI — e não precisa de nenhum `.gitpr.linter.yml` seu. As regras vivem no pacote (`src/security_ruleset.py`), não num template descarregado, porque um gate de segredos tem de ser idêntico em toda máquina e em toda execução de CI: um projeto com zero regras próprias continua a ser varrido.

---

## 1. Como o Ruleset Entra no Motor

- `load_linter_rules(policy=None)` em `src/config.py` monta o catálogo em camadas: regras do `.gitpr.linter.yml` do projeto, plugins globais do linter, o security ruleset embutido, regras do Policy Pack e, por fim, os overrides de severidade do pack.
- O security ruleset só é anexado enquanto `GITPR_LINTER_SECURITY` estiver ligado; nomes listados em `GITPR_LINTER_SECURITY_DISABLED_RULES` (separados por `;`) são removidos antes do append.
- A escada de precedência, do menor para o maior: ruleset embutido, Policy Pack, `.gitpr.linter.yml` do repositório, plugins globais do linter. Um pack ou uma regra do projeto com o mesmo `name` redefinem a regra `sec-*`; `_merge_rule_layers()` mantém a posição em que o nome apareceu primeiro, por isso uma regra nunca é reportada duas vezes.
- Os overrides de severidade do pack aplicam por último, contra o catálogo final.
- As duas chaves são semeadas em `~/.gitpr/.env` na primeira execução e aparecem no ecrã de configuração na categoria `linter` (`src/config_schema.py`).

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

- **Porquê dois níveis:** `error` fica reservado aos cinco padrões que se provam sozinhos — um valor com aspeto de credencial e o cabeçalho de chave privada. Os dois formatos que também aparecem legitimamente em fixtures, docs e exemplos são `warning`: reportam sem bloquear. Um terceiro nível entre os dois acrescentaria uma palavra sem acrescentar comportamento.
- **Todo o ficheiro é varrido:** as sete regras usam `extensions: ["*"]`, que é como `.env`, `id_rsa`, `Dockerfile` e lockfiles ficam cobertos — os ficheiros de onde os segredos de facto escapam. Sem a chave de extensão, o casamento por sufixo deixaria exatamente esses ficheiros de fora.
- **Linha a linha:** o motor faz strip de cada linha e aplica o regex nela, por isso um padrão nunca atravessa linhas; `sec-private-key-block` casa só a linha de cabeçalho, porque o cabeçalho já é definitivo por si e o corpo base64 nunca é lido.

---

## 3. A Regra de Credencial Genérica

`sec-generic-credential-assignment` é a única regra com proteções embutidas no próprio regex:

- **Nomes de chave:** `password`, `senha`, `secret`, `api_key` (também `api-key`/`apikey`) e `token`, sem diferenciar maiúsculas com um `(?i:…)` escopado no grupo; o lookbehind negativo `(?<![a-zA-Z0-9])` dá fronteira à esquerda ao nome, por isso `mytoken` é ignorado enquanto `db_password`, `user_token` e `api-key` continuam a ser inspecionados.
- **Atribuição:** `:` ou `=`, espaços opcionais, depois um valor entre aspas com pelo menos 6 caracteres (aspas simples ou duplas) ou um valor sem aspas com pelo menos 6 caracteres não-espaço até `#`, `;` ou `,`.
- **Filtro de placeholder:** valores que casam `changeme`, `xxx+`, `your_key_here`/`your_password_here`/`your_secret_here`/`your_token_here`, `placeholder`, `example`/`examples`, `dummy`, `sample` ou `sua_senha` nunca alertam.
- **Filtro de runtime (só sem aspas):** `true`, `false`, `null`, `none` e valores que começam com `$`, `process.`, `os.` ou `env(` são ignorados, por isso `password = os.getenv("PASSWORD")` não gera nada.

---

## 4. O Que um Alerta Contém (e Nunca Contém)

- **Nenhum valor é ecoado:** nenhuma mensagem de regra interpola o valor casado — o motor só substitui `{file_name}` e `{line_number}`, por isso um alerta nomeia a categoria e a localização. A mensagem chega ao terminal, ao relatório Markdown e, no fluxo de PR, ao corpo do pull request; ecoar o segredo copiá-lo-ia para todos eles.
- **A invariante é testada:** `tests/test_security_ruleset.py` (77 testes) cobre as sete regras, os seus filtros de placeholder e de runtime, as traduções de cada mensagem e mantém a invariante de não-eco.

---

## 5. Desligar

```bash
# Desliga o ruleset inteiro
GITPR_LINTER_SECURITY=false

# Ou remove regras individuais por nome, separadas por ponto e vírgula
GITPR_LINTER_SECURITY_DISABLED_RULES=sec-db-connection-string;sec-slack-token
```

- **Chave fail-open:** o ruleset vem ligado por padrão e só um valor negativo reconhecido (`false`, `0`, `no`, `off`, `n`) o desliga — um valor vazio ou desconhecido mantém-no a correr, por isso um erro de digitação não consegue desativar a varredura em silêncio.
- **Semeada e editável:** as duas chaves são registadas em `src/config_schema.py` na categoria `linter` e semeadas em `~/.gitpr/.env` na primeira execução, por isso o opt-out é a edição de uma linha e aparece no ecrã de configuração.
- **Suite de testes:** o `tests/conftest.py` fixa `GITPR_LINTER_SECURITY=false` para três suites continuarem a ver uma lista de regras vazia — o ruleset em si é exercitado pelo próprio ficheiro de teste.

---

## 6. Decisões e Histórico de Cobertura

- **[ADR-0008](adr/0008-secret-ruleset-location-and-severity.md)** — o security ruleset é embutido no pacote e usa só os níveis `error`/`warning` do motor.
- **[ADR-0017](adr/0017-secret-ruleset-coverage-extension.md)** — cobertura estendida: atribuições sem aspas, `ASIA…`, `github_pat_…`, `xoxc-`/`xoxd-`, a fronteira à esquerda no nome da chave e os filtros de placeholder/runtime.
- **[glossary-gitpr-secret-scanning.md](plans/glossary-gitpr-secret-scanning.md)** — vocabulário canónico da feature de secret scanning.
- **Docstring do módulo:** `src/security_ruleset.py` cita o ADR-0008 e documenta as chaves do schema, os dois níveis e os escapes.

---

## 7. Documentação Relacionada

- [linter-regras-customizadas.pt_pt.md](linter-regras-customizadas.pt_pt.md) — o catálogo de regras do linter e a sua secção 7 sobre deteção de segredos embutida.
- [sast-bridges.pt_pt.md](sast-bridges.pt_pt.md) — ferramentas SAST externas; o Gitleaks confirma alertas de regex no mesmo ficheiro e linha.
- [check-ci.pt_pt.md](check-ci.pt_pt.md) — o kit de CI e como o linter corre em pipelines.
- [git-hooks-locais.pt_pt.md](git-hooks-locais.pt_pt.md) — o hook de pre-commit que bloqueia as cinco regras `error`.
- [ARCHITECTURE.pt_pt.md](ARCHITECTURE.pt_pt.md) — mapa de módulos e visão geral do design.
