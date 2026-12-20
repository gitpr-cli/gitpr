# Plano de Execução — Documentação e Link CLI para `gitpr -is --pr`

- **Branch:** `feat/issue-by-pr`
- **Data:** 2026-12-20
- **Status:** Entendimento compartilhado confirmado — em execução

## Decisões Confirmadas

1. **Slug da documentação (Q1):** `issue-by-pr` em `docs/` nos 5 idiomas (`.md`, `.pt_br.md`, `.pt_pt.md`, `.es_es.md`, `.fr_fr.md`) com assinatura estrutural idêntica (`tests/unit/test_docs_translation_parity.py`).
2. **Link "saiba mais" no CLI (Q2):** exibir `📖 Learn more: {doc_url}` em `IssueApp` **apenas** no modo `--pr` via parâmetro opcional `learn_more_doc="issue-by-pr.md"` e `get_doc_url(...)` (reaproveitando o mesmo padrão de `issue-transfer.md` e mantendo o link de transferência quando aplicável).
3. **Referências ao site oficial (Q3):** usar a regra de `src/doc_links.py` (`https://gitpr.natanfiuza.dev.br/docs/issue-by-pr` sem `?lang=` em inglês; `?lang=pt_br`, `?lang=pt_pt`, `?lang=es`, `?lang=fr` nos demais idiomas) nos 5 `README*.md`, no `HELP_MAP["pr"]` em `src/main.py` e em referências cruzadas em `docs/issue-tui-help.*` e `docs/gitpr-issue-option.*`.
4. **i18n e Testes (Q4):** reutilizar a chave existente de "Learn more" (ou sincronizar os 6 arquivos `langs/*.json` se houver nova chave) e validar/adicionar testes unitários em `tests/`.
