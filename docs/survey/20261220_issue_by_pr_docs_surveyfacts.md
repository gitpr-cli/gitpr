# Survey — Documentação e Link CLI de `gitpr -is --pr`

- **Branch:** `feat/issue-by-pr`
- **Data:** 2026-12-20
- **Commits de referência:** `86af6ed` (`feat: create retroactive issues from existing pull requests`), `a68aa7d` (`feat: add cross-repository issue transfer support`)

## Contexto da Tarefa

Após a implementação de `gitpr -is --pr`, o usuário solicitou:
1. Criar a documentação em `docs/` e suas traduções nos demais idiomas acordados.
2. Adicionar referências para o site oficial do GitPR respeitando a regra de links (`?lang=`).
3. Exibir no CLI, quando a issue for criada, o link "saiba mais" apontando para a documentação.

## Fatos Levantados do Codebase

1. **Regra de URLs do site (`src/doc_links.py`):**
   - `DOCS_BASE_URL = "https://gitpr.natanfiuza.dev.br/docs/"`.
   - Inglês omite `?lang=`; demais idiomas usam `?lang=pt_br`, `?lang=pt_pt`, `?lang=es`, `?lang=fr`.
2. **Paridade de documentação (`tests/unit/test_docs_translation_parity.py`):**
   - Todos os `.md` na raiz de `docs/` exigem 4 traduções (`.pt_br`, `.pt_pt`, `.es_es`, `.fr_fr`) com contagem idêntica de headings, linhas `|`, bullets e cercas de código.
3. **Padrão de link no CLI (`src/ui/issue_app.py`):**
   - Ao transferir uma issue (`_on_transfer_choice`), `IssueApp` já usa `get_doc_url("issue-transfer.md")` e exibe `📖 Learn more: {doc_url}`.
4. **Seletor de PRs (`src/ui/pr_picker_app.py`):**
   - `DEFAULT_PR_LIST_LIMIT = 30`, filtros `all` / `open` / `merged` / `closed`, busca textual local por `#number`, título, branch ou estado, atalhos `Enter` e `Esc`.
5. **Ajuda contextual (`src/main.py`):**
   - `HELP_MAP["pr"]` ainda apontava para `get_doc_url("issue-tui-help.md")`.

## Decisões das Rodadas

| Questão | Decisão |
|---------|---------|
| Q1 — Slug da documentação | `issue-by-pr` (`docs/issue-by-pr*.md` nos 5 idiomas) |
| Q2 — Link "saiba mais" no CLI | Apenas no modo `--pr`, via parâmetro `learn_more_doc="issue-by-pr.md"` em `IssueApp` |
| Q3 — Referências para o site | Atualizar os 5 `README*.md`, `HELP_MAP["pr"]` e referências cruzadas em `docs/issue-tui-help.*` e `docs/gitpr-issue-option.*` |
| Q4 — i18n e Testes | Reutilizar a string existente (ou sincronizar os 6 JSONs) e cobrir com testes unitários |
