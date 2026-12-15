# Como construir o roteiro e a narração (passo a passo)

Este é o método usado no vídeo de referência. O resultado são dois arquivos:
- `assets/roteiro.md`: o **plano** (fontes, mapa da gravação, mapa de cenas, pontos de atenção). Modelo em `assets/templates/roteiro-template.md`.
- `video/build/scenes.json`: o **texto falado** por bloco (s0 a s7), que alimenta a voz e as âncoras da edição. Modelo em `assets/templates/scenes-template.json`.

O tom, o vocabulário e a regra dos termos em inglês estão em `narration.md`. Este arquivo trata do **processo**.

---

## Passo 1: reunir as fontes (e só elas)

Use no máximo 3 fontes, e liste-as no topo do roteiro:
1. **O anúncio** (post no X, changelog, release): data, autor, frase oficial e números de engajamento, **com a hora da captura**.
2. **A documentação oficial:** salve o texto em `captures/docs-text.txt` e os prints em modo escuro.
3. **A gravação de tela** do criador usando a ferramenta de verdade.

> Regra: **tudo que a narração afirma vem dessas fontes.** Escreva no roteiro: "Nada foi inventado além disso." Se algo não está nas fontes, ou sai do texto ou vira uma observação em primeira pessoa ("eu fiz no Edge, e funcionou do mesmo jeito").

## Passo 2: mapear a gravação

Assista em **blocos de 8 s** (com margem de ±8 s; o refino quadro a quadro fica para a montagem) e monte a tabela:

| Fonte | Conteúdo | Uso |
|---|---|---|
| 0:56 - 1:04 | PowerShell: `irm .../install.ps1 \| iex` | **Zoom** (Cena 4) |
| 2:08 - 2:48 | Agente executa, janela do YouTube abre | Cena 0 e Cena 6 (x3) |

Marque em cada linha:
- **Zoom:** digitação, comando, resposta do agente. Em tempo real.
- **Acelerar (x2 a x4):** espera, carregamento, agente "pensando".
- **Momento-chave:** resultado, erro, recuperação. É candidato a **gancho**.
- **Cortar ou recortar:** dados pessoais, banners, URL errada, trechos mortos.

Anote também o áudio da gravação (normalmente descartado) e a resolução (2560x1550 com a barra do navegador).

## Passo 3: escolher o arco

### Arco padrão (lançamento ou novidade de ferramenta), 7 capítulos

| Bloco | Capítulo | Pergunta que responde |
|---|---|---|
| s0 | (gancho) | Por que eu devo assistir? |
| s1 | [01] O anúncio | O que saiu, quando e quem está falando disso? |
| s2 | [02] O que é | Como isso funciona, em uma frase e em peças? |
| s3 | [03] Instalando | Como eu coloco para rodar? |
| s4 | [04] Conectando | Como eu sei que funcionou? |
| s5 | [05] Demo | O que ela faz na prática, inclusive quando dá errado? |
| s6 | [06] Detalhes | Como eu mantenho o controle e que limites existem? |
| s7 | [07] Vale a pena? | Resumo, link e CTA |

### Arco tutorial (integração, passo a passo)
Mesmo esqueleto, mas os capítulos do meio viram **passos numerados** ("Passo 1: instalar na VPS", "Passo 2: arquivo de configuração"...). Mantenha:
- s0 com o resultado final;
- um bloco de contexto ("por que isso vale a pena" e "o que já existe nativamente e qual a limitação");
- a validação ("Passo N: validar") antes do resultado;
- o fechamento.

Regras do arco:
- **O gancho mostra o resultado mais impressionante**, não a instalação.
- **A demo é o clímax** e fica depois da instalação. Ela tem duas tentativas: uma fácil, que dá certo, e uma difícil, que erra e se recupera.
- O gancho **promete** o momento de tensão da demo ("fica até o final, porque tem uma parte em que o agente dá erro...").

## Passo 4: orçar o tempo

O alvo é **~4 min de fala**, que com os cartões dá ~4 a 4:30 de vídeo. Ritmo final: ~200 palavras/min depois do jumpcut (o TTS cru sai a ~180).

| Bloco | Palavras | Fala final | Observação |
|---|---|---|---|
| s0 | 80-90 | ~20 s | o mais rápido |
| s1 | 80-90 | ~28 s | |
| s2 | 100-115 | ~33 s | |
| s3 | 110-125 | ~44 s | mais lento: comando lido em voz alta |
| s4 | 55-65 | ~20 s | |
| s5 | 140-160 | ~44 s | o maior bloco |
| s6 | 70-80 | ~20 s | |
| s7 | 75-85 | ~25 s | |
| **Total** | **~780** | **~4 min** | |

Duração do vídeo = gancho (0,12 + fala + 0,30) + 2,6 (título) + Σ(0,45 + fala + 0,35) por bloco. O cartão de capítulo (1,2 s) fica sob o início da fala e não soma (ver `cortes.md` §3). Se a fala passar de 5 min, corte s2 e s6 antes de mexer na demo.

## Passo 5: montar o mapa de cenas

Uma linha por bloco, com 5 colunas. Primeiro o plano, depois o texto:

| # | Tempo | Visual | Narração (pt-BR) | Motion |
|---|---|---|---|---|
| 5 | 3:00 - 3:40 | **[04] Conectando.** `chapter-04` → fonte 72-112 s (tela "Connected", Settings) → fonte 112-120 s (`/status`) | "Voltou pra página da extensão: Connected! ..." | zoom no `/status`; chip `● 1 MCP · browse Connected` verde |

- **Visual:** a sequência de shots com os segundos da fonte (do mapa da gravação) ou o nome do cartão/print.
- **Motion:** zoom, chips (com o texto exato e a cor), destaques na grade, lower third.
- Marque com `[ZOOM IN digitando]` dentro da narração o ponto onde o terminal amplia.

## Passo 6: escrever a narração amarrada à imagem

Este é o passo que define o padrão. Cada frase existe para uma imagem.

1. **Uma frase = um shot (ou um chip).** Ao mudar de imagem, comece uma frase nova. Um shot de 4 a 5 s equivale a 1 ou 2 frases curtas (ritmo em `cortes.md`).
2. **As primeiras 2 a 4 palavras de cada frase são a âncora de corte.** O build posiciona o shot com `A(bloco, "o agente chama")`. Por isso:
   - a abertura precisa ser **única no bloco** (se repetir, a edição precisa de `nth`);
   - prefira aberturas com palavras distintivas: "Bora instalar.", "No Windows,", "Olha que legal:", "Mas calma,", "Tudo isso sem".
3. **Fale do que está na tela enquanto está na tela.** Use dêiticos: "esse comando aqui", "olha", "repara", "presta atenção", "na tela". Nunca descreva uma imagem que já saiu ou que ainda não entrou.
4. **O chip resume a frase que o dispara**, em 2 a 6 palavras, e entra na palavra-chave:
   - fala "O agente chama browse_session_new, que abre uma sessão." → chip `✓ browse_session_new`
   - fala "toma um erro, vermelho na tela, ajusta o código e tenta de novo" → chip `✗ erro → ajusta o código → tenta de novo`
   - fala "Eu não encostei no mouse." → chip `0 cliques meus`
5. **Listas viram destaques.** Se a frase enumera recursos que estão na grade de 8, cada item citado acende a caixa azul na hora em que é dito (por isso cite **na ordem** em que pretende destacar).
6. **Comandos são lidos por partes e devagar**, com o terminal em zoom: "{irm|i érre eme}, o endereço do instalador, pipe, {iex|i é xis}."
7. **Feche cada bloco com uma ponte** para o próximo: "Tudo pronto. Agora a parte que importa." · "Mas calma, que fica melhor."
8. **Use números do anúncio arredondados para baixo** com "mais de", por extenso.

### Exemplo real (s5, demo): frase → âncora → imagem

| Trecho da fala | Âncora | Shot | Overlay |
|---|---|---|---|
| "Prompt na tela: abre o meu canal..." | (início) | prompt sendo digitado, zoom animado 2.0 | n/a |
| "O agente chama browse_session_new..." | `o agente chama` | punch-in 1.8 na chamada | chip verde `✓ browse_session_new` na palavra |
| "Depois, browse_execute: é código Playwright..." | `depois browse_execute` | punch-in 1.8 | chip verde `✓ browse_execute` |
| "Uma janela do Chrome abre sozinha..." | `uma janela do chrome` | navegador abrindo | chip azul `i o Chrome avisa...` em "o próprio navegador" |
| "Ele lê a página, extrai os títulos e responde..." | `ele lê a página` | resposta com zoom 2.0 | chip verde `✓ achou o último vídeo` |
| "Eu não encostei no mouse." | `eu não encostei` | espera acelerada | chip `0 cliques meus` |
| "Mas calma, que fica melhor. Agora eu edito o prompt..." | `mas calma` | 2º prompt com zoom | n/a |
| "...toma um erro, vermelho na tela..." | `toma um erro` | erro na tela | chip vermelho `✗ erro → ...` |
| "Sem eu falar nada! E no final, ele acha..." | `sem eu falar` | resposta final com zoom | chip verde `✓ achou o primeiro vídeo` em "ele acha" |
| "Tudo isso sem chave de API..." | `tudo isso sem` | B-roll do resultado | chip `0 cliques meus` |

## Passo 7: passar para o `scenes.json`

- Uma chave por bloco (`s0` a `s7`), com o texto corrido (sem as marcações `[ZOOM IN]`).
- Aplique o markup `{exibido|falado}` onde o TTS erra: nomes de ferramentas com `_`, siglas lidas letra a letra, comandos e marcas com pronúncia diferente.
- Números falados por extenso. Termos técnicos em inglês continuam em inglês.
- Voz: `pt-BR-AntonioNeural`, `rate +10%`, `pitch +0Hz` (edge-tts). Com a voz clonada, o mesmo arquivo serve.

## Passo 8: revisar o texto antes de gerar a voz

- [ ] Li em voz alta, bloco por bloco, sem tropeçar
- [ ] Cada fato confere com uma das fontes (números com "mais de" e data da captura)
- [ ] Contagem de palavras por bloco dentro do orçamento (Passo 4)
- [ ] Toda mudança de imagem tem uma abertura de frase única
- [ ] Cada chip tem a frase-gatilho e o texto exato definido
- [ ] Gancho: resultado + nome do produto + "neste vídeo eu te mostro..." + promessa de "fica até o final"
- [ ] Fechamento: "Resumindo:" + link na descrição + pergunta nos comentários + "Valeu, e até o próximo!"
- [ ] Nenhum termo técnico traduzido; nenhum superlativo sem fonte
- [ ] Pontos de atenção anotados: dados pessoais, URLs erradas, números datados

## Passo 9: gerar, cortar e conferir a voz

1. `narration.py` (edge-tts) ou `voice_dub.py` (voz clonada). Na voz clonada, um `sN_rejected.json` indica que o áudio não bateu com o texto: o script refaz sozinho, mas se insistir, simplifique a frase indicada.
2. `jumpcut.py` para encurtar as pausas.
3. Confira a duração por bloco contra o orçamento. Se algum bloco ficou longo demais para o material da gravação (shots acima de 8 s ou velocidade travada em 6x), **reescreva o texto**, não estique a imagem.
4. Ouça os `sN_cut.wav` procurando palavras cortadas e pronúncias erradas de termos em inglês. Corrija com o markup e gere só aquele bloco de novo (`narration.py ... s3` ou `voice_dub.py s3`).

## Passo 10: fechar o `roteiro.md`

Complete a seção **Pontos de atenção**:
- o que ainda precisa de conferência quadro a quadro na montagem;
- o áudio da gravação (descartado?);
- os dados pessoais visíveis e o plano para eles (recorte ou desfoque);
- os erros na gravação (ex.: URL com domínio errado), e se ficam ou saem;
- os números com a data da captura.
