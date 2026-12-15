# Cortes: como o vídeo fica rápido e sem silêncios

O princípio que define o ritmo do canal é este:

> **A narração é o relógio do vídeo.** Primeiro a fala é enxugada (sem pausas mortas). Depois a imagem é encaixada **dentro** da duração da fala. A gravação de tela nunca dita o tempo: ela é recortada, acelerada ou congelada para caber no que está sendo dito.

Resultado no vídeo de referência: **244,4 s de vídeo para 235,8 s de fala**. Apenas **8,6 s (3,5%)** do vídeo não têm voz, e mesmo esses têm SFX ou trilha.

Os cortes acontecem em 4 camadas, nesta ordem.

---

## Camada 1: escrita enxuta (antes de gravar qualquer áudio)

O corte mais barato é a palavra que não foi escrita.
- Frases curtas (8 a 12 palavras), uma ideia por frase, sem introduções ("Bom, pessoal, hoje...") nem despedidas longas.
- O vídeo **abre direto no gancho**, sem vinheta antes. O título entra só depois do gancho e dura 2,6 s.
- Pontes de uma frase entre blocos ("Tudo pronto. Agora a parte que importa.") em vez de recapitulações.
- Orçamento de palavras por bloco: ver `roteiro.md` passo 4.
- Na voz sintética, a velocidade já sai **+10%** (`rate: "+10%"`).

## Camada 2: jumpcut no áudio da narração (`scripts/jumpcut.py`)

Remove as pausas longas **dentro** da fala de cada bloco e mantém respiros curtos e regulares, no estilo YouTube.

### Algoritmo
1. Decodifica o áudio do bloco para mono, 44,1 kHz.
2. Mede o RMS em janelas de **10 ms** e marca como silêncio tudo abaixo de **-38 dB**.
3. Junta janelas silenciosas consecutivas em trechos de silêncio.
4. Para cada trecho de silêncio:

| Situação | Ação |
|---|---|
| silêncio no início do arquivo | corta tudo, deixando **0,02 s** antes da 1ª palavra |
| silêncio no fim do arquivo | corta tudo, deixando **0,08 s** depois da última palavra |
| pausa **< 0,25 s** | mantém intacta (é ritmo natural da fala, não pausa) |
| pausa **> 0,5 s** (fim de frase) | encurta para **0,42 s** |
| pausa entre 0,25 e 0,5 s (vírgula) | encurta para **0,22 s** |
| pausa já menor que o alvo | mantém |

5. O corte é feito **no meio da pausa**: metade do respiro alvo fica de cada lado, então nenhuma consoante é comida.
6. Cada emenda ganha um **micro-fade de 6 ms** (entrada e saída) para não estalar.
7. **Remapeia o tempo de cada palavra** para a nova linha do tempo (uma palavra que caía num trecho cortado cola no início do trecho seguinte). Saída: `sN_cut.wav` + `sN_cut.json`, que é o que a edição usa como âncora.

### Efeito real (voz clonada)

| Bloco | Antes | Depois | Cortado |
|---|---|---|---|
| s0 | 23,1 s | 21,1 s | -2,0 s |
| s1 | 31,6 s | 28,0 s | -3,6 s |
| s2 | 36,2 s | 32,6 s | -3,6 s |
| s3 | 48,3 s | 44,3 s | -4,0 s |
| s4 | 23,5 s | 20,3 s | -3,2 s |
| s5 | 48,0 s | 44,1 s | -3,9 s |
| s6 | 22,8 s | 20,2 s | -2,6 s |
| s7 | 27,4 s | 25,1 s | -2,3 s |
| **Total** | **260,8 s** | **235,8 s** | **-25,0 s (-9,6%)** |

Com edge-tts a perda é maior (289,3 → 253,2 s, -12,5%), porque o TTS sintético pausa mais.

### Ajustes, se precisar
- Fala picotada ou palavras com o fim engolido: suba `THR_DB` para -42 ou `TAIL` para 0,10.
- Ainda lento: `KEEP_SENT` 0,36 / `KEEP_COMMA` 0,18 (não desça disso, senão as frases emendam).
- Ouça sempre os `sN_cut.wav` antes de montar.

## Camada 3: a linha do tempo amarrada na fala (`build.py`, `build_timeline`)

Cada bloco ocupa exatamente: `respiro antes + fala cortada + respiro depois`.

| Constante | Valor | Papel |
|---|---|---|
| `narr_off` do gancho (s0) | **0,12 s** | o vídeo abre com imagem já no quadro 0, e a voz entra em 0,12 s |
| `tail` do gancho | **0,30 s** | |
| `TITLE_DUR` | **2,6 s** | único trecho sem fala, coberto pelo sting e pela trilha |
| `CHAPTER_DUR` | **1,2 s** | cartão de capítulo, com whoosh |
| `NOFF` | **0,45 s** | respiro antes da fala de cada bloco |
| `TAIL` | **0,35 s** | respiro depois da última palavra de cada bloco |

**O truque que elimina o "tempo morto" dos capítulos:** o cartão de capítulo fica **dentro** do bloco, não antes dele. O bloco começa com o cartão, e a voz já entra em 0,45 s, **enquanto o cartão ainda está na tela** (ele fica até 1,2 s). Assim o capítulo custa só 0,45 s de silêncio, e não 1,2 s.

```
… fala do bloco anterior ┤0,35├ [CAP 1,2 s ──────────┐ shot 1 ……
                                 ├0,45┤ fala do bloco começa aqui ─────────→
```

Anatomia dos 244,4 s do vídeo de referência:
```
gancho        0,12 + 21,1 + 0,30           = 21,52 s
título        2,6                          =  2,60 s
7 blocos      Σ (0,45 + fala + 0,35)       = 220,3 s  (fala 214,7 + respiros 5,6)
                                           ≈ 244,4 s
silêncio total = 0,12 + 0,30 + 2,6 + 7 × 0,8 = 8,6 s (3,5%)
```

- **Fim seco:** o outro entra na frase "Se curtiu..." e o vídeo termina 0,35 s depois de "...até o próximo!". Não há tela final parada. Se você quiser usar a tela final do YouTube (5 a 20 s), estenda só o último shot (outro) e a trilha.
- A trilha entra com fade de 2 s e sai com fade de 4 s nos 4 s finais, e cobre os respiros.

## Camada 4: cortes de imagem (como a gravação cabe na fala)

### 4.1 Onde cada corte cai
- Cada shot começa na **palavra-âncora** (`A(bloco, "frase")`), com antecipação de **0,06 s**: a imagem troca um pouquinho antes da palavra, o que dá sensação de agilidade.
- O shot termina **exatamente** onde o próximo começa. Não há buraco nem sobreposição, e a soma dos shots é igual à duração do bloco.
- Duração mínima de um shot: **0,5 s** (proteção). Todos os cortes são **secos**, sem transição.

### 4.2 Como o tempo morto da gravação some
A gravação (4:15) tinha longas esperas: o agente pensando, páginas carregando, digitação. Elas somem de três formas:
1. **Escolha da janela da fonte:** cada shot pega só o trecho útil `src=(início, fim)` do mapa da gravação. Esperas inteiras ficam de fora.
2. **Aceleração automática:** sem `speed` explícito, a velocidade é `(fim - início da fonte) / duração do shot`, limitada a **0,5x a 6x**. Exemplo: 44 s de tentativas do agente viram ~11 s de tela enquanto a voz narra ("esse dá mais trabalho: o agente tenta ordenar a lista...").
3. **Tempo real só quando se lê:** `speed=1.0` em digitação de prompt e comando, respostas do agente e telas de status. Sempre com zoom, para que o tempo real não pareça lento.
- Se o trecho da fonte for curto demais para o shot, o último quadro **congela** (`tpad=stop_mode=clone`). Evite: prefira um `frame` com punch-in ou um cartão.
- O áudio da gravação é **descartado**, então não há silêncio nem ruído de tela.

### 4.3 Comprimento dos shots (distribuição real)
- **56 shots** em 244 s, com **média de 4,4 s**. Cerca de 80% têm até 6 s.
- Shots mais longos (7 a 13,5 s) só existem quando **algo muda dentro deles**: Ken Burns lento no print (11 s), troca de chip ou de destaque na grade, ou um zoom animado no meio. Uma imagem totalmente parada nunca passa de ~6 s.
- Em sequências de ação (a demo), os cortes ficam entre 1,3 e 4,6 s.

### 4.4 Densidade de estímulo
Em cada shot acontece **pelo menos uma coisa**: o corte em si, um chip entrando (com "pop"), uma caixa de destaque mudando, um zoom ou o Ken Burns. Se um trecho de fala longo não tem mudança visual, divida-o em 2 shots ou acrescente um chip.

## Checklist de ritmo (antes do master)

- [ ] `jumpcut.py` rodado em todos os blocos; `sN_cut.wav` ouvidos
- [ ] O vídeo abre com imagem no quadro 0 e voz em ~0,1 s
- [ ] Silêncio total ≤ 4% da duração (título + respiros)
- [ ] Nenhum shot parado > 6 s sem mudança interna; média de 4 a 5 s
- [ ] Nenhum shot travado em 6x (falta de material) nem congelado sem querer
- [ ] Toda espera da gravação acelerada ou cortada; tempo real só com zoom
- [ ] Fim seco: o vídeo termina ~0,35 s depois da última palavra (ou tela final intencional)
