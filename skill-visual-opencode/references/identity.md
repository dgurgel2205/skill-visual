# Identidade visual: especificação completa

Estética: **terminal escuro, monoespaçada, minimalista, quadrada.** Inspirada no site opencode.ai
(modo escuro). Sem cantos arredondados (`border-radius:0` em tudo, exceto os pontinhos de janela e o
pontinho do selo). Sem sombras nos cartões (a única sombra é a do terminal na demo de zoom). Sem
gradientes, sem emojis na tela, sem ícones decorativos. A hierarquia vem de **tamanho, cinza e régua fina**.

Todas as medidas abaixo estão em **coordenadas 1920x1080**. Para QHD (2560x1440) renderize com
`RENDER_SCALE=1.3333`: o layout é o mesmo e só a densidade muda.

---

## 1. Paleta (tokens)

| Token | Hex | Uso |
|---|---|---|
| `--bg` | `#0c0c0c` | fundo de todos os cartões, chips, lower thirds e blocos pretos do hook |
| `--panel` | `#141414` | janelas (`.hbox`) e tags do título |
| `--panel-2` | `#1a1a1a` | botão "ghost", botão "Copy", botão Like |
| `--ink` | `#f2f2f2` | texto principal, marcador branco do chip, barra de progresso, borda esquerda do lower third |
| `--muted` | `#8f8f8f` | subtítulos, linha 2 do título, URLs, legendas, miolo do logo |
| `--dim` | `#6e6e73` | colchetes `[ ]` do número do capítulo, navegação inativa, índice `[n]` da grade |
| `--rule` | `#2e2e2e` | bordas de 1px, réguas, trilho da barra de progresso |
| `--grid` | `#1a1a1a` | linhas da grade de fundo |
| `--blue` | `#5c9cf5` | comandos no código, caixa de destaque, selo "NOVO", seta de retorno, linha azul do hook |
| `--green` | `#30d158` | sucesso: ✓, ●, "Connected" |
| `--red` | `#ff3b30` | erro: ✗ |
| `--amber` | `#f5a623` | atenção: !, separador `|` do breadcrumb |
| YouTube | `#ff0000` | só no botão "Inscrever-se" do outro |

Cor do texto sobre fundo colorido (marcador do chip): verde `#04210d`, âmbar `#2a1a00`, azul `#06101f`, vermelho `#fff`.

**Regra:** cor só carrega significado (estado). Nunca use cor como enfeite. 90% da tela é preto, branco e cinza.

## 2. Tipografia

| Família | Arquivos (`assets/fonts/`) | Uso |
|---|---|---|
| **OpenTUI Mono** 400 e 700 | `opentui-mono-regular-*.woff2`, `opentui-mono-bold-*.woff2` (split `latin` + `rest` com `unicode-range`) | **tudo**: títulos, chips, cartões, números |
| Inter (variável 100-900) | `inter-latin-BsVPJDxa.woff2` | carregada como `--sans`, reservada; o vídeo não usa |

Fallback: `ui-monospace, Consolas, monospace`.

- Peso **400** é o padrão, inclusive em títulos gigantes. **700** só em: hook, marcador `<b>` do chip, selo de velocidade e thumbnail.
- **Tracking negativo** em tudo que é grande: `-.03em` (h2 84px), `-.04em` (h1 176px, hook 112px, números 84px), `-.05em` (outro 168px, thumb 148px), `-.06em` (número do capítulo 260px). Texto pequeno (<= 40px) fica com tracking 0; o breadcrumb usa `+.02em`.
- `line-height`: 1 nos títulos, 1.1 no h2 do capítulo e no hook, 1.35 a 1.45 em parágrafos, 1.7 em texto de terminal.

Escala usada (px @1920):
`260` número do capítulo · `176` h1 do título · `168` outro · `148` h1 thumb · `112` hook · `84` h2 de cartão / KPI · `66` linha secundária do hook · `56` gancho thumb · `44` lower third / selo de velocidade · `40` subtítulo do título, CTA · `38` chip · `34` linhas de comando, lista do chip · `32` subtítulo do capítulo, h3 da grade · `30` sub de cartão · `26` nav / crumb / URL · `24` texto de grade e sub do LT · `22` linha pequena do LT, botões.

## 3. Fundo, grade e margens

- **Grade de fundo** em todo cartão opaco: linhas de 1px `#1a1a1a`, célula **120x120**, deslocada **60px** (`background-position:60px 60px`). Na thumbnail a célula é **80x80**.
  No ffmpeg: `color=c=0x0c0c0c:s=1920x1080, drawgrid=x=60:y=60:w=120:h=120:t=1:c=0x1a1a1a`.
- **Margem de cartão:** 120px esquerda/direita, 96px topo, 90px base (barra/URL).
- **Margem de overlay sobre vídeo:** 96px (lower third e posição nativa do chip). Chips **reposicionados pelo build** usam margem **64px** do canto.
- Prints (tweet, feed, docs) entram centralizados sobre a grade, com **borda de 1px `#2e2e2e`**. Para deixar espaço a um lower third, o print vai para a direita (`x = 1920 - w - 160`).

## 4. Logo

Quadrado vazado (moldura branca `#f2f2f2`) com um retângulo cinza `#8f8f8f` na metade inferior do miolo.
SVG `viewBox="0 0 240 300"`:
```html
<svg class="logo" width="64" height="80" viewBox="0 0 240 300">
  <path d="M180 240H60V120H180V240Z" fill="#8f8f8f"/>
  <path fill-rule="evenodd" fill="#f2f2f2" d="M180 60H60V240H180V60ZM240 300H0V0H240V300Z"/>
</svg>
```
Tamanhos: 64x80 (título, outro), 48x60 (capítulo, canto superior direito em `right:120 top:90`), 44x55 (thumb).
> É o logo do OpenCode. Em vídeo sobre outro produto, troque pelo logo do produto (mesmo tamanho e posição) ou mantenha como "marca do canal". Decida uma vez e seja consistente.

## 5. Componentes (cartões de quadro inteiro, opacos)

Fonte de verdade: `assets/html/motion-board.html`. Medidas:

### 5.1 Título (`title`), dura 2,6 s
- Logo 64x80 em (120, 96). Breadcrumb em (210, 98): `**Produto**` branco, `|` âmbar com 10px de padding, `Seção` cinza, 26px.
- Canto superior direito (right 120, top 96): "novidade - 06 nov 2026", 26px cinza.
- **h1** em (120, 230), 176px/400, `line-height:1`, `-.04em`, em 2 linhas: linha 1 branca ("OpenCode"), linha 2 **cinza** ("+ Browse") seguida de **cursor de bloco** branco piscando (`.55em x .95em`, `steps(1)`, 1 s).
- Parágrafo em (126, 640), 40px cinza, largura 1300, `line-height:1.35`.
- Tags em (120, 840), gap 16: caixa `#141414`, borda 1px, padding 8x16, 24px, com `[n]` em cinza antes do texto.
- URL no canto inferior direito (right 120, bottom 90), 26px cinza.

### 5.2 Capítulo (`chapter-NN`), dura 1,2 s, com whoosh
- **Nav** no topo (120, 96): `[01] [02] ... [07]`, 26px, gap 34, todos `#6e6e73`, o atual em `#f2f2f2`.
- Logo 48x60 no canto superior direito.
- **Número** em (120, 300): `[NN]` a 260px, `-.06em`, colchetes em `#6e6e73`, dígitos em `#f2f2f2`. Sempre 2 dígitos.
- **h2** em (126, 620), 84px/400, `-.03em`: nome do capítulo, curto (1 a 4 palavras).
- **Subtítulo** em (130, 830), 32px cinza: uma frase descritiva sem ponto final.
- **Barra de progresso** (left/right 120, bottom 90): trilho 2px `#2e2e2e` com preenchimento 2px `#f2f2f2` em `round(i/total*100)%`.

### 5.3 Grade de destaques (`features`)
- Cabeçalho em (120, 96): h2 84px + sub 30px cinza (margin-top 14).
- Grade em top 360, 4 colunas, gap 70 (vertical) x 48 (horizontal). Cada item tem **régua superior de 1px**, padding-top 22, h3 32px com índice `[n]` em `#6e6e73` (margin-right 12) e parágrafo 24px cinza, `line-height:1.45`.
- **Sempre 8 itens** (4x2). Caixas de destaque do build (coords 1920):
  `1:(104,352,420,210) 2:(536,352,420,210) 3:(968,352,420,210) 4:(1400,352,420,210)`
  `5:(104,604,420,236) 6:(536,604,420,236) 7:(968,604,420,236) 8:(1400,604,420,236)`
- O cartão é reaproveitado em várias cenas: cada vez que a narração cita um item, ele ganha a **caixa azul** (ver motion.md §5).

### 5.4 Linhas de comando (`commands`, antes `install`)
- Cabeçalho como acima (sub com largura 1300, `line-height:1.4`).
- Linhas a partir de top 430: régua de 1px em cima de cada uma e embaixo da última, padding 34 vertical, 34px.
  Rótulo à esquerda (`curl`, `pwsh`, `npm`, `bun`) em cinza com largura 150; comando em branco com **verbos/flags em azul** (`<u>`); botão "Copy" `#1a1a1a` à direita, 22px, padding 10x20.
- Destaque da linha citada: caixa azul `(96, y, 1728, 96)`, com `y=556` para a 2ª linha.

### 5.5 Fluxo em 3 janelas (`flow`, antes `handoff`)
- 3 janelas `.hbox` de 460x520 em x = 140, 730 e 1320 (top 340), fundo `#141414`, borda 1px.
  Barra de título: 3 pontinhos 10px `#2e2e2e` e o nome em cinza 22px, com régua embaixo.
- Janela 1 = terminal (24px, `line-height:1.7`): `> pedido` em cinza, `✓` verde, chamada em azul, "aguardando você..." em cinza.
- Janelas 2 e 3 = cartão interno (`#0c0c0c`, borda 1px, padding 26): h4 28px, p 21px cinza, botão. O "Continue" é o botão branco cheio.
- Setas: 2px x 106, ponta triangular de 18px. A 1ª é branca (ida), a 2ª **azul** (volta para você). Posições x = 612 e 1202, top 600.
- Legendas em top 884: `**1.** o agente trabalha` (número em branco, resto em cinza, 26px).

### 5.6 Números (`stats`, antes `xcard`)
- Print à esquerda (120, 120), largura 1000, borda 1px.
- Coluna à direita (1300, 120), largura 500: 3 blocos com régua superior, número 84px `-.04em` e rótulo 24px cinza.
- Fonte no rodapé (120, bottom 64), 24px cinza: "x.com/conta - data - números na hora da captura".

### 5.7 Outro (`outro`)
- Logo 64x80. h2 em (120, 250), 168px, `-.05em`, `line-height:1.02`: "Gostou?" branco / "Se inscreve." cinza.
- CTAs em top 700, gap 28: **Inscrever-se** (fundo `#ff0000`, texto branco 40px, padding 26x52, ícone de sino 44px) e **Like** (`#1a1a1a`, borda 1px, 40px, padding 26x44, ícone de polegar 48px). Quadrados, sem raio.
- URL no canto inferior esquerdo, 30px cinza.

### 5.8 Thumbnail (`thumb`, 1280x720)
- Grade 80px. Print do produto à direita (`right:-140 top:330 w:700`, opacidade .85, borda 1px), propositalmente cortado pela borda.
- Logo 44x55 em (64, 56). Selo **NOVO** no canto superior direito: fundo azul, texto `#06101f` 700 34px, padding 12x24.
- h1 700 148px `-.05em` `line-height:.95` em 2 linhas (produto / "+ recurso").
- Gancho 56px 400 em 2 linhas, com **uma palavra em bloco invertido** (fundo branco, texto preto, 700, padding 0 10px): ex. "Agente no **SEU** / navegador real".
- Rodapé 34px cinza: "MCP + extensão do Chrome".

## 6. Componentes sobre o vídeo (transparentes)

Fonte de verdade: `assets/html/overlays.html` + lower thirds no motion board.

### 6.1 Chip (`tag-*`): o elemento mais usado
Formato: `[MARCADOR][ texto ]` em uma faixa.
- Caixa `#0c0c0c`, borda 1px `#2e2e2e`, **borda esquerda de 8px** na cor semântica.
- Marcador `<b>`: 700, fundo na cor semântica (branco por padrão), padding 14x20.
- Texto: 400, 38px, `#f2f2f2`, padding 14x26.
- Altura renderizada: **78 a 83 px** @1920. Largura conforme o texto (397 a 1081 px no vídeo). Texto ideal de 2 a 6 palavras, máx. ~40 caracteres.
- Semântica (fixa):

| Classe | Marcador | Significado | Exemplos |
|---|---|---|---|
| (branca) | `[1]` `[2]` `[3]` `▸` `0` | conceito, peça, fato neutro | `[1] servidor MCP` · `▸ abas em segundo plano` · `0 cliques meus` |
| `green` | `✓` `●` | sucesso, conectado, resposta | `✓ browse_execute` · `● 1 MCP · browse Connected` |
| `red` | `✗` | erro | `✗ erro → ajusta o código → tenta de novo` |
| `amber` | `!` | atenção, passo humano, aviso | `! login · 2FA · pagamento = sua vez` |
| `blue` | `PS` `i` `+` | comando, informação, dica | `PS 1 linha e instala` · `+ emprestar uma aba` |

- Separadores dentro do texto: ` · ` (ponto médio) para listas e ` → ` para sequência. Tudo em minúsculas, exceto nomes próprios e siglas.
- **Termos técnicos em inglês ficam em inglês** em todo texto de tela (chips, cartões, capítulos, lower thirds, thumbnail). Exemplos: `handoff`, `allowlist`, `prompt`, `login · 2FA`, `browse_execute`, `Connected`. Nunca escreva "lista de permissões" ou "captura de tela". A regra completa está em narration.md §1.
- **Variante lista** (`tag list green`): linhas de 34px com `✓` verde sem fundo, régua de 1px entre linhas. É usada para enumerar (ex.: agentes compatíveis), posicionada à direita (1450, 330).

### 6.2 Hook (gancho dos primeiros segundos)
- Blocos empilhados e centralizados (top 330, gap 14), **CAIXA ALTA**, 700, 112px, `-.04em`, padding 6x36.
- Linha 1: bloco preto com texto branco. Linha 2: **bloco branco invertido** com texto preto (a palavra-chave).
- Variante `.s`: 66px, fundo azul, texto `#06101f` (linha de apoio).
- Bbox real: 888x286 centrado. Aparece de 0,15 s a 3,0 s sobre o vídeo, sem nenhum outro chip junto.

### 6.3 Lower third (`lt-*`)
- Posição (96, base 96), fundo `#0c0c0c`, borda 1px, **borda esquerda 6px branca**, padding 22 36 24 30, min-width 640.
- 3 linhas: `small` 22px cinza (fonte/contexto, ex.: "@opencode - 6 nov") · `strong` 44px 400 `-.02em` (a afirmação) · `.sub` 24px cinza (detalhe/URL).
- Bbox: ~640-690 x 178. Quando a esquerda inferior está ocupada pelo conteúdo, desloca com `dx/dy` (ex.: docs: `dx=-56, dy=-507`, sobe para a coluna lateral livre).

### 6.4 Selo de velocidade (`spdN`)
- Canto superior direito (right 96, top 96), fundo branco, texto preto 700 44px, `+.02em`, padding 12x26: `▶▶ 3x`. Bbox 212x84.
- Disponível de 2x a 6x. No corte final ele **não foi usado** (a aceleração ficou implícita); use só se a aceleração for evidente e longa (>6 s).

### 6.5 Caixa de destaque (no build)
- Retângulo vazado **azul `#5c9cf5`, 5px** (escala com a resolução), sem preenchimento, ligado e desligado em corte seco (`enable=between(t,t0,t1)`), sobre cartões estáticos.

## 7. Captura de tela (B-roll)

- Gravação em **2560x1550** com a barra do navegador visível. O build **corta os 110px do topo**: `crop=2560:1440:0:110`, o que gera 16:9 sem a UI do navegador.
- Banners indesejados (ex.: "instalado no Microsoft Edge") saem com recorte de região `(0, 206, 2196, 1234)` + escala.
- Tela ao vivo mantém o tema original (aqui, página clara + terminal escuro). Não recolora a gravação.
- O áudio da gravação é **descartado** (fica só narração + SFX + trilha).
- Dados pessoais (caminho `C:\Users\<nome>`, avatar, lista de extensões) devem ser recortados por região ou evitados na escolha do trecho.
