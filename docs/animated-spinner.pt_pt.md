# 🌀 Spinner Animado e Thinking Words

Enquanto uma chamada de IA está em curso, o GitPR mantém o terminal vivo com um pequeno spinner animado: um glifo braille magenta ao lado de uma "thinking word" que vai sendo descoberta letra a letra. Todo o efeito vive em `src/spinner.py` e corre numa thread em background, por isso nunca atrasa a chamada que acompanha.

---

## 1. Como Funciona

`Spinner(quiet=False)` é dono de uma thread daemon. `start()` lança a animação e `stop()` faz join na thread (timeout de 0,5 s) e limpa a linha com uma sequência ANSI de apagamento.

- **Quadros braille:** o glifo percorre `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` em magenta.
- **Descoberta da palavra:** a parte ainda oculta da palavra é substituída por caracteres aleatórios de `A-Z`, `0-9` e `!@#$` até a letra ser revelada.
- **Ciclo de pontos:** quando a palavra está completa, aparecem `.`, `..`, `...`, e então passa para a palavra seguinte em sequência (dando a volta) com uma nova cor da paleta de 10 cores `WORD_COLORS`.
- **Velocidade adaptativa:** palavras até 15 caracteres revelam 4 quadros por letra a 0,08 s; até 35 caracteres, 2 quadros a 0,06 s; frases mais longas, 1 quadro a 0,04 s.
- **Modo silencioso:** `quiet=True` não inicia thread e não escreve nada, por isso saídas legíveis por máquina (`--format json`, MCP) nunca são corrompidas.

---

## 2. Thinking Words e Idiomas

As palavras são descarregadas de um template por idioma; o sufixo acompanha o idioma da interface (`""` para inglês, `.<lang>` para os restantes).

| Idioma | Template | Palavras |
| :--- | :--- | :--- |
| Inglês (`en_us`) | `templates/gitpr.thinking-words.md` | 264 |
| Português (Brasil) | `templates/gitpr.thinking-words.pt_br.md` | 263 |
| Português (Portugal) | `templates/gitpr.thinking-words.pt_pt.md` | 263 |
| Espanhol (Espanha) | `templates/gitpr.thinking-words.es_es.md` | 263 |
| Francês (França) | `templates/gitpr.thinking-words.fr_fr.md` | 263 |

---

## 3. Actualização Over-The-Air (`THINKING_WORDS_VERSION`)

`_load_thinking_words(force=False)` resolve a lista nesta ordem:

1. `SPINNER_THINKING_WORDS` em `~/.gitpr/.env`, quando não está vazio e `THINKING_WORDS_VERSION` é igual a `__lang_version__`.
2. Descarregamento de `THINKING_WORDS_URL` (timeout de 10 s). Em caso de sucesso as palavras são gravadas de volta separadas por pipe em `SPINNER_THINKING_WORDS` e o marcador `THINKING_WORDS_VERSION` recebe `__lang_version__`.
3. Um `SPINNER_THINKING_WORDS` antigo deixado no `.env` (o descarregamento falhou).
4. `_FALLBACK_WORDS`, dez palavras embutidas localizadas com `__()`.

- O parser ignora linhas que começam com `#` e divide cada linha por `;`; o valor do `.env` aceita `|` também.
- `reload_thinking_words(lang, force=False) -> list` recalcula o sufixo, o URL e `THINKING_WORDS` para `--lang`; tem de correr antes de qualquer `Spinner` ser criado. `force=True` descarrega de novo independentemente do marcador — o botão do ecrã de configuração usa isso.
- Uma falha ao ler o `.env` é engolida: o spinner ainda arranca com o descarregamento ou com a lista de fallback.
- O marcador é um dos marcadores de versão OTA documentados em [version-markers.pt_pt.md](version-markers.pt_pt.md).

---

## 4. Onde o Spinner Corre (e Onde Não Corre)

| Contexto | Feedback |
| :--- | :--- |
| Chamadas de IA no terminal (`-r`, `-f`, `-c`, `-is`, `-b`, `release`, …) | Thread `Spinner` ao lado da chamada |
| `--hook` | `Spinner(quiet=False)` no ramo de hook de `src/main.py` — o spinner clássico é o único feedback |
| TUI de commit (`CommitApp`) | Modal `CommitProgressScreen` (de `src/ui/pr_publish_app.py`), com `sys.stdout` redirecionado para `os.devnull` durante o trabalho de IA |
| Saída consumida por máquinas | `quiet=True` — nada é escrito no stdout |

---

## 5. Personalizar as Palavras

Defina as duas chaves diretamente em `~/.gitpr/.env`:

```bash
# Lista personalizada — separada por pipe ou ponto e vírgula
SPINNER_THINKING_WORDS=Thinking|Analyzing|Reflecting
# Mantenha o marcador igual a __lang_version__ para a lista não ser descarregada de novo
THINKING_WORDS_VERSION=v0.0.47
```

Quando o marcador não corresponde a `__lang_version__`, a execução seguinte descarrega o template outra vez e substitui a lista personalizada.

---

## 6. Documentação Relacionada

- [version-markers.pt_pt.md](version-markers.pt_pt.md) — `THINKING_WORDS_VERSION` e os restantes marcadores OTA.
- [config-tui.pt_pt.md](config-tui.pt_pt.md) — a acção do ecrã de configuração que descarrega as palavras de novo (`force=True`).
- [i18n_explanation.pt_pt.md](i18n_explanation.pt_pt.md) — como a língua é escolhida e a função `__()`.
- [ARCHITECTURE.pt_pt.md](ARCHITECTURE.pt_pt.md) — mapa de módulos e visão de design.
