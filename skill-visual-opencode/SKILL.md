---
name: video-template
description: Template de identidade visual e produção para vídeos de YouTube em pt-BR sobre ferramentas de IA e dev (estética de terminal escuro e monoespaçada, no padrão do vídeo "OpenCode + Browse"). Use ao criar, roteirizar, narrar, montar ou publicar um novo vídeo do canal, ao gerar cartões de capítulo, chips, lower thirds, hooks, thumbnail, roteiro com narração, edição com zoom no terminal, ou título, descrição e capítulos para o YouTube. Deve ser seguido à risca para manter o padrão entre os vídeos.
---

# Video Template: identidade e produção

Este skill padroniza **todos** os vídeos do canal. A referência é o vídeo "OpenCode + Browse"
(4:04, QHD), que está em `examples/opencode-browse/`. O objetivo é que um vídeo novo seja
indistinguível em estilo: mesmas fontes, cores, cartões, chips, ritmo, zoom, voz, SFX e formato de descrição.

## Regra de ouro
**Não invente estilo.** Todo elemento visual sai de `assets/html/motion-board.html` (cartões) ou
`assets/html/overlays.html` (chips e hooks), editando **apenas os dados** (`VIDEO` / `ITEMS`), nunca o CSS.
Antes de entregar qualquer peça, compare com `assets/sample-renders/` e `assets/sample-frames/`.

## Leia antes de produzir
| Arquivo | Quando |
|---|---|
| `references/identity.md` | **sempre**: paleta, fontes, grade, logo e cada componente com medidas exatas |
| `references/cortes.md` | **ritmo e cortes**: jumpcut na narração, linha do tempo amarrada à fala, como o tempo morto da gravação some, duração dos shots |
| `references/motion.md` | edição: ritmo, zoom, velocidade, fades, receitas de cena, SFX, trilha, mix |
| `references/roteiro.md` | **construir o roteiro e a narração**: fontes, mapa da gravação, arco, orçamento de palavras, mapa de cenas, frase ↔ imagem ↔ chip, revisão |
| `references/narration.md` | voz e tom: vocabulário, termos em inglês, estrutura s0-s7, markup TTS, pipeline de voz, jumpcut |
| `references/pipeline.md` | execução: pastas, comandos, render, build, checklist |
| `references/youtube.md` | título, descrição, capítulos e hashtags |

## Resumo das regras inegociáveis

**Visual**
- Fundo `#0c0c0c` com grade de 1px `#1a1a1a` de 120px (deslocada 60). Texto `#f2f2f2`, secundário `#8f8f8f`, terciário `#6e6e73`, réguas `#2e2e2e`.
- **Uma única família: OpenTUI Mono** (400; 700 só em hook, marcador de chip, selo e thumb). Tracking negativo nos tamanhos grandes.
- Tudo quadrado: zero `border-radius`, sem sombra, sem gradiente, sem emoji na tela.
- Cor só com significado: verde = sucesso, vermelho = erro, âmbar = atenção/passo humano, azul = comando/info/destaque, branco = neutro.
- Margens: 120px nos cartões, 96px nos overlays nativos, 64px nos chips posicionados pelo build.
- Numeração em colchetes com 2 dígitos: `[01]`, e `[1]` nos itens.

**Componentes** (detalhes em identity.md §5-6)
- Título (2,6 s) · capítulo `[NN]` (1,2 s, com nav e barra de progresso) · grade de 8 destaques · linhas de comando · fluxo em 3 janelas · números (print + 3 KPIs) · outro (Inscrever-se vermelho + Like) · thumbnail 1280x720.
- Sobre o vídeo: **chip** `[marcador][texto]` 38px com borda esquerda de 8px na cor semântica · **hook** em caixa alta, 112px, bloco preto + bloco branco invertido · **lower third** com borda esquerda de 6px branca · **caixa azul** de 5px para destacar itens.

**Edição**
- Master 2560x1440, 30 fps. **Só cortes secos.** Cada shot começa na palavra que o justifica (0,06 s antes). Média de 4 a 5 s por shot; imagem parada no máximo ~6 s.
- **A narração é o relógio:** fala enxugada pelo jumpcut (pausas de frase → 0,42 s, de vírgula → 0,22 s); respiros fixos de 0,45 s antes e 0,35 s depois de cada bloco; o cartão de capítulo fica sob o início da fala; o vídeo abre no gancho (voz em 0,12 s) e termina 0,35 s depois da última palavra. Silêncio total ≤ 4% (ver `cortes.md`).
- Gravação: corta 110px do topo (barra do navegador) e descarta o áudio.
- Zoom animado smootherstep, 1,1 s, z = 2.0-2.2, renderizado quadro a quadro (sem `zoompan`). Punch-in estático de 1.35-2.2 para ler terminal. Ken Burns de 1.06-1.12 em estáticos.
- B-roll em tempo real quando há algo para ler; espera acelerada (até 6x).
- Chip entra na palavra, com fade de 0,15 s e "pop"; capítulo com whoosh; título com sting; trilha sintética a 0,075.

**Narração**
- pt-BR coloquial, "você", frases curtas, perguntas retóricas como transição, ~200 ppm depois do jumpcut.
- **Termos técnicos em inglês não são traduzidos**, nem na fala, nem na tela (chips, cartões, capítulos, thumbnail), nem na descrição: prompt, handoff, allowlist, screenshot, login, token, deploy, nomes de comandos e de ferramentas, mensagens de tela. Na dúvida, mantenha em inglês (detalhes em narration.md §1).
- Estrutura fixa: s0 gancho (com promessa de "fica até o final") → título → 7 capítulos → fechamento com "Resumindo:", link na descrição, pergunta nos comentários e "Valeu, e até o próximo!".
- Todo fato vem da fonte. Mostrar o erro do agente é parte do roteiro.

## Fluxo de trabalho para um vídeo novo
1. **Coletar** as fontes (post, docs, gravação) e montar o mapa da gravação em blocos de 8 s → `assets/roteiro.md`, partindo de `assets/templates/roteiro-template.md` (`roteiro.md` passos 1-2).
2. **Roteirizar** seguindo `references/roteiro.md` passos 3-8: escolher o arco, orçar as palavras por bloco, montar o mapa de cenas e escrever cada frase amarrada a uma imagem e a um chip. Depois passar para `scenes.json` a partir de `assets/templates/scenes-template.json`. Definir os 7 capítulos `[NN] Nome / subtítulo`.
3. **Gráficos:** copiar os 2 HTMLs, preencher `VIDEO` e `ITEMS`, revisar no navegador e renderizar em 1920 e 2560 (`scripts/render_png.py`).
4. **Voz:** `narration.py` (edge-tts) ou `voice_dub.py` (voz clonada) → `jumpcut.py` → conferir a duração por bloco contra o orçamento (`roteiro.md` passo 9).
5. **Montar** (com as regras de ritmo de `cortes.md`): copiar `examples/opencode-browse/build.py`, trocar as constantes do topo e reescrever `scene_defs()` com as receitas de `motion.md §6`. Prévia em 320p, depois o master em 1440.
6. **Revisar** com o checklist de `pipeline.md §6`.
7. **Publicar:** título, descrição, capítulos (calculados da timeline) e hashtags conforme `youtube.md`.

Ao pedir decisões ao usuário, pergunte só o que não dá para deduzir: logo (do produto ou do canal), uso da voz clonada e hashtags fixas do canal.

## Mapa de arquivos
```
SKILL.md
references/  identity.md  motion.md  cortes.md  roteiro.md  narration.md  pipeline.md  youtube.md
assets/
  fonts/           OpenTUI Mono (400/700, latin + rest) + Inter
  html/            motion-board.html (cartões, parametrizado)  overlays.html (chips e hooks, parametrizado)
  templates/       roteiro-template.md (plano)  scenes-template.json (narração s0-s7 para preencher)
  sample-renders/  PNGs finais do vídeo de referência (cartões e overlays)
  sample-frames/   quadros do vídeo final mostrando a composição real
scripts/           render_png.py  narration.py  voice_dub.py  jumpcut.py
examples/opencode-browse/
  build.py         motor de montagem completo (referência)
  scenes.json      narração exata do vídeo de referência
  elements.html  overlays.html   versões originais dos HTMLs
  roteiro-planejamento.md       planejamento original (mapa de cenas e mapa da gravação)
```
