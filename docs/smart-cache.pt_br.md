# ⚡ Cache Inteligente (MD5)

O GitPR guarda em cache local cada resposta da IA para que repetir o mesmo comando no mesmo código não custe nada: a resposta em cache vem direto do disco e o provedor de IA nunca é chamado. O mecanismo mora em `src/cache.py`; a orquestração que monta a chave e grava o registro mora em `generate_pr_content()`, em `src/core.py`.

---

## 1. Onde o Cache Mora

```text
~/.gitpr/cache/prompts/
├── pr_desc/<md5>.json
├── commit/<md5>.json
├── review/<md5>.json
└── misc/<md5>.json
```

- **Diretório base:** `get_cache_base_dir()` retorna `~/.gitpr/cache/prompts`.
- **Um JSON por resposta:** o nome do arquivo é o MD5 da chave (`generate_md5(text)`), dentro da pasta da ação.
- **Falhas silenciosas:** um arquivo sem permissão de escrita nunca derruba a ferramenta — salvar é best effort.

---

## 2. Pastas por Ação

`generate_pr_content()` mapeia a ação para uma pasta antes de ler ou gravar:

| Ação | Pasta |
| :--- | :--- |
| `pr` | `pr_desc` |
| `commit` | `commit` |
| `review`, `fullreview` | `review` |
| `filereview` | `review` |
| qualquer outra | `misc` |

---

## 3. A Chave do Cache

A chave é a string `prompt + cache_scope + policy_scope` — o `core.py` calcula `cache_key_scope = cache_scope + get_active_policy().cache_scope()` e faz o hash de `prompt + cache_key_scope`.

- **Prompt:** a instrução localizada produzida com `__()` mais o diff em análise.
- **Escopo da origem do diff:** `DiffSource.cache_scope` em `src/review/diff_source.py` — vazio para diff local e `::diff-source::pr-<number>` para um pull request remoto (`src/review/remote_pr.py`).
- **Escopo da policy:** `EffectivePolicy.cache_scope()` em `src/domain/policy/policy_types.py` — vazio sem pack e `::policy::<name>@<version>::<checksum>` quando um Policy Pack está ativo.
- **O que fica de fora:** a instrução de sistema (`instrucao_sistema`) é um argumento separado e nunca chega ao MD5 — por isso o pack ativo contribui pelo próprio `policy_scope`.

---

## 4. Cache Hit e `--pre-save`

Um hit é resolvido por `get_cached_response(action_folder, prompt + cache_key_scope)`:

- O `core.py` imprime a linha localizada "⚡ Response retrieved from local cache.", registra uma métrica com `cache_hit=True` e retorna a resposta armazenada imediatamente — **antes** de `call_ai_model()` ser alcançado.
- O dump de payload do `--pre-save` mora dentro da camada de provedores (`src/ai_providers.py`, sob `PRE_SAVE_ENABLED`), então um cache hit nunca grava arquivo de pré-save: o provedor nunca roda.
- Em um miss o provedor é chamado e `save_cached_response()` grava o registro; o diff revisado é armazenado quando o chamador pede.

---

## 5. Conteúdo do Registro

| Campo | Significado |
| :--- | :--- |
| `md5` | Hash da chave, também o nome do arquivo |
| `repo` | `owner/repo` do repositório |
| `branch` | Branch atual quando a resposta foi salva |
| `author_name` | `user.name` do Git |
| `author_email` | `user.email` do Git |
| `datetime` | Hora local `YYYY-MM-DD HH:MM:SS` |
| `action_type` | `pr`, `commit`, `review`, `fullreview`, `filereview`, … |
| `prompt` | O texto completo que foi hasheado (prompt + escopos) |
| `response` | A resposta da IA já interpretada |
| `meta_raw` | Payload bruto do provedor, quando fornecido |
| `diff` | Diff revisado, quando fornecido (`reviewed_diff`) |

---

## 6. Lendo o Cache

- `resolve_last_review(repo_name, branch_name)` — o registro mais recente de `review/` para aquele repositório e branch cujo `action_type` é `review` ou `fullreview` e cuja resposta traz um texto de revisão; é o ponto de entrada do `gitpr fix` e do `gitpr mentor`.
- `get_cached_pr_descriptions(repo_name, branch_name)` — todo registro de `pr_desc` do repositório **e** da branch, ordenado cronologicamente e concatenado como histórico.
- `scan_cache_files_for_dashboard()` em `src/metrics.py` — lê os arquivos de cache para alimentar o dashboard de métricas.

---

## 7. Documentação Relacionada

- [ARCHITECTURE.pt_br.md](ARCHITECTURE.pt_br.md) — mapa de módulos e visão geral do design.
- [code-review-ia.pt_br.md](code-review-ia.pt_br.md) — os fluxos de revisão que leem e gravam o cache.
- [fix-command.pt_br.md](fix-command.pt_br.md) — como a última revisão em cache alimenta patches revisáveis.
- [metricas-telemetria.pt_br.md](metricas-telemetria.pt_br.md) — backfill do cache no ledger de uso e no dashboard.
