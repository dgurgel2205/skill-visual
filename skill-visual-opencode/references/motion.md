# Motion, edição e áudio: especificação

> Como os cortes eliminam os silêncios (jumpcut na fala, linha do tempo amarrada à narração, aceleração da gravação) está em `cortes.md`.

Valores **reais do corte final** (`examples/opencode-browse/build.py`). Onde o planejamento
(`roteiro-planejamento.md`) diz outra coisa, vale o que está aqui.

## 1. Formato

| Item | Valor |
|---|---|
| Master | **2560x1440 (QHD)**, 30 fps, H.264 `libx264 -preset medium -crf 16`, `yuv420p`, `+faststart` |
| Prévias | 1280x720 e 568x320, `-preset veryfast -crf 18` |
| Áudio | AAC 256k (QHD) / 160k (prévia), estéreo 44,1 kHz |
| Entregas | `final-1440p.mp4` (com trilha) e `final-1440p-sem-trilha.mp4` (narração + SFX) |
| Duração | 4 a 6 min. Este vídeo tem 4:04 com 8 blocos de narração |

## 2. Estrutura e ritmo

```
[s0 gancho ~21s] [TÍTULO 2,6s] [cap 01 1,2s + s1] [cap 02 + s2] ... [cap 07 + s7 + outro]
```
- **Sem transições**: tudo é **corte seco** (concat). Nenhum crossfade, wipe ou zoom de transição. A "transição" entre blocos é o cartão de capítulo + whoosh.
- **A imagem segue a fala**: cada shot começa na palavra que o justifica (`tw(cena, "frase")`, com antecipação de 0,06 s). Nunca corte no meio de uma palavra.
- **Duração de shot:** média de 4 a 5 s (no vídeo de referência, 56 shots com média de 4,4 s). Imagem totalmente parada não passa de ~6 s; shots mais longos precisam de mudança interna (Ken Burns §3.3, troca de chip ou destaque). Detalhes em `cortes.md` §4.
- Respiro: `NOFF = 0,45 s` de silêncio antes da fala de cada cena (após o capítulo) e `TAIL = 0,35 s` depois. No gancho, `narr_off = 0,12` e `tail = 0,3`.
- O cartão de capítulo fica **dentro** do bloco: a voz entra em 0,45 s com o cartão ainda na tela (até 1,2 s), então cada capítulo custa só 0,45 s de silêncio. Detalhes em `cortes.md` §3.
- O gancho (s0) **não** tem cartão de capítulo: ele abre direto em vídeo + hook, e o título entra depois dele.

## 3. Zoom (três tipos)

### 3.1 Zoom animado (punch-in suave), para terminal em que se digita ou para a resposta que surge
- Escala 1,0 → **z** com curva **smootherstep** `6u⁵ - 15u⁴ + 10u³`, interpolada em escala log (`Z = exp(e·ln z)`), e centro que desliza do meio da tela até o ponto alvo.
- Começa em `t0 = 0,15 a 0,25 s` do shot, dura `d0 = 1,1 s` e **segura** até o corte (não há zoom out: o próximo shot corta seco).
- Renderizado **quadro a quadro em Python (PIL, caixa em float, bicúbico)** para não tremer. Nunca use `zoompan` do ffmpeg (tremedeira por arredondamento).
- Valores usados: `z = 2.0` (terminal/prompt, resposta do agente), `z = 2.2` (comando de uma linha no PowerShell). Alvo `(cx, cy)` em coords 1920x1080 da tela, na linha do cursor/resposta.

### 3.2 Punch-in estático (corte seco já ampliado)
- `static=True`: o recorte fixo é aplicado ao shot inteiro. Serve para mostrar saída de terminal legível.
- Valores: `1.35`, `1.45`, `1.55`, `1.8`, `2.2`.

### 3.3 Ken Burns lento em imagem estática
- Para prints e cartões com fala longa: `z = 1.06` em 3,5 s (cartão de números), `z = 1.12` em 11 s (print do tweet).

## 4. Velocidade do B-roll
- `speed=1.0` (tempo real) quando se lê algo na tela: digitação, resposta, status.
- No resto, a velocidade é **automática**: `speed = (fim - início da fonte) / duração do shot`, limitada a **0,5x a 6x**. Telas de espera (o agente pensando, páginas carregando) correm a 2-4x.
- Se a janela pedida passar do fim da gravação, ela é recuada para terminar no fim.
- Shot sem material suficiente congela o último quadro (`tpad=stop_mode=clone`).

## 5. Entrada e saída de overlays

| Elemento | Entrada | Saída | Observação |
|---|---|---|---|
| Chip (`tag-*`) | fade alpha **0,15 s** | fade 0,15 s ou corte com o shot | aparece **na palavra** que ele resume; `t1=99` = até o fim do shot |
| Overlay de quadro inteiro (hook, lower third) | fade alpha **0,18 s** | fade 0,18 s | lower third fica ~2,6-2,8 s (0,2 → 2,8/3,0) |
| Caixa azul de destaque | corte seco | corte seco | muda de item na palavra que cita o próximo |
| Cartão (título, capítulo, grade) | corte seco | corte seco | o cursor do título pisca (CSS); no PNG ele sai aceso |

Posições de chip: `bl` (padrão, **inferior esquerdo, margem 64**), `tl`, `br`, `tr`, ou `(x, y)` absoluto (ex.: dois chips empilhados em (40, 330) e (40, 430); lista de agentes em (1450, 330)).
- **No máximo 2 chips ao mesmo tempo**, normalmente 1. O chip novo entra no shot novo (cada shot tem o seu).
- Lower third e chip `bl` nunca coexistem (os dois ficam no canto inferior esquerdo).
- Os chips são **recortados pelo alpha** do PNG 1920x1080 e reposicionados; por isso o HTML desenha todos em (96, 96).

## 6. Padrões de cena (receitas usadas)

| Momento | Receita |
|---|---|
| Gancho 0-3 s | gravação mais impressionante (resultado), acelerada + **hook1** de 0,15 a 3,0 s |
| Gancho "eu pedi..." | prompt com zoom animado 2.0 + **hook2** sobre a palavra de ação |
| Gancho "fica até o final" | prévia do momento de tensão (erro) + chip vermelho `tl` |
| Anúncio | print do post com Ken Burns → cartão de números → prints do feed (1 por idioma/comentário) → grade com o item citado destacado |
| "O que é" | docs + lower third → docs + 2 chips `[1]` `[2]` → B-roll + chip `[3]` → grade com destaques alternando → cartão de fluxo |
| Instalação | loja (sem banner) + lower third → onboarding → cartão de comandos com a linha destacada → terminal com zoom 2.2 + chip azul `PS` → saída com punch-in + chip de versão → lista de agentes (chip lista) → chip âmbar de aviso |
| Conectando | tela "Connected" em tempo real → configurações (rápido) → `/status` com zoom 2.0 + chip verde `●` `tl` |
| Demo | prompt em zoom → cada chamada de ferramenta com punch-in 1.8 + chip `✓` verde → janela abrindo + chip azul `i` → resposta com zoom 2.0 + chip `✓` → espera acelerada + chip `0 cliques meus` → 2º prompt → tentativas (rápido) → **erro com chip vermelho** → resposta final com zoom + chip `✓` |
| Detalhes | cartão de fluxo + chip âmbar → grade com destaque + chip neutro/azul |
| Fechamento | grade com destaques do resumo → cartão de comandos → docs + lower third (o "link na descrição") → B-roll → **outro** no "se curtiu" |

## 7. SFX (sintetizados no ffmpeg, sem arquivos externos)

| SFX | Quando | Síntese | Volume no mix |
|---|---|---|---|
| `whoosh` | início de cada cartão de capítulo | ruído rosa 0,8 s, `highpass 250 / lowpass 5500`, fade in 0,4 s + fade out 0,4 s | 0,8 × 0,5 |
| `pop` | entrada de cada chip | seno 1320 Hz, 0,09 s, fade out 0,07 s | 0,5 × 0,5 |
| `sting` | cartão de título | acorde Dó maior (261,63 + 329,63 + 392 Hz) com decaimento `exp(-3t)`, 1,2 s | 0,9 × 0,5 |

## 8. Trilha
- Cama **sintética** gerada em Python: 100 BPM, Lá menor, 8 compassos em loop: kick com pitch drop, hi-hat de ruído no contratempo, baixo na fundamental e pad de 2 notas. Acordes: `Am (110/130,81/164,81) · F (87,31/130,81/174,61) · G (98/123,47/146,83) · Em (82,41/123,47/164,81)`.
- No mix: **volume 0,075**, fade in de 2 s e fade out de 4 s no fim. Sempre gere também a versão sem trilha (para trocar por uma música licenciada depois).

## 9. Mix
- Cada bloco de narração: `loudnorm=I=-15:TP=-1.5:LRA=9`, posicionado com `adelay`.
- `amix normalize=0` → `alimiter=limit=0.95` → estéreo 44,1 kHz.

## 10. Legendas
- Não são gravadas no vídeo. Os tempos palavra a palavra ficam em `sN_cut.json` (dá para gerar SRT se pedirem).
