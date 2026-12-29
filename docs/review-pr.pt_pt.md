# Documentação Técnica: Revisão de Pull Request Remoto (gitpr review-pr)

`gitpr review-pr <number>` revê um pull request que já se encontra aberto na forge, obtendo o seu diff diretamente a partir da API. A branch em revisão não necessita de existir na sua máquina — o comando nunca faz checkout dela, nunca a descarrega, nunca muda de branch e nunca altera a sua árvore de trabalho. É o modo concebido para o revisor convidado para o pull request de outra pessoa, onde o código a analisar reside do outro lado da rede.

A revisão em si não é um segundo motor: é o `gitpr -r` com o diff proveniente de outra origem. A mesma chamada de IA, a mesma skill `.gitpr.review.md` (mais o contexto da policy ativa), as mesmas regras de linter e a mesma renderização de relatório — razão pela qual uma revisão remota e uma revisão local do mesmo diff são interpretadas de forma idêntica. Desde que o baseline e a policy foram adicionados a todos os fluxos de revisão, a revisão remota também resolve a policy ativa e aplica o baseline antes de qualquer chamada de rede (§4), acrescenta uma avaliação de risco ao `.txt` (§5) e, com `--post-comment`, publica apenas parte do relatório (§7).

---

## 1. Visão Geral

O subcomando constitui uma adição à CLI, não uma alteração: todas as opções legadas mantêm o seu significado e os fluxos locais (`gitpr -r`, `gitpr -f`, `gitpr fix`) permanecem inalterados. A leitura é a predefinição — sem quaisquer opções, a forge é apenas *lida* e nada é publicado em local algum.

A execução resolve as coisas por uma ordem fixa: a policy ativa (§4.1), a forge e o seu token (§3), o gate de baseline antes do primeiro pedido de rede (§4.2), depois o pull request e o seu diff, a chamada de IA, o linter (apenas regras YAML) e — apenas quando `--post-comment` é fornecido — o comentário.

### 1.1 Referência de Comandos — `gitpr review-pr`

Todas as opções do subcomando, tal como apresentadas por `gitpr review-pr -h` (ou `--help`):

```bash
gitpr review-pr 123                    # rever o pull request e guardar o .txt
gitpr review-pr 123 --provider deepseek  # rever com um motor de IA específico
gitpr review-pr 123 --post-comment     # publicar também a revisão no pull request
```

| Opção | Descrição |
| --- | --- |
| **`<number>`** | O número do pull request tal como apresentado na forge (`123`). Obrigatório e inteiro — um argumento não numérico constitui erro de utilização |
| **`--provider <name>`** | Força o motor de IA para esta execução (`gemini`, `deepseek` ou `ollama`). Sem ela, é utilizado o padrão configurado |
| **`--post-comment`** | Publica a revisão sob a forma de comentário no pull request. **Sem esta opção, a forge nunca é escrita** |

| Característica | Descrição |
| --- | --- |
| **Origem dos dados** | O diff fornecido pela API da forge para esse pull request — nunca o diff da sua árvore de trabalho |
| **Forge** | A configurada via `gitpr --init` (GitHub, GitLab, Bitbucket). O Azure DevOps é recusado — ver §3 |
| **Chamada de IA** | Uma chamada, no modelo avançado do fornecedor configurado, com cache em `review/`; a chave de cache recebe escopo pelo número do pull request e pela policy ativa (§2.4) |
| **Ficheiros gravados** | `{branch}_{datetime}_PR_REVIEW.txt` em `.gitpr/reports/review/` (ou onde `OUTPUT_FILE_NAME_REVIEW` apontar) |
| **Publicação** | Nenhuma, a menos que `--post-comment` seja fornecido — e o comentário só é criado depois de a revisão ter sido bem-sucedida |
| **Árvore local** | Sem checkout, sem fetch, sem alternância de branch, sem modificação. Uma etapa partilhada ainda lê a árvore de trabalho local: os nomes dos ficheiros de documentação alterados usados como metadados do prompt (§2.3) |
| **Policy e baseline** | Resolvidos antes da rede; uma policy inválida ou um baseline inutilizável interrompe a execução com código de saída 1 (§4) |
| **Avaliação de risco** | Calculada depois da revisão e gravada apenas no `.txt`, nunca no comentário (§5) |
| **Código de saída 1** | Policy inválida, nenhuma forge configurada ou forge não resolvível, forge sem diff revisável, baseline inutilizável, pull request inexistente, não aberto ou ilegível, diff vazio ou todo filtrado, API inacessível, nenhuma chave de IA, a IA não devolvendo nada, ou um comentário que não pôde ser publicado |

---

## 2. O Que É uma Revisão Remota

### 2.1 O Diff Vem da API

A forge é consultada primeiro pelos metadados do pull request, depois pelo seu diff:

| Passo | O que estabelece |
| --- | --- |
| `get_pull_request` | Que o número existe, em que estado se encontra e que branches une |
| `get_pull_request_diff` | O diff unificado a rever |

Resolver o número diretamente é o que torna "não existe" distinguível de "foi integrado na semana passada": listar pull requests abertos devolve apenas os abertos, pelo que um número ausente dessa lista poderia ser qualquer uma das duas coisas. Os metadados fornecem também as duas branches que o relatório precisa de nomear.

O pedido de metadados não é decoração — é o que impede um número obsoleto de gastar tokens (§6.2).

### 2.2 O Diff É Normalizado

Um diff que nunca passou pelo git chega na forma que a forge escolheu enviar. Quatro coisas são resolvidas antes de a IA o ver:

| Passo | Porquê |
| --- | --- |
| **Fins de linha unificados em LF** | GitLab e Bitbucket fornecem CRLF em branches escritas no Windows, e o chunker divide em `^diff --git a/`, que um `\r` perdido desalinha |
| **O conteúdo é confirmado como diff** | Um fornecedor que afirma fornecer diffs mas responde com prosa para aqui, em vez de ser revisto como se fosse código; qualquer coisa com uma linha `diff --git` ou `@@` passa |
| **Hunks binários recolhidos** | As secções sobreviventes passam por `collapse_binary_hunks`, pelo que um blob binário que escapou aos globs de caminho nunca chega ao modelo como uma sequência de caracteres U+FFFD |
| **Smart excludes aplicados** | Os lockfiles e assets minificados são filtrados do diff *revisto*, não de um diff local (§2.3) |

### 2.3 O Smart Excludes É Executado em Python Aqui

Todos os diffs locais recebem o smart-excludes aplicado pelo próprio git, como pathspecs `:(exclude)`. Um diff que chega pela API nunca passa pelo git, pelo que os mesmos padrões são aplicados em Python, secção a secção de ficheiro, e os ficheiros descartados são nomeados num aviso:

```text
⚠️  3 file(s) skipped by the smart excludes: package-lock.json, poetry.lock, dist/app.min.js
```

A lista de padrões é a mesma que os fluxos locais utilizam (`~/.gitpr/conf/gitpr.smart-excludes.json`, combinada com a `.gitpr/conf/gitpr.smart-excludes.json` local do projeto quando presente), e o `GITPR_SKIP_SMART_EXCLUDES` também o desativa aqui. Um pull request em que todos os ficheiros são lockfile não tem nada restante para rever, e o comando di-lo em vez de enviar um diff vazio ao modelo.

O motor partilhado consulta o repositório local para uma peça de metadados. Com `action_type="review"`, `generate_pr_content` chama `get_changed_docs_list()`, que executa `git diff --name-only HEAD --` na árvore local e filtra o resultado pelos padrões de documentação. Quando a árvore local tem pelo menos um ficheiro de documentação alterado, a execução imprime:

```text
📄 2 documentation file(s) excluded from diff (Smart Excludes).
📚 Learn more: https://gitpr.natanfiuza.dev.br/docs/smart-excludes
```

Esses nomes de ficheiro — apenas nomes, nunca o conteúdo — são prefixados à instrução de sistema sob `Changed documentation (content excluded from diff):`. São metadados locais e não têm efeito sobre qual diff é revisto: o diff continua a vir da API, e uma árvore local limpa (ou sem `.md` alterados) não imprime nada de extra.

### 2.4 É Colocada em Cache Separadamente da Revisão Local

A chave da cache MD5 é construída a partir do prompt, e um prompt é construído a partir do diff — pelo que uma revisão remota de uma branch que por acaso está em checkout local produziria um prompt idêntico byte a byte e seria respondida pela revisão local em cache. Por isso o fluxo remoto acrescenta um escopo à chave de cache:

```text
::diff-source::pr-123
```

A chave completa é `prompt + cache_scope + policy.cache_scope()`: enquanto um policy pack está ativo, a policy contribui também com `::policy::<name>@<version>::<checksum>` (§4.1). O escopo é acrescentado **apenas** à chave de cache — nunca ao texto enviado à IA. A consequência para quem já utiliza o GitPR é nula: os fluxos locais passam um escopo vazio, pelo que as suas chaves continuam idênticas byte a byte às de sempre, e nenhuma entrada de cache existente é invalidada. Um acerto de cache imprime `⚡ Response retrieved from local cache.` e ignora a chamada de IA.

### 2.5 O Diff Revisto É Registado

A revisão é guardada na cache juntamente com o diff que a produziu, e é isso que permite ao `gitpr fix` corrigir a revisão que foi efetivamente revista, em vez de recalcular um diff da sua árvore. Numa revisão remota isto não é uma conveniência, mas a única fonte correta: a branch pode não existir localmente. Consulte a [documentação do Comando de Correção](fix-command.pt_pt.md) para saber o que a lê de volta.

O registo é arquivado sob o repositório e a branch em que **se encontra** — os mesmos campos que toda a revisão em cache carrega, porque é o que o `gitpr fix` resolve para a encontrar. As branches do próprio pull request são registadas dentro da entrada (como o `{branch}` do nome do relatório e na origem do diff), mas não a endereçam: rever o PR #123 estando em `develop` arquiva a revisão sob `develop`.

---

## 3. Que Forges Podem Ser Revistas

Uma revisão precisa de um diff unificado, e nem toda a forge fornece um.

| Forge | Revisão remota | Porquê |
| --- | --- | --- |
| **GitHub** | Sim | `GET /repos/{owner}/{repo}/pulls/{n}` com `Accept: application/vnd.github.v3.diff` |
| **GitLab** | Sim | `GET merge_requests/{id}/changes`, com os cabeçalhos de ficheiro sintetizados (§3.1) |
| **Bitbucket** | Sim | `GET .../pullrequests/{n}/diff` com `Accept: text/plain` |
| **Azure DevOps** | **Não** | A sua API devolve uma lista de ficheiros alterados com contagem de linhas, não um diff unificado. Recusado antes de qualquer chamada de rede, com uma mensagem que aponta para a revisão local |

A capacidade é declarada pelo próprio fornecedor (`supports_reviewable_diff` na `ScmProvider`), pelo que uma forge adicionada mais tarde declara a sua própria resposta em vez de ser adivinhada. Por trás dessa flag existe uma segunda rede, mais barata: o conteúdo obtido é verificado quanto à estrutura real de diff, pelo que um fornecedor que declara a capacidade e depois responde com um resumo de ficheiros é apanhado de qualquer forma (§2.2).

### 3.1 GitLab: Os Cabeçalhos de Ficheiro São Sintetizados

A API do GitLab devolve o campo `diff` de cada ficheiro alterado como um hunk puro, com a identidade do ficheiro em campos separados `old_path` / `new_path`. Lido tal como está, a revisão receberia hunks anónimos — a IA não conseguiria dizer a que ficheiro pertence uma alteração, e nem o filtro de smart-excludes nem o chunker funcionariam, já que ambos se apoiam na linha `diff --git a/…`. O fornecedor reconstrói esse cabeçalho antes de cada hunk:

```diff
diff --git a/src/app.py b/src/app.py
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,2 @@
```

O GitLab sinaliza também quando truncou um diff por exceder o limite de tamanho da API (`overflow: true`). Um diff truncado não é um diff, pelo que é recusado de imediato — `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` — em vez de ser revisto pela metade e o resultado publicado como se fosse inteiro.

---

## 4. Policy e Baseline

Os policy packs e o baseline técnico fazem parte de todos os fluxos de revisão do GitPR, e a revisão remota participa em ambos sem receber uma única opção nova.

### 4.1 A Policy Ativa É Resolvida Primeiro

Antes de tocar na forge, a CLI resolve a policy ativa a partir do `.gitpr/policy.lock.yml` do repositório. Uma policy que não pode ser resolvida interrompe a execução: `❌ {error}` em stderr e código de saída 1. Quando um pack está ativo, o comando imprime `🧭 Policy: {name}@{version}` em azul, a skill de revisão recebe o contexto `review` do pack anexado à sua instrução, e a chave de cache ganha o escopo da policy (§2.4). `GITPR_POLICY_ENABLED=false` desativa o recurso; o modelo completo de pack está na [documentação de Policy Packs](policy-packs.pt_pt.md).

### 4.2 O Gate de Baseline É Executado Antes da Rede

O baseline é resolvido dentro do use case, antes de `get_pull_request`: `load_baseline(required=True)` é executado primeiro. Quando o gate está ativo (o padrão) e `.gitpr/baseline.json` — ou `GITPR_BASELINE_PATH` — existe, é lido juntamente com os overrides locais em `.gitpr/baseline.overrides.yml` quando `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` está ligado. Um baseline inutilizável (malformado, checksum recusado, overrides malformados) levanta `BaselineError` e interrompe a execução com código de saída 1 antes de qualquer token ser gasto. Com `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` desligado, um ficheiro cujo checksum diverge é aplicado de qualquer forma e um aviso reporta a divergência (§6.3). Um repositório sem ficheiro de baseline é executado com o gate inativo: sem anotações, sem linha `🧾` e sem findings de baseline no risco.

### 4.3 Alertas Anotados e a Linha de Baseline

Quando o gate está ativo e o linter produziu findings, cada finding é classificado face ao baseline e cada linha de alerta recebe o prefixo do seu estado entre parênteses retos:

| Prefixo | Significado |
| --- | --- |
| `[new]` | O finding não está registado no baseline — dívida desta alteração |
| `[existing]` | O finding está registado no baseline como já conhecido |
| `[ignored]` | Uma decisão de baseline ignora este finding |
| `[accepted_debt]` | O finding está registado como dívida técnica aceite (com dono e prazo) |

Uma entrada `resolved` — um finding de baseline que já não aparece — nunca prefixa um alerta; aparece apenas na linha de contagem. Um alerta sem correspondência classificada mantém o texto original. Os estados viajam com o alerta para o `.txt` e para o comentário.

Duas coisas são construídas a partir da mesma classificação: a CLI imprime a linha de contagem `🧾 Baseline: {counts}` (azul, esbatida) no terminal — por exemplo `Baseline: 1 new, 3 existing` — e a secção de risco do `.txt` começa com uma cópia em negrito dessa linha. Apenas os findings novos (`is_blocking`) alimentam o score de risco; os restantes (existing, ignored, accepted_debt) são anexados à avaliação de risco como evidência informacional de peso zero, para que dívida legada não infle o score. O modelo de baseline está descrito na [documentação de Supressões de Baseline](baseline-suppressions.pt_pt.md).

---

## 5. Avaliação de Risco

### 5.1 A Secção no `.txt`

Quando `GITPR_RISK_INCLUDE_IN_REVIEW` está ligado (o padrão), a CLI calcula o risco do pull request depois de a revisão retornar e grava uma secção `## ⚡ Risk Assessment` no relatório, antes do bloco do linter e da revisão da IA:

| Elemento | Conteúdo |
| --- | --- |
| Nível e score de risco | `**Risk Level:** \`LEVEL\` \| **Score:** \`{score}/100\` (v{version})` mais a linha de baseline em negrito quando o gate classificou findings |
| Principais fatores de risco contribuintes | Até cinco linhas de evidência, `+N pts` para contribuintes positivos |
| Ficheiros críticos / de alto risco | Até oito caminhos de ficheiro (mais a contagem do restante) |
| Avisos | Um alerta quando nenhum teste relacionado foi detetado no diff, e os avisos de sinal da análise |

O cálculo de risco nunca levanta uma exceção não tratada: se falhar, o relatório é ainda renderizado sem a secção.

### 5.2 O Contexto de Risco no Prompt da IA

O motor também calcula uma avaliação de risco para o próprio prompt. Dentro de `generate_pr_content` com `action_type="review"`, quando `GITPR_RISK_INCLUDE_IN_REVIEW` está ligado, o motor constrói um `DiffSource` cuja origem é `remote_pr` (o escopo de cache começa com `::diff-source::`) e chama `execute_calculate_risk(..., include_history=False)` — o diff remoto não tem histórico git local para percorrer. O resumo compacto é anexado à instrução de sistema:

```text
[GitPR Deterministic Risk Assessment]
Score: 42/100 (MEDIUM)
Key Factors: ...
Critical Files: ...
Tests Detected: No
Note: This score is pre-computed locally. Do not alter this score. Prioritize review scrutiny on critical files.
```

Uma falha nesta etapa é silenciada; nunca bloqueia a revisão. A avaliação de risco da própria revisão remota na §5.1 é um cálculo separado executado mais tarde, com os findings de baseline passados (`new_findings`) e o histórico local completo disponível (`include_history=True`).

### 5.3 Não Está no Comentário

A secção de risco existe apenas no `.txt`. O comentário publicado nunca a transporta — ver a nota da lacuna na §7.

---

## 6. O Relatório, os Avisos e as Falhas

### 6.1 O Relatório

A saída é o mesmo ficheiro que a revisão local grava, através do mesmo código de renderização — a secção de risco (remota), o bloco do linter e a revisão da IA — com uma diferença no nome: o espaço `{branch}` transporta a branch de **origem** do pull request, sanitizada para o sistema de ficheiros (`feature/login` torna-se `feature-login`), porque o relatório pertence à revisão que está a ser revista e não à branch que por acaso tem em checkout. Um pull request sem nome de branch recorre a `pr-123`.

```text
✅ Code Review successfully generated: 'feature-login_20260917143210_PR_REVIEW.txt'
```

O ficheiro é gravado em `.gitpr/reports/review/` sob o diretório atual (ou onde `OUTPUT_FILE_NAME_REVIEW` apontar). Para além dessa linha final de sucesso, uma execução imprime o seguinte:

| Linha | Quando |
| --- | --- |
| `🧭 Policy: {name}@{version}` | Um policy pack está ativo (§4.1) |
| Avisos da resolução de forge | Impressos enquanto a forge é resolvida, antes do pipeline (§6.3) |
| `🧠 File {file} (Skill) found and loaded!` | Um ficheiro de skill de revisão foi encontrado e carregado (§8) |
| `📄 {count} documentation file(s) excluded from diff (Smart Excludes).` e `📚 Learn more: …` | A árvore local tem ficheiros de documentação alterados (§2.3) |
| `⚡ Response retrieved from local cache.` | A revisão veio da cache e nenhuma chamada de IA foi feita (§2.4) |
| `📦 Huge diff detected! Processing in {count} batches (Map-Reduce)...`, `📚 Understand why: …` e `⏳ Analyzing batch {i}/{n}...` | O diff foi dividido em lotes (apenas em cache miss) |
| `🧾 Baseline: {counts}` | O gate de baseline classificou pelo menos um finding (§4.3) |
| `⚠️ Attention! Found {count} alerts in the Linter rules.` ou `✅ Local Linter passed with no rule violations!` | O veredito do linter |
| `✅ Code Review successfully generated: '{output_filename}'` | O relatório foi gravado |

O texto da revisão em si nunca é ecoado no terminal, exatamente como nos fluxos locais. As mensagens provenientes da CLI são localizadas pelo idioma da interface; as citadas neste documento são as originais em inglês.

### 6.2 Recusas Que Não Custam Nada

Tudo o que o utilizador pode resolver é recusado **antes** de a IA ser chamada, pelo que um número errado, um pull request fechado ou uma forge com o token errado não custam token algum:

| Situação | Mensagem |
| --- | --- |
| A policy ativa não pode ser resolvida | `❌ {error}` em stderr, saída 1 |
| O repositório não tem remote origin | `❌ Remote repository not identified to create the pull request via API.` |
| A forge não pode ser resolvida ou o remote não pode ser interpretado | `⚠️ {error}`, saída 1 |
| O baseline existe mas não pode ser aplicado | A mensagem do gate de baseline (`BaselineError`), saída 1 |
| A forge não fornece um diff revisável | `{provider} does not serve a reviewable diff: its API returns a list of changed files instead of a unified diff. Review this pull request locally, or use a forge that serves diffs.` |
| O número não existe | `Pull request #123 was not found in {repo}.` |
| O token não o consegue ler (401/403) | `No permission to read pull request #123 in {repo}. Check the token configured for {provider} (gitpr --init).` |
| Qualquer outro erro ao ler o pull request | `Could not read pull request #123: {error}` |
| Está fechado ou integrado | `Pull request #123 is not open (state: closed). Only open pull requests can be reviewed.` |
| Não foi possível obter o diff | `Could not fetch the diff of pull request #123: {error}` |
| O GitLab truncou o diff | `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` |
| O diff voltou vazio | `Pull request #123 has no diff to review.` |
| Voltou como resumo de ficheiros | `{provider} returned a file summary instead of a diff for pull request #123. It cannot be reviewed.` |
| Todos os ficheiros corresponderam ao smart excludes | `Every file of pull request #123 matches the smart excludes — nothing left to review.` |
| O modelo não devolveu nada utilizável | `The AI returned no review for pull request #123.` |
| O comentário não pôde ser publicado | A mensagem `ScmProviderError` da forge, saída 1, nenhum relatório gravado (§7) |

Os estados abertos entre as forges suportadas — GitHub `open`, GitLab `opened`, Azure `active`, Bitbucket `OPEN` — são comparados sem diferenciar maiúsculas, pelo que uma única verificação cobre todos. Um fornecedor que não reporta estado algum é deixado passar, em vez de recusado por um campo que nunca prometeu.

### 6.3 Avisos

Avisos são coisas que o utilizador deve saber e que não interromperam a execução. São recolhidos na lista `warnings` do resultado e impressos no terminal como `⚠️  {warning}` (amarelo) depois de a execução ter êxito. **Não** são publicados dentro do comentário — o corpo do comentário é apenas os alertas anotados, a revisão da IA e o rodapé (§7). Avisos da resolução de forge são impressos assim que as definições são resolvidas, antes do pipeline.

| Aviso | Quando |
| --- | --- |
| `{path} does not match its own checksum and was applied anyway because GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH is off.` | Um ficheiro de baseline com checksum divergente foi aplicado porque a guarda está desativada (§4.2) |
| `{count} file(s) skipped by the smart excludes: {files}` | O filtro descartou pelo menos um ficheiro |
| `Large diff: processed in {count} batches (map-reduce).` | O diff é suficientemente grande para o motor o dividir |
| `Review published as a comment on pull request #123.` | `--post-comment` publicou o comentário com êxito |
| Avisos da resolução de forge (por exemplo, um host não reconhecido a recorrer para GitHub) | Impressos enquanto a forge é resolvida; repetidos em cada execução até `gitpr --init` gravar um override |

A contagem de lotes é pedida ao chunker, e não observada na linha de terminal do motor, porque a tool MCP não tem terminal de onde a ler. Um chunker que falha ao responder não é uma falha: o aviso é uma cortesia e nunca o motivo de uma execução morrer.

### 6.4 Uma Execução Que Falha Não Grava Nada

Qualquer falha sai com código 1, imprime o motivo em stderr e **não grava relatório** — um `.txt` em disco significa que uma revisão existe, e "a revisão falhou" nunca pode parecer "a revisão não encontrou nada". O comando também nunca tenta novamente: o pipeline levanta antes do motor, pelo que não existe uma segunda chamada a pagar. Um comentário que falha segue a mesma regra: o erro propaga antes de o relatório ser renderizado, pelo que o `.txt` também não é gravado (§7).

---

## 7. Publicação — `--post-comment`

Com `--post-comment`, a revisão é publicada como comentário no próprio pull request. É um comentário, criado depois de a revisão ter sido bem-sucedida e o linter ter sido executado, e é **sempre um comentário novo** — uma revisão anterior da mesma ferramenta fica onde está, porque substituir um comentário ao qual alguém pode ter respondido não é uma decisão deste comando.

O corpo é composto pelos alertas anotados do linter e pela revisão da IA pelo mesmo `compose_review_content` que a revisão local utiliza, mais um rodapé:

```markdown
## 🚨 Local Static Analysis Alerts (YAML Rules)

- [new] 🚨 console.log usage detected in app.js (Line 42)

---

## 🤖 AI Code Review

…

---

*Automated review by GitPR 1.10.1 — AI provider: Gemini. AI-generated content: verify before acting on it.*
```

O rodapé existe porque o comentário cai no pull request de **outra pessoa**: quem nunca executou o comando não tem outra forma de saber que um modelo o escreveu. A sua versão é a `__version__` instalada, o nome do fornecedor é capitalizado (`gemini` torna-se `Gemini`), e a frase é localizada como qualquer outra mensagem do GitPR. As linhas de alerta transportam o prefixo de baseline `[status]` quando o gate as classificou (§4.3).

O comentário **não** é o relatório inteiro. Apenas os alertas anotados, a revisão e o rodapé são publicados; o restante existe apenas no `.txt`:

| Conteúdo só do relatório | Por que razão não está no comentário |
| --- | --- |
| `## ⚡ Risk Assessment` | Calculada do lado da CLI e passada apenas ao renderizador do relatório (§5) |
| Linha `🧾 Baseline: {counts}` | Impressa pela CLI e prefixada (em negrito) à secção de risco do `.txt` (§4.3) |
| Avisos (`⚠️  {warning}`) | Impressos apenas no terminal (§6.3) |
| `🧭 Policy: {name}@{version}` | Impressa apenas no terminal (§4.1) |

Fechar essa lacuna seria uma alteração ao construtor do comentário, não a esta documentação; esta nota descreve o comportamento tal como é hoje.

Nenhum SHA de commit aparece nele. O resultado da forge não transporta nenhum, e inventar um num comentário público seria pior do que omiti-lo.

Se a revisão falhar, nada é publicado — o comentário só existe a jusante de uma revisão que produziu algo. Se o *comentário* falhar (um token que consegue ler mas não escrever), o `ScmProviderError` propaga, a CLI imprime `❌ {exc}` em stderr e sai com código 1, e — porque o relatório só é renderizado depois de `review_remote_pr` retornar — nenhum `.txt` é gravado: a revisão fica na cache mas não foi publicada nem guardada.

---

## 8. Template de Skill — `.gitpr.review.md`

A revisão remota utiliza a mesma instrução de sistema que a local: `.gitpr.review.md` (persona e foco da revisão), descarregada por `gitpr --skill` — ciente do idioma e sem sobrescrever um ficheiro existente. Quando o ficheiro é encontrado, a execução imprime `🧠 File {file} (Skill) found and loaded!`; sem `.gitpr.review.md`, o legado `.gitpr.md` em `.gitpr/skill/` é utilizado como fallback, e sem nenhum dos dois o motor recorre à sua persona de revisor integrada. Enquanto um policy pack está ativo, o contexto de revisão do pack é anexado à instrução da skill (§4.1), e o contexto determinístico de risco também é anexado (§5.2). Não existe um tipo de skill específico do remoto; uma revisão que fosse lida de forma diferente consoante a origem do diff anularia o propósito de partilhar o motor.

---

## 9. Integração MCP

`review_remote_pr` é a 14.ª tool MCP e é **apenas de leitura**: revê um pull request aberto e devolve a revisão e os alertas do linter, e não tem forma de publicar nada. Não existe argumento `post_comment`, de propósito — uma tool que um agente chama por sua iniciativa não pode ser capaz de escrever no pull request de alguém.

```json
{"status": "success", "pr_number": 123, "pr_url": "…", "head_branch": "feature/login",
 "base_branch": "main", "origin": "remote_pr", "linter": {…}, "warnings": [], "review": "…"}
```

Ao contrário da CLI, não grava `.txt` — as tools MCP não gravam artefactos — e resolve a forge por conta própria, pelo que um repositório sem forge configurada responde com um erro JSON que nomeia o `gitpr --init` em vez de uma mensagem de terminal: `Remote repository not identified. Run 'gitpr --init' to configure the SCM forge.` ou `No {provider} token is configured for this repository. Run 'gitpr --init' here to add one.` Um `pr_number` não numérico responde `'{pr_number}' is not a pull request number.` O estado é `error` com uma `message` para cada recusa da §6.2; o gate de baseline ainda é executado dentro do use case, e os seus erros voltam como JSON de erro. A tool MCP não executa a etapa de resolução de policy da CLI, pelo que não imprime linha `🧭 Policy:`. O payload `linter` transporta as anotações `[status]` quando o gate classificou os alertas, e as linhas de terminal da §6.1 nunca são impressas. Consulte a [documentação de Integração MCP](mcp-integration.pt_pt.md).

---

## 10. Variáveis de Ambiente

A revisão remota **não introduz variável dedicada**. Lê o que o resto da CLI já lê:

- A forge vem de `scm.provider` em `.gitpr/conf/gitpr.config.yml` → deteção a partir do remote origin (`gitlab`, `bitbucket`, `dev.azure.com`/`visualstudio.com`, `github`; um host que não nomeia forge recorre para `github` com um aviso em cada execução até `gitpr --init` gravar um override) → `github`.
- O token vem do slot da forge escolhida, com o `GITPR_SCM_TOKEN` em bruto tentado primeiro para toda a forge. Os nomes legados retirados (`GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN_ENCRYPTED`, `GITPR_SCM_BASE_URL`) são migrados uma vez para o slot da forge que nomeiam; nenhum leitor utiliza já esses nomes.

| Variável | Propósito |
| --- | --- |
| `GITHUB_TOKEN_ENCRYPTED` / `GITLAB_TOKEN_ENCRYPTED` / `BITBUCKET_TOKEN_ENCRYPTED` / `AZURE_DEVOPS_TOKEN_ENCRYPTED` | Slot de token por forge gravado por `gitpr --init` (encriptado com Fernet); o token de uma forge nunca responde por outra |
| `GITHUB_BASE_URL` / `GITLAB_BASE_URL` / `BITBUCKET_BASE_URL` / `AZURE_DEVOPS_BASE_URL` | URL base da API por forge (instâncias auto-hospedadas) |
| `GITPR_SCM_TOKEN` | Token em bruto e global tentado primeiro para toda a forge (override de CI/CD) |
| `GITPR_SCM_ORGANIZATION` / `GITPR_SCM_PROJECT` | Organização e projeto do Azure DevOps (exigidos por aquele fornecedor) |
| `GITPR_SCM_USERNAME` | Utilizador do Bitbucket (App Password = HTTP Basic) |
| `GITPR_SCM_PROVIDER` / `GITPR_SCM_TOKEN_ENCRYPTED` / `GITPR_SCM_BASE_URL` | Nomes legados retirados, migrados uma vez para o slot da forge que nomeiam (a migração nunca sobrescreve um slot existente) |
| `OUTPUT_FILE_NAME_REVIEW` | Nome do relatório (padrão `{branch}_{datetime}_PR_REVIEW.txt`, em `.gitpr/reports/review/`) |
| `DEFAULT_AI_PROVIDER` | Motor de IA utilizado quando `--provider` não é fornecido |
| `GITPR_SKIP_SMART_EXCLUDES` | Desativa o filtro de smart excludes, local ou remoto |
| `GITPR_BASELINE_ENABLED` | `true` por padrão; `false` ignora o gate de baseline por completo |
| `GITPR_BASELINE_PATH` | Caminho do ficheiro de baseline (padrão `.gitpr/baseline.json`, relativo à raiz do repositório) |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` por padrão; um checksum divergente torna o baseline inutilizável, desligado aplica-o com um aviso |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` por padrão; `false` ignora `.gitpr/baseline.overrides.yml` |
| `GITPR_POLICY_ENABLED` | `true` por padrão; `false` deixa de seguir o policy pack ativo |
| `GITPR_POLICY_CONTEXT_MAX_CHARACTERS` | Limite do contexto de policy anexado à skill de revisão |
| `GITPR_RISK_INCLUDE_IN_REVIEW` | `true` por padrão; `false` desativa a secção de risco no relatório e o contexto de risco no prompt |
| `GITPR_MAP_REDUCE_MAX_TOKENS` / `GITPR_MAP_REDUCE_MAX_TOKENS_<PROVIDER>` | Orçamento total de map-reduce específico do fornecedor (padrão 90 000) |
| `GITPR_MAP_REDUCE_MAX_PART_TOKENS` / `GITPR_MAP_REDUCE_MAX_PART_TOKENS_<PROVIDER>` | Orçamento por lote específico do fornecedor (padrão 50 000, limitado ao total) |

---

## 11. Documentação Relacionada

* [baseline-suppressions.pt_pt.md](baseline-suppressions.pt_pt.md) — o gate de baseline, os estados e as decisões por trás dele.
* [policy-packs.pt_pt.md](policy-packs.pt_pt.md) — o manifesto de policy versionado sob o qual a revisão remota é executada.
* [risk-scoring.pt_pt.md](risk-scoring.pt_pt.md) — o score determinístico de risco mostrado no relatório.
* [scm-multiforge.pt_pt.md](scm-multiforge.pt_pt.md) — a abstração multiforge, credenciais por forge e o assistente `--init`.
* [map-reduce-diff.pt_pt.md](map-reduce-diff.pt_pt.md) — como diffs enormes são divididos em lotes.
* [code-review-ia.pt_pt.md](code-review-ia.pt_pt.md) — os modos de revisão local que partilham este motor.
* [fix-command.pt_pt.md](fix-command.pt_pt.md) — o que consome o diff registado de uma revisão.
* [mcp-integration.pt_pt.md](mcp-integration.pt_pt.md) — o servidor MCP e a tool `review_remote_pr`.
* [smart-excludes.pt_pt.md](smart-excludes.pt_pt.md) — os padrões de exclusão aplicados ao diff revisto.
