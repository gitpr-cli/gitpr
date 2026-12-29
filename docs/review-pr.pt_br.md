# Documentação Técnica: Revisão de Pull Request Remoto (gitpr review-pr)

`gitpr review-pr <number>` revisa um pull request que já está aberto na forge, buscando o diff direto da API. A branch em revisão não precisa existir na sua máquina — o comando nunca faz checkout dela, nunca a baixa, nunca troca de branch e nunca modifica a sua árvore de trabalho. É o modo para quem foi convidado a revisar o pull request de outra pessoa, onde o código a ler está do outro lado da rede.

A revisão em si não é um segundo motor: é o `gitpr -r` com o diff vindo de outro lugar. A mesma chamada de IA, a mesma skill `.gitpr.review.md` (mais o contexto da policy ativa), as mesmas regras do linter e a mesma renderização de relatório — por isso uma revisão remota e uma local do mesmo diff leem de forma idêntica. Desde que baseline e policy foram adicionados a todo fluxo de revisão, a revisão remota também resolve a policy ativa e aplica o baseline antes de qualquer chamada de rede (§4), acrescenta uma avaliação de risco ao `.txt` (§5) e, com `--post-comment`, publica apenas parte do relatório (§7).

---

## 1. Visão Geral

O subcomando é uma adição à CLI, não uma mudança nela: toda opção legada mantém seu significado, e os fluxos locais (`gitpr -r`, `gitpr -f`, `gitpr fix`) não são afetados por ele. Ler é o padrão — sem nenhuma flag, a forge é apenas *lida*, e nada é publicado em lugar algum.

A execução resolve as coisas em uma ordem fixa: a policy ativa (§4.1), a forge e seu token (§3), o gate de baseline antes da primeira requisição de rede (§4.2), depois o pull request e seu diff, a chamada de IA, o linter (somente regras YAML) e — apenas quando `--post-comment` é informado — o comentário.

### 1.1 Referência de Comando — `gitpr review-pr`

Todas as opções do subcomando, como mostrado por `gitpr review-pr -h` (ou `--help`):

```bash
gitpr review-pr 123                    # revisa o pull request e grava o .txt
gitpr review-pr 123 --provider deepseek  # revisa com um motor de IA específico
gitpr review-pr 123 --post-comment     # publica também a revisão no pull request
```

| Opção | Descrição |
| --- | --- |
| **`<number>`** | O número do pull request como mostrado na forge (`123`). Obrigatório, e inteiro — um argumento não numérico é erro de uso |
| **`--provider <name>`** | Força o motor de IA desta execução (`gemini`, `deepseek` ou `ollama`). Sem ele, o padrão configurado é usado |
| **`--post-comment`** | Publica a revisão como comentário no pull request. **Sem ele, a forge nunca é escrita** |

| Característica | Descrição |
| --- | --- |
| **Fonte de dados** | O diff servido pela API da forge para aquele pull request — nunca o diff da sua árvore de trabalho |
| **Forge** | A que o `gitpr --init` configurou (GitHub, GitLab, Bitbucket). O Azure DevOps é recusado — ver §3 |
| **Chamada de IA** | Uma chamada, no modelo avançado do provedor configurado, com cache em `review/`; a chave de cache recebe escopo pelo número do pull request e pela policy ativa (§2.4) |
| **Arquivos gravados** | `{branch}_{datetime}_PR_REVIEW.txt` em `.gitpr/reports/review/` (ou onde `OUTPUT_FILE_NAME_REVIEW` apontar) |
| **Publicado** | Nada, a menos que `--post-comment` seja informado — e o comentário só é criado depois que a revisão teve sucesso |
| **Árvore local** | Sem checkout, sem fetch, sem troca de branch, sem modificação. Uma etapa compartilhada ainda lê a árvore local: os nomes dos arquivos de documentação alterados usados como metadados do prompt (§2.3) |
| **Policy e baseline** | Resolvidos antes da rede; uma policy inválida ou um baseline inutilizável interrompe a execução com código de saída 1 (§4) |
| **Avaliação de risco** | Calculada depois da revisão e gravada somente no `.txt`, nunca no comentário (§5) |
| **Código de saída 1** | Policy inválida, nenhuma forge configurada ou forge não resolvível, forge sem diff revisável, baseline inutilizável, pull request inexistente, não aberto ou ilegível, diff vazio ou todo filtrado, API inalcançável, nenhuma chave de IA, a IA não devolvendo nada, ou um comentário que não pôde ser publicado |

---

## 2. O Que É uma Revisão Remota

### 2.1 O Diff Vem da API

A forge é consultada primeiro pelos metadados do pull request, depois pelo seu diff:

| Passo | O que ele estabelece |
| --- | --- |
| `get_pull_request` | Que o número existe, em que estado está e quais branches ele une |
| `get_pull_request_diff` | O diff unificado a revisar |

Resolver o número diretamente é o que torna "não existe" distinguível de "foi mesclado semana passada": listar pull requests abertos devolve apenas os abertos, então um número ausente dessa lista poderia ser qualquer uma das duas coisas. Os metadados também fornecem as duas branches que o relatório precisa nomear.

A consulta de metadados não é enfeite — é o que impede um número obsoleto de gastar tokens (§6.2).

### 2.2 O Diff É Normalizado

Um diff que nunca passou pelo git chega na forma que a forge escolheu enviar. Quatro coisas são resolvidas antes de a IA vê-lo:

| Passo | Por quê |
| --- | --- |
| **Fins de linha unificados em LF** | GitLab e Bitbucket servem CRLF em branches escritas no Windows, e o chunker divide em `^diff --git a/`, que um `\r` perdido desalinha |
| **O conteúdo é confirmado como diff** | Um provedor que declara servir diffs mas responde com prosa para aqui, em vez de ser revisado como se fosse código; qualquer coisa com uma linha `diff --git` ou `@@` passa |
| **Hunks binários recolhidos** | As seções sobreviventes passam por `collapse_binary_hunks`, então um blob binário que escapou dos globs de caminho nunca chega ao modelo como uma sequência de caracteres U+FFFD |
| **Smart excludes aplicados** | Os lockfiles e assets minificados são filtrados do diff *revisado*, não de um diff local (§2.3) |

### 2.3 O Smart Excludes Roda em Python Aqui

Todo diff local recebe o smart-excludes aplicado pelo próprio git, como pathspecs `:(exclude)`. Um diff que chega pela API nunca passa pelo git, então os mesmos padrões são aplicados em Python, seção por arquivo, e os arquivos descartados são nomeados em um aviso:

```text
⚠️  3 file(s) skipped by the smart excludes: package-lock.json, poetry.lock, dist/app.min.js
```

A lista de padrões é a mesma que os fluxos locais usam (`~/.gitpr/conf/gitpr.smart-excludes.json`, mesclada com a `.gitpr/conf/gitpr.smart-excludes.json` local do projeto quando presente), e o `GITPR_SKIP_SMART_EXCLUDES` também a desativa aqui. Um pull request em que todos os arquivos são lockfile não tem nada restante para revisar, e o comando diz isso em vez de enviar um diff vazio ao modelo.

O motor compartilhado consulta o repositório local para uma peça de metadados. Com `action_type="review"`, `generate_pr_content` chama `get_changed_docs_list()`, que executa `git diff --name-only HEAD --` na árvore local e filtra o resultado pelos padrões de documentação. Quando a árvore local tem ao menos um arquivo de documentação alterado, a execução imprime:

```text
📄 2 documentation file(s) excluded from diff (Smart Excludes).
📚 Learn more: https://gitpr.natanfiuza.dev.br/docs/smart-excludes
```

Esses nomes de arquivo — só os nomes, nunca o conteúdo — são prefixados à instrução de sistema sob `Changed documentation (content excluded from diff):`. São metadados locais e não têm efeito sobre qual diff é revisado: o diff continua vindo da API, e uma árvore local limpa (ou sem `.md` alterados) não imprime nada extra.

### 2.4 O Cache É Separado do da Revisão Local

A chave do cache MD5 é construída a partir do prompt, e um prompt é construído a partir do diff — então uma revisão remota de uma branch que por acaso está em checkout local produziria um prompt byte a byte idêntico e seria respondida pela revisão local em cache. Por isso o fluxo remoto acrescenta um escopo à chave de cache:

```text
::diff-source::pr-123
```

A chave completa é `prompt + cache_scope + policy.cache_scope()`: enquanto um policy pack está ativo, a policy também contribui com `::policy::<name>@<version>::<checksum>` (§4.1). O escopo é acrescentado **somente** à chave de cache — nunca ao texto enviado à IA. A consequência para quem já usa o GitPR é zero: os fluxos locais passam um escopo vazio, então suas chaves continuam byte a byte iguais às de sempre, e nenhuma entrada de cache existente é invalidada. Um acerto de cache imprime `⚡ Response retrieved from local cache.` e pula a chamada de IA.

### 2.5 O Diff Revisado É Registrado

A revisão é guardada no cache junto do diff que a produziu, e é isso que permite ao `gitpr fix` corrigir a revisão que foi de fato revisada, em vez de recalcular um diff da sua árvore. Numa revisão remota isso não é uma conveniência, mas a única fonte correta: a branch pode não existir localmente. Veja a [documentação do Comando de Correção](fix-command.pt_br.md) para o que o lê de volta.

O registro é arquivado sob o repositório e a branch em que **você está** — os mesmos campos que toda revisão em cache carrega, porque é o que o `gitpr fix` resolve para encontrá-la. As branches do próprio pull request são registradas dentro da entrada (como o `{branch}` do nome do relatório e na origem do diff), mas não a endereçam: revisar o PR #123 estando em `develop` arquiva a revisão sob `develop`.

---

## 3. Quais Forges Podem Ser Revisadas

Uma revisão precisa de um diff unificado, e nem toda forge serve um.

| Forge | Revisão remota | Por quê |
| --- | --- | --- |
| **GitHub** | Sim | `GET /repos/{owner}/{repo}/pulls/{n}` com `Accept: application/vnd.github.v3.diff` |
| **GitLab** | Sim | `GET merge_requests/{id}/changes`, com os cabeçalhos de arquivo sintetizados (§3.1) |
| **Bitbucket** | Sim | `GET .../pullrequests/{n}/diff` com `Accept: text/plain` |
| **Azure DevOps** | **Não** | Sua API devolve uma lista de arquivos alterados com contagem de linhas, não um diff unificado. Recusado antes de qualquer chamada de rede, com mensagem apontando para a revisão local |

A capacidade é declarada pelo próprio provedor (`supports_reviewable_diff` na `ScmProvider`), então uma forge adicionada depois declara sua própria resposta em vez de ser adivinhada. Atrás dessa flag há uma segunda rede, mais barata: o conteúdo buscado é verificado quanto a estrutura real de diff, então um provedor que declara a capacidade e depois responde com um resumo de arquivos é pego de qualquer forma (§2.2).

### 3.1 GitLab: Os Cabeçalhos de Arquivo São Sintetizados

A API do GitLab devolve o campo `diff` de cada arquivo alterado como um hunk puro, com a identidade do arquivo em campos separados `old_path` / `new_path`. Lido como está, a revisão receberia hunks anônimos — a IA não poderia dizer a que arquivo uma alteração pertence, e nem o filtro de smart-excludes nem o chunker funcionariam, já que ambos se apoiam na linha `diff --git a/…`. O provedor reconstrói esse cabeçalho antes de cada hunk:

```diff
diff --git a/src/app.py b/src/app.py
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,2 @@
```

O GitLab também sinaliza quando truncou um diff por exceder o limite de tamanho da API (`overflow: true`). Um diff truncado não é um diff, então ele é recusado de imediato — `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` — em vez de ser revisado pela metade e o resultado publicado como se fosse inteiro.

---

## 4. Policy e Baseline

Policy packs e o baseline técnico fazem parte de todo fluxo de revisão do GitPR, e a revisão remota participa dos dois sem receber nenhuma flag nova.

### 4.1 A Policy Ativa É Resolvida Primeiro

Antes de tocar na forge, a CLI resolve a policy ativa a partir do `.gitpr/policy.lock.yml` do repositório. Uma policy que não pode ser resolvida interrompe a execução: `❌ {error}` em stderr e código de saída 1. Quando um pack está ativo, o comando imprime `🧭 Policy: {name}@{version}` em azul, a skill de revisão recebe o contexto `review` do pack anexado à sua instrução, e a chave de cache ganha o escopo da policy (§2.4). `GITPR_POLICY_ENABLED=false` desliga o recurso; o modelo completo de pack está na [documentação de Policy Packs](policy-packs.pt_br.md).

### 4.2 O Gate de Baseline Roda Antes da Rede

O baseline é resolvido dentro do use case, antes de `get_pull_request`: `load_baseline(required=True)` roda primeiro. Quando o gate está habilitado (o padrão) e `.gitpr/baseline.json` — ou `GITPR_BASELINE_PATH` — existe, ele é lido junto com os overrides locais em `.gitpr/baseline.overrides.yml` quando `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` está ligado. Um baseline inutilizável (malformado, checksum recusado, overrides malformados) levanta `BaselineError` e interrompe a execução com código de saída 1 antes de qualquer token ser gasto. Com `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` desligado, um arquivo cujo checksum diverge é aplicado mesmo assim e um aviso reporta a divergência (§6.3). Um repositório sem arquivo de baseline roda com o gate inativo: sem anotações, sem linha `🧾` e sem findings de baseline no risco.

### 4.3 Alertas Anotados e a Linha de Baseline

Quando o gate está ativo e o linter produziu findings, cada finding é classificado contra o baseline e cada linha de alerta recebe o prefixo do seu status entre colchetes:

| Prefixo | Significado |
| --- | --- |
| `[new]` | O finding não está registrado no baseline — dívida desta alteração |
| `[existing]` | O finding está registrado no baseline como já conhecido |
| `[ignored]` | Uma decisão de baseline ignora este finding |
| `[accepted_debt]` | O finding está registrado como dívida técnica aceita (com dono e prazo) |

Uma entrada `resolved` — um finding de baseline que não aparece mais — nunca prefixa um alerta; ela aparece apenas na linha de contagem. Um alerta sem correspondência classificada mantém o texto original. Os status viajam com o alerta para o `.txt` e para o comentário.

Duas coisas são construídas a partir da mesma classificação: a CLI imprime a linha de contagem `🧾 Baseline: {counts}` (azul, esmaecida) no terminal — por exemplo `Baseline: 1 new, 3 existing` — e a seção de risco do `.txt` começa com uma cópia em negrito dessa linha. Somente os findings novos (`is_blocking`) alimentam o score de risco; os demais (existing, ignored, accepted_debt) são anexados à avaliação de risco como evidência informacional de peso zero, para que dívida legada não infle o score. O modelo de baseline está descrito na [documentação de Supressões de Baseline](baseline-suppressions.pt_br.md).

---

## 5. Avaliação de Risco

### 5.1 A Seção no `.txt`

Quando `GITPR_RISK_INCLUDE_IN_REVIEW` está ligado (o padrão), a CLI calcula o risco do pull request depois que a revisão retorna e grava uma seção `## ⚡ Risk Assessment` no relatório, antes do bloco do linter e da revisão da IA:

| Elemento | Conteúdo |
| --- | --- |
| Nível e score de risco | `**Risk Level:** \`LEVEL\` \| **Score:** \`{score}/100\` (v{version})` mais a linha de baseline em negrito quando o gate classificou findings |
| Principais fatores de risco contribuintes | Até cinco linhas de evidência, `+N pts` para contribuintes positivos |
| Arquivos críticos / de alto risco | Até oito caminhos de arquivo (mais a contagem do restante) |
| Avisos | Um alerta quando nenhum teste relacionado foi detectado no diff, e os avisos de sinal da análise |

O cálculo de risco nunca levanta uma exceção não tratada: se falhar, o relatório ainda é renderizado sem a seção.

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

Uma falha nessa etapa é silenciada; ela nunca bloqueia a revisão. A avaliação de risco da própria revisão remota na §5.1 é um cálculo separado rodado depois, com os findings de baseline passados (`new_findings`) e o histórico local completo disponível (`include_history=True`).

### 5.3 Ela Não Está no Comentário

A seção de risco existe apenas no `.txt`. O comentário publicado nunca a carrega — veja a nota do gap na §7.

---

## 6. O Relatório, os Avisos e as Falhas

### 6.1 O Relatório

A saída é o mesmo arquivo que a revisão local grava, pelo mesmo código de renderização — a seção de risco (remota), o bloco do linter e a revisão da IA — com uma diferença no nome: o espaço `{branch}` carrega a branch de **origem** do pull request, sanitizada para o sistema de arquivos (`feature/login` vira `feature-login`), porque o relatório pertence à revisão que está sendo revisada e não à branch que por acaso está em checkout. Um pull request sem nome de branch cai em `pr-123`.

```text
✅ Code Review successfully generated: 'feature-login_20260917143210_PR_REVIEW.txt'
```

O arquivo é gravado em `.gitpr/reports/review/` sob o diretório atual (ou onde `OUTPUT_FILE_NAME_REVIEW` apontar). Além dessa linha final de sucesso, uma execução imprime o seguinte:

| Linha | Quando |
| --- | --- |
| `🧭 Policy: {name}@{version}` | Um policy pack está ativo (§4.1) |
| Avisos da resolução de forge | Impressos enquanto a forge é resolvida, antes do pipeline (§6.3) |
| `🧠 File {file} (Skill) found and loaded!` | Um arquivo de skill de revisão foi encontrado e carregado (§8) |
| `📄 {count} documentation file(s) excluded from diff (Smart Excludes).` e `📚 Learn more: …` | A árvore local tem arquivos de documentação alterados (§2.3) |
| `⚡ Response retrieved from local cache.` | A revisão veio do cache e nenhuma chamada de IA foi feita (§2.4) |
| `📦 Huge diff detected! Processing in {count} batches (Map-Reduce)...`, `📚 Understand why: …` e `⏳ Analyzing batch {i}/{n}...` | O diff foi dividido em lotes (somente em cache miss) |
| `🧾 Baseline: {counts}` | O gate de baseline classificou ao menos um finding (§4.3) |
| `⚠️ Attention! Found {count} alerts in the Linter rules.` ou `✅ Local Linter passed with no rule violations!` | O veredito do linter |
| `✅ Code Review successfully generated: '{output_filename}'` | O relatório foi gravado |

O texto da revisão em si nunca é ecoado no terminal, exatamente como nos fluxos locais. As mensagens que vêm da CLI são localizadas pelo idioma da interface; as citadas neste documento são as originais em inglês.

### 6.2 Recusas Que Não Custam Nada

Tudo o que o usuário pode resolver é recusado **antes** de a IA ser chamada, então um número errado, um pull request fechado ou uma forge com o token errado não custam token algum:

| Situação | Mensagem |
| --- | --- |
| A policy ativa não pode ser resolvida | `❌ {error}` em stderr, saída 1 |
| O repositório não tem remote origin | `❌ Remote repository not identified to create the pull request via API.` |
| A forge não pode ser resolvida ou o remote não pode ser interpretado | `⚠️ {error}`, saída 1 |
| O baseline existe mas não pode ser aplicado | A mensagem do gate de baseline (`BaselineError`), saída 1 |
| A forge não serve um diff revisável | `{provider} does not serve a reviewable diff: its API returns a list of changed files instead of a unified diff. Review this pull request locally, or use a forge that serves diffs.` |
| O número não existe | `Pull request #123 was not found in {repo}.` |
| O token não consegue lê-lo (401/403) | `No permission to read pull request #123 in {repo}. Check the token configured for {provider} (gitpr --init).` |
| Qualquer outro erro ao ler o pull request | `Could not read pull request #123: {error}` |
| Está fechado ou mesclado | `Pull request #123 is not open (state: closed). Only open pull requests can be reviewed.` |
| Não foi possível buscar o diff | `Could not fetch the diff of pull request #123: {error}` |
| O GitLab truncou o diff | `GitLab truncated the diff of merge request !123 (it exceeds the API size limit). Review it locally instead.` |
| O diff voltou vazio | `Pull request #123 has no diff to review.` |
| Voltou como resumo de arquivos | `{provider} returned a file summary instead of a diff for pull request #123. It cannot be reviewed.` |
| Todos os arquivos casaram com o smart excludes | `Every file of pull request #123 matches the smart excludes — nothing left to review.` |
| O modelo não devolveu nada utilizável | `The AI returned no review for pull request #123.` |
| O comentário não pôde ser publicado | A mensagem `ScmProviderError` da forge, saída 1, nenhum relatório gravado (§7) |

Os estados abertos entre as forges suportadas — GitHub `open`, GitLab `opened`, Azure `active`, Bitbucket `OPEN` — são comparados sem diferenciar maiúsculas, então uma única verificação cobre todos. Um provedor que não reporta estado algum é deixado passar, em vez de recusado por um campo que nunca prometeu.

### 6.3 Avisos

Avisos são coisas que o usuário deve saber e que não interromperam a execução. Eles são coletados na lista `warnings` do resultado e impressos no terminal como `⚠️  {warning}` (amarelo) depois que a execução tem sucesso. Eles **não** são publicados dentro do comentário — o corpo do comentário é apenas os alertas anotados, a revisão da IA e o rodapé (§7). Avisos da resolução de forge são impressos assim que as configurações são resolvidas, antes do pipeline.

| Aviso | Quando |
| --- | --- |
| `{path} does not match its own checksum and was applied anyway because GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH is off.` | Um arquivo de baseline com checksum divergente foi aplicado porque a guarda está desabilitada (§4.2) |
| `{count} file(s) skipped by the smart excludes: {files}` | O filtro descartou ao menos um arquivo |
| `Large diff: processed in {count} batches (map-reduce).` | O diff é grande o bastante para o motor dividi-lo |
| `Review published as a comment on pull request #123.` | `--post-comment` publicou o comentário com sucesso |
| Avisos da resolução de forge (por exemplo, um host não reconhecido caindo em GitHub) | Impressos enquanto a forge é resolvida; repetidos em toda execução até `gitpr --init` gravar um override |

A contagem de lotes é perguntada ao chunker, e não observada na linha de terminal do motor, porque a tool MCP não tem terminal de onde lê-la. Um chunker que falha ao responder não é uma falha: o aviso é uma cortesia e nunca o motivo de uma execução morrer.

### 6.4 Uma Execução Que Falha Não Grava Nada

Qualquer falha sai com código 1, imprime o motivo em stderr e **não grava relatório** — um `.txt` em disco significa que uma revisão existe, e "a revisão falhou" nunca pode parecer "a revisão não encontrou nada". O comando também nunca tenta de novo: o pipeline levanta antes do motor, então não há uma segunda chamada a pagar. Um comentário que falha segue a mesma regra: o erro propaga antes de o relatório ser renderizado, então o `.txt` também não é gravado (§7).

---

## 7. Publicação — `--post-comment`

Com `--post-comment`, a revisão é publicada como comentário no próprio pull request. É um comentário, criado depois que a revisão teve sucesso e o linter rodou, e é **sempre um comentário novo** — uma revisão anterior da mesma ferramenta fica onde está, porque sobrescrever um comentário ao qual alguém pode ter respondido não é uma decisão deste comando.

O corpo é composto pelos alertas anotados do linter e pela revisão da IA pelo mesmo `compose_review_content` que a revisão local usa, mais um rodapé:

```markdown
## 🚨 Local Static Analysis Alerts (YAML Rules)

- [new] 🚨 console.log usage detected in app.js (Line 42)

---

## 🤖 AI Code Review

…

---

*Automated review by GitPR 1.10.1 — AI provider: Gemini. AI-generated content: verify before acting on it.*
```

O rodapé existe porque o comentário cai no pull request de **outra pessoa**: quem nunca rodou o comando não tem outra forma de saber que um modelo o escreveu. Sua versão é a `__version__` instalada, o nome do provedor é capitalizado (`gemini` vira `Gemini`), e a frase é localizada como toda outra mensagem do GitPR. As linhas de alerta carregam o prefixo de baseline `[status]` quando o gate as classificou (§4.3).

O comentário **não** é o relatório inteiro. Apenas os alertas anotados, a revisão e o rodapé são publicados; o restante existe somente no `.txt`:

| Conteúdo só do relatório | Por que não está no comentário |
| --- | --- |
| `## ⚡ Risk Assessment` | Calculada no lado da CLI e passada somente ao renderizador do relatório (§5) |
| Linha `🧾 Baseline: {counts}` | Impressa pela CLI e prefixada (em negrito) à seção de risco do `.txt` (§4.3) |
| Avisos (`⚠️  {warning}`) | Impressos somente no terminal (§6.3) |
| `🧭 Policy: {name}@{version}` | Impressa somente no terminal (§4.1) |

Fechar esse gap seria uma mudança no construtor do comentário, não nesta documentação; esta nota descreve o comportamento como ele é hoje.

Nenhum SHA de commit aparece nele. O resultado da forge não carrega nenhum, e inventar um em um comentário público seria pior do que omiti-lo.

Se a revisão falha, nada é publicado — o comentário só existe depois de uma revisão que produziu algo. Se o *comentário* falha (um token que lê mas não escreve), o `ScmProviderError` propaga, a CLI imprime `❌ {exc}` em stderr e sai com código 1, e — porque o relatório só é renderizado depois que `review_remote_pr` retorna — nenhum `.txt` é gravado: a revisão fica no cache, mas não foi publicada nem salva.

---

## 8. Template de Skill — `.gitpr.review.md`

A revisão remota usa a mesma instrução de sistema que a local: `.gitpr.review.md` (persona e foco da revisão), baixada por `gitpr --skill` — ciente do idioma e sem sobrescrever um arquivo existente. Quando o arquivo é encontrado, a execução imprime `🧠 File {file} (Skill) found and loaded!`; sem `.gitpr.review.md`, o legado `.gitpr.md` em `.gitpr/skill/` é usado como fallback, e sem nenhum dos dois o motor cai na persona de revisor embutida. Enquanto um policy pack está ativo, o contexto de revisão do pack é anexado à instrução da skill (§4.1), e o contexto determinístico de risco também é anexado (§5.2). Não há um tipo de skill específico do remoto; uma revisão que lesse diferente dependendo de onde o diff veio anularia o propósito de compartilhar o motor.

---

## 9. Integração MCP

`review_remote_pr` é a 14ª tool MCP e é **somente leitura**: ela revisa um pull request aberto e devolve a revisão e os alertas do linter, e não tem como publicar nada. Não existe argumento `post_comment`, de propósito — uma tool que um agente chama por conta própria não pode ser capaz de escrever no pull request de alguém.

```json
{"status": "success", "pr_number": 123, "pr_url": "…", "head_branch": "feature/login",
 "base_branch": "main", "origin": "remote_pr", "linter": {…}, "warnings": [], "review": "…"}
```

Diferente da CLI, ela não grava `.txt` — tools MCP não gravam artefatos — e resolve a forge por conta própria, então um repositório sem forge configurada responde com um erro JSON apontando o `gitpr --init` em vez de uma mensagem de terminal: `Remote repository not identified. Run 'gitpr --init' to configure the SCM forge.` ou `No {provider} token is configured for this repository. Run 'gitpr --init' here to add one.` Um `pr_number` não numérico responde `'{pr_number}' is not a pull request number.` O status é `error` com um `message` para cada recusa da §6.2; o gate de baseline ainda roda dentro do use case, e seus erros voltam como JSON de erro. A tool MCP não executa a etapa de resolução de policy da CLI, então não imprime linha `🧭 Policy:`. O payload `linter` carrega as anotações `[status]` quando o gate classificou os alertas, e as linhas de terminal da §6.1 nunca são impressas. Veja a [documentação de Integração MCP](mcp-integration.pt_br.md).

---

## 10. Variáveis de Ambiente

A revisão remota **não introduz variável dedicada**. Ela lê o que o restante da CLI já lê:

- A forge vem de `scm.provider` em `.gitpr/conf/gitpr.config.yml` → detecção pelo remote origin (`gitlab`, `bitbucket`, `dev.azure.com`/`visualstudio.com`, `github`; um host que não nomeia forge cai em `github` com um aviso em toda execução até `gitpr --init` gravar um override) → `github`.
- O token vem do slot da forge escolhida, com o `GITPR_SCM_TOKEN` cru tentado primeiro para toda forge. Os nomes legados aposentados (`GITPR_SCM_PROVIDER`, `GITPR_SCM_TOKEN_ENCRYPTED`, `GITPR_SCM_BASE_URL`) são migrados uma vez para o slot da forge que nomeiam; nenhum leitor usa mais esses nomes.

| Variável | Propósito |
| --- | --- |
| `GITHUB_TOKEN_ENCRYPTED` / `GITLAB_TOKEN_ENCRYPTED` / `BITBUCKET_TOKEN_ENCRYPTED` / `AZURE_DEVOPS_TOKEN_ENCRYPTED` | Slot de token por forge gravado por `gitpr --init` (criptografado com Fernet); o token de uma forge nunca responde por outra |
| `GITHUB_BASE_URL` / `GITLAB_BASE_URL` / `BITBUCKET_BASE_URL` / `AZURE_DEVOPS_BASE_URL` | URL base da API por forge (instâncias auto-hospedadas) |
| `GITPR_SCM_TOKEN` | Token cru e global tentado primeiro para toda forge (override de CI/CD) |
| `GITPR_SCM_ORGANIZATION` / `GITPR_SCM_PROJECT` | Organização e projeto do Azure DevOps (exigidos por aquele provedor) |
| `GITPR_SCM_USERNAME` | Usuário do Bitbucket (App Password = HTTP Basic) |
| `GITPR_SCM_PROVIDER` / `GITPR_SCM_TOKEN_ENCRYPTED` / `GITPR_SCM_BASE_URL` | Nomes legados aposentados, migrados uma vez para o slot da forge que nomeiam (a migração nunca sobrescreve um slot existente) |
| `OUTPUT_FILE_NAME_REVIEW` | Nome do relatório (padrão `{branch}_{datetime}_PR_REVIEW.txt`, em `.gitpr/reports/review/`) |
| `DEFAULT_AI_PROVIDER` | Motor de IA usado quando `--provider` não é informado |
| `GITPR_SKIP_SMART_EXCLUDES` | Desativa o filtro de smart excludes, local ou remoto |
| `GITPR_BASELINE_ENABLED` | `true` por padrão; `false` pula o gate de baseline por completo |
| `GITPR_BASELINE_PATH` | Caminho do arquivo de baseline (padrão `.gitpr/baseline.json`, relativo à raiz do repositório) |
| `GITPR_BASELINE_REQUIRE_LOCKFILE_CHECKSUM_MATCH` | `true` por padrão; um checksum divergente torna o baseline inutilizável, desligado o aplica com um aviso |
| `GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES` | `true` por padrão; `false` ignora `.gitpr/baseline.overrides.yml` |
| `GITPR_POLICY_ENABLED` | `true` por padrão; `false` deixa de seguir o policy pack ativo |
| `GITPR_POLICY_CONTEXT_MAX_CHARACTERS` | Limite do contexto de policy anexado à skill de revisão |
| `GITPR_RISK_INCLUDE_IN_REVIEW` | `true` por padrão; `false` desabilita a seção de risco no relatório e o contexto de risco no prompt |
| `GITPR_MAP_REDUCE_MAX_TOKENS` / `GITPR_MAP_REDUCE_MAX_TOKENS_<PROVIDER>` | Orçamento total de map-reduce específico do provedor (padrão 90.000) |
| `GITPR_MAP_REDUCE_MAX_PART_TOKENS` / `GITPR_MAP_REDUCE_MAX_PART_TOKENS_<PROVIDER>` | Orçamento por lote específico do provedor (padrão 50.000, limitado ao total) |

---

## 11. Documentação Relacionada

* [baseline-suppressions.pt_br.md](baseline-suppressions.pt_br.md) — o gate de baseline, os status e as decisões por trás dele.
* [policy-packs.pt_br.md](policy-packs.pt_br.md) — o manifesto de policy versionado sob o qual a revisão remota roda.
* [risk-scoring.pt_br.md](risk-scoring.pt_br.md) — o score determinístico de risco mostrado no relatório.
* [scm-multiforge.pt_br.md](scm-multiforge.pt_br.md) — a abstração multiforge, credenciais por forge e o assistente `--init`.
* [map-reduce-diff.pt_br.md](map-reduce-diff.pt_br.md) — como diffs enormes são divididos em lotes.
* [code-review-ia.pt_br.md](code-review-ia.pt_br.md) — os modos de revisão local que compartilham este motor.
* [fix-command.pt_br.md](fix-command.pt_br.md) — o que consome o diff registrado de uma revisão.
* [mcp-integration.pt_br.md](mcp-integration.pt_br.md) — o servidor MCP e a tool `review_remote_pr`.
* [smart-excludes.pt_br.md](smart-excludes.pt_br.md) — os padrões de exclusão aplicados ao diff revisado.
