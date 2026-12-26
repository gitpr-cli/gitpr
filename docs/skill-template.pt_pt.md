# Documentação Técnica: Sistema de Skills e Templates (--skill)

O GitPR utiliza um sistema de **Skills** (Prompt Engineering) que permite personalizar o comportamento da inteligência artificial de acordo com as regras de negócio da sua empresa. Os ficheiros de template atuam como *System Instructions* da IA.

---

## 1. Descarregar os Templates

```bash
gitpr -s
# ou
gitpr --skill
```

Este comando cria os seguintes ficheiros na pasta `.gitpr/skill/` do projeto:

| Ficheiro | Função |
| --- | --- |
| `.gitpr.commit.md` | Regras para geração de mensagens de commit |
| `.gitpr.pr.md` | Estrutura exigida para descrição de Pull Request |
| `.gitpr.review.md` | Foco de arquitetura para code review de diffs |
| `.gitpr.filereview.md` | Regras de coesão para auditoria de ficheiro completo |
| `.gitpr.issue.md` | Estrutura e detalhe para geração de Issues |
| `.gitpr.blame.md` | Foco da análise arqueológica de código |
| `.gitpr.release.md` | Regras para o resumo executivo de IA do `gitpr release` |
| `.gitpr.fix.md` | Regras para transformar achados de revisão em patches (`gitpr fix`) |
| `.gitpr.tests.md` | Regras para geração de suites de teste com IA (`gitpr tests generate`) |
| `.gitpr.explain.md` | Regras para o guia de revisores (`gitpr explain`) |
| `.gitpr.mentor.md` | Regras pedagógicas para explicar achados (`gitpr mentor`) |

**Nota:** O `.gitpr.linter.yml` não é uma skill — é o catálogo de regras do linter, carregado pelo motor do linter e nunca como persona de IA ([Regras Personalizadas do Linter](linter-regras-customizadas.pt_pt.md)).

> **Importante:** O comando `--skill` **nunca sobrescreve** ficheiros locais existentes. Se um `.gitpr.*.md` já existir, ele é preservado.

---

## 2. Como Funciona

Cada comando do GitPR procura automaticamente pelo ficheiro de skill correspondente:

| Comando | Ficheiro de skill usado |
| --- | --- |
| `gitpr -c` | `.gitpr.commit.md` |
| `gitpr` (padrão) | `.gitpr.pr.md` |
| `gitpr -r` / `gitpr -f` | `.gitpr.review.md` |
| `gitpr -r -i arquivo` | `.gitpr.filereview.md` |
| `gitpr -is` | `.gitpr.issue.md` |
| `gitpr -b arquivo` | `.gitpr.blame.md` |
| `gitpr release` | `.gitpr.release.md` |
| `gitpr fix` | `.gitpr.fix.md` |
| `gitpr tests generate` | `.gitpr.tests.md` |
| `gitpr explain` | `.gitpr.explain.md` |
| `gitpr mentor` | `.gitpr.mentor.md` |

Se o ficheiro de skill não existir, o GitPR usa um template interno predefinido.

**Download automático da skill de release:** ao contrário das outras skills (descarregadas apenas via `gitpr -s`), o `.gitpr.release.md` também é descarregado automaticamente na **primeira** execução de `gitpr release`, respeitando o idioma da interface (EN + variantes `pt_br`, `pt_pt`, `es_es`, `fr_fr`). Nunca é descarregado no modo `--format json` (contrato apenas stdout), nunca sobrescreve um ficheiro existente, e uma falha de rede não é fatal (a persona incorporada é usada em vez disso). O ficheiro atua como *system instruction* do resumo executivo da IA — edite-o para personalizar a redação do resumo.

---

## 3. Exemplo de Personalização

**Ficheiro `.gitpr.commit.md`:**

```markdown
Todas as mensagens de commit DEVEM:
- Usar prefixo JIRA obrigatório: [PROJ-1234]
- Seguir Conventional Commits (feat, fix, refactor...)
- Ser escritas em português (Brasil)
- Não exceder 72 caracteres na linha de assunto
```

Depois de criar este ficheiro, todas as execuções de `gitpr -c` seguirão estas regras.

---

## 4. Templates Remotos

Os templates oficiais estão disponíveis em:
```
https://github.com/gitpr-cli/gitpr/tree/main/templates/
```

O comando `--skill` faz download da versão mais recente de cada template do repositório oficial.

> **Nota:** Os ficheiros de skill podem ser commitados no repositório da sua equipa para partilhar as regras com todos os programadores.

---

## 5. Editar pelo ecrã `gitpr config`

O ecrã `gitpr config` tem uma secção **Skills** que lista estes mesmos ficheiros e abre cada um num editor, para ajustar uma regra sem sair do terminal ([Ecrã de Configuração Interativo](config-tui.pt_pt.md), §1.7).

- Uma entrada por skill suportada pelo GitPR — os onze ficheiros `.gitpr.*.md` da secção 1 acima.
- Uma skill que o projeto ainda não tem é listada como **não está neste projeto**, com um botão **📥 Descarregar o template** que vai buscar o template publicado para o seu idioma de interface.
- O `F2` guarda as skills editadas juntamente com as definições do `.env`; o `Ctrl+R` dentro do painel descarta a edição e devolve o texto do disco.
- Cada ficheiro mantém o fim de linha que já tinha, por isso guardar nunca transforma uma linha intocada numa alteração.

Duas coisas ficam de fora dessa lista de propósito: o `.gitpr.linter.yml`, que nenhum comando carrega por este mecanismo ([Regras Personalizadas do Linter](linter-regras-customizadas.pt_pt.md)), e qualquer outro ficheiro que guarde em `.gitpr/skill/` — o ecrã oferece as skills que os comandos leem, não tudo o que a pasta contém.
