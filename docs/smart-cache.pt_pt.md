# ⚡ Cache Inteligente (MD5)

O GitPR guarda em cache local cada resposta da IA para que repetir o mesmo comando no mesmo código não custe nada: a resposta em cache vem diretamente do disco e o fornecedor de IA nunca é chamado. O mecanismo vive em `src/cache.py`; a orquestração que monta a chave e grava o registo vive em `generate_pr_content()`, em `src/core.py`.

---

## 1. Onde o Cache Vive

```text
~/.gitpr/cache/prompts/
├── pr_desc/<md5>.json
├── commit/<md5>.json
├── review/<md5>.json
└── misc/<md5>.json
```

- **Diretório base:** `get_cache_base_dir()` devolve `~/.gitpr/cache/prompts`.
- **Um JSON por resposta:** o nome do ficheiro é o MD5 da chave (`generate_md5(text)`), dentro da pasta da ação.
- **Falhas silenciosas:** um ficheiro sem permissão de escrita nunca derruba a ferramenta — gravar é best effort.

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
- **Âmbito da origem do diff:** `DiffSource.cache_scope` em `src/review/diff_source.py` — vazio para diff local e `::diff-source::pr-<number>` para um pull request remoto (`src/review/remote_pr.py`).
- **Âmbito da policy:** `EffectivePolicy.cache_scope()` em `src/domain/policy/policy_types.py` — vazio sem pack e `::policy::<name>@<version>::<checksum>` quando um Policy Pack está ativo.
- **O que fica de fora:** a instrução de sistema (`instrucao_sistema`) é um argumento separado e nunca chega ao MD5 — por isso o pack ativo contribui pelo seu próprio `policy_scope`.

---

## 4. Cache Hit e `--pre-save`

Um hit é resolvido por `get_cached_response(action_folder, prompt + cache_key_scope)`:

- O `core.py` imprime a linha localizada "⚡ Response retrieved from local cache.", regista uma métrica com `cache_hit=True` e devolve a resposta guardada imediatamente — **antes** de `call_ai_model()` ser alcançado.
- O dump de payload do `--pre-save` vive dentro da camada de fornecedores (`src/ai_providers.py`, sob `PRE_SAVE_ENABLED`), por isso um cache hit nunca grava ficheiro de pré-save: o fornecedor nunca corre.
- Num miss o fornecedor é chamado e `save_cached_response()` grava o registo; o diff revisto é armazenado quando o chamador o pede.

---

## 5. Conteúdo do Registo

| Campo | Significado |
| :--- | :--- |
| `md5` | Hash da chave, também o nome do ficheiro |
| `repo` | `owner/repo` do repositório |
| `branch` | Branch atual quando a resposta foi guardada |
| `author_name` | `user.name` do Git |
| `author_email` | `user.email` do Git |
| `datetime` | Hora local `YYYY-MM-DD HH:MM:SS` |
| `action_type` | `pr`, `commit`, `review`, `fullreview`, `filereview`, … |
| `prompt` | O texto completo que foi hasheado (prompt + âmbitos) |
| `response` | A resposta da IA já interpretada |
| `meta_raw` | Payload bruto do fornecedor, quando fornecido |
| `diff` | Diff revisto, quando fornecido (`reviewed_diff`) |

---

## 6. Lendo o Cache

- `resolve_last_review(repo_name, branch_name)` — o registo mais recente de `review/` para esse repositório e branch cujo `action_type` é `review` ou `fullreview` e cuja resposta traz um texto de revisão; é o ponto de entrada do `gitpr fix` e do `gitpr mentor`.
- `get_cached_pr_descriptions(repo_name, branch_name)` — todo o registo de `pr_desc` do repositório **e** da branch, ordenado cronologicamente e concatenado como histórico.
- `scan_cache_files_for_dashboard()` em `src/metrics.py` — lê os ficheiros de cache para alimentar o dashboard de métricas.

---

## 7. Documentação Relacionada

- [ARCHITECTURE.pt_pt.md](ARCHITECTURE.pt_pt.md) — mapa de módulos e visão geral do design.
- [code-review-ia.pt_pt.md](code-review-ia.pt_pt.md) — os fluxos de revisão que leem e gravam o cache.
- [fix-command.pt_pt.md](fix-command.pt_pt.md) — como a última revisão em cache alimenta patches revistos.
- [metricas-telemetria.pt_pt.md](metricas-telemetria.pt_pt.md) — backfill do cache no ledger de uso e no dashboard.
