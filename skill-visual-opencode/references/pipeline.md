# Pipeline de produção (passo a passo)

## 0. Dependências (Windows)

| Ferramenta | Como |
|---|---|
| Python 3.11+ | `pip install pillow numpy edge-tts` (pode ficar num `pylib` isolado: `pip install --target <scratch>/pylib ...` + `PYTHONPATH`) |
| ffmpeg / ffprobe | `npm i ffmpeg-static ffprobe-static` em `<scratch>/tools` (o build procura `<scratch>/tools/node_modules/ffmpeg-static/ffmpeg.exe`) |
| Microsoft Edge | headless, para HTML → PNG (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`) |
| Voz clonada (opcional) | projeto `ai-google-voice-clone` + `google-genai` |

## 1. Estrutura de pastas do projeto do vídeo

```
<projeto>/
  <gravacao>.mp4              # gravação de tela crua (2560x1550 com a barra do navegador)
  assets/
    roteiro.md                # mapa de cenas + mapa da gravação (ver §2)
    fonts/                    # copiar de template/assets/fonts
    captures/                 # prints (docs, post, feed), PNG em 2x
    motion/
      elements.html           # cópia de template/assets/html/motion-board.html, editada
      final/  final-1440/     # PNGs renderizados (1920 e 2560)
  video/
    build/
      build.py  scenes.json  overlays.html  render_png.py  narration.py  voice_dub.py  jumpcut.py
    overlays/  overlays-1440/ # chips e hooks renderizados
    narration/ narration_daniel/
```
Atenção ao caminho das fontes: `motion-board.html` usa `../fonts/`. Dentro de `assets/motion/` isso aponta para `assets/fonts/`. O `overlays.html` dentro de `video/build/` precisa de `../../assets/fonts/`, então ajuste os `@font-face` ao copiar.

## 2. Pré-produção
1. **Fontes de conteúdo:** anúncio (post), documentação oficial e a gravação. Capture prints em modo escuro: `docs-dark-viewport.png`, `x-tweet-*.png`, `x-feed-*.png`, e salve o texto das docs em `captures/docs-text.txt`.
2. **Mapa da gravação:** assista em blocos de 8 s e anote `início - fim | conteúdo | uso` (ver `examples/opencode-browse/roteiro-planejamento.md`). Marque onde há digitação (zoom), onde há espera (acelerar) e dados pessoais (cortar).
3. **Roteiro:** siga `roteiro.md` (passos 3-8), partindo de `assets/templates/roteiro-template.md` e `scenes-template.json`. Leia em voz alta e confira cada fato na fonte.
4. **Pontos de atenção:** dados pessoais visíveis, números do post com a data da captura e trechos com erro de digitação.

## 3. Gráficos
1. Copie `motion-board.html` e edite **só** o objeto `VIDEO` (capítulos, grade de 8, comandos, fluxo, números, outro, thumb).
2. Copie `overlays.html` e edite **só** o array `ITEMS` (hooks e chips, com a semântica de cor da identidade).
3. Revise abrindo os HTMLs no navegador (tudo aparece em 50%).
4. Renderize:
```bash
# 1920x1080
python render_png.py assets/motion/final assets/motion/elements.html title chapter-01 chapter-02 chapter-03 chapter-04 chapter-05 chapter-06 chapter-07 features commands flow stats outro lt-docs lt-x callouts thumb:1280x720
python render_png.py video/overlays video/build/overlays.html hook1 hook2 tag-...
# 2560x1440 (master)
RENDER_SCALE=1.3333 python render_png.py assets/motion/final-1440 assets/motion/elements.html ...
RENDER_SCALE=1.3333 python render_png.py video/overlays-1440 video/build/overlays.html ...
```
> O build de referência usa os nomes `install`, `handoff` e `xcard`. Se você usar os nomes novos (`commands`, `flow`, `stats`), ajuste `M('...')` no `scene_defs`.

## 4. Narração
```bash
# A) edge-tts
python narration.py <ffprobe.exe> video/narration
# B) voz clonada (rejeita e refaz sozinho quando o áudio não confere com o roteiro)
NARR_DIR=video/narration_daniel SCENES_JSON=video/build/scenes.json python voice_dub.py
# pausas encurtadas (obrigatório)
python jumpcut.py <ffmpeg.exe> video/narration_daniel
```

## 5. Montagem (`build.py`)
Base: `examples/opencode-browse/build.py`. O **motor** é reutilizável sem mudanças: zoom subpixel, chips recortados pelo alpha, overlays com fade, timeline por âncora de fala, SFX, trilha e mix.
O que **muda por vídeo** (topo do arquivo e `scene_defs()`):

| Constante / função | O que é |
|---|---|
| `PROJ`, `SRC`, `SRC_END` | pasta do projeto, gravação, último segundo útil |
| `REC`, `crop=2560:1440:0:110` | resolução útil da gravação e corte da barra do navegador |
| `NOBANNER` / regiões | recortes de áreas indesejadas |
| lista `['s0'..'s7']` em `NARR` | blocos de narração |
| `prep_assets()` | composições de prints sobre a grade (`comp(nome, arquivo, w, h, x)`) |
| `FEAT` | caixas da grade de 8 (não muda se a grade não mudar) |
| `LT_DOCS_TOP` | deslocamento do lower third sobre a página de docs |
| `scene_defs()` | **a edição em si**: shots por cena, cada um com `start=A(sid, "frase")`, `kind` (`vid`, `still` ou `frame`), `src=(ini, fim)`, `speed`, `zoom`, `region`, `ov=[ovc(...), ovf(...)]` e `hl=[hl(n, t0, t1)]` |

Tipos de shot:
- `vid`: trecho da gravação, `src=(a, b)` em segundos. Sem `speed`, a velocidade se ajusta para caber.
- `still`: PNG (cartão, print, composição), com `zoom` opcional.
- `frame`: congela o quadro `t` da gravação (útil para ler saída de terminal com punch-in).

Executar:
```bash
NARR_DIR=C:/.../video/narration_daniel PYTHONPATH=<scratch>/pylib python build.py <scratch> 320    # prévia rápida
NARR_DIR=... python build.py <scratch> 720
NARR_DIR=... python build.py <scratch> 1440                                                        # master
```
O build imprime cada shot (`t=`, `dur=`, velocidade, zoom). Confira se nenhum shot passa de ~8 s e se nenhum fica com `x6.00` (material insuficiente).

## 6. Revisão (checklist antes do master)
Rode também o checklist de ritmo de `cortes.md`.

- [ ] Prévia de 320p assistida inteira; cada chip aparece na palavra certa
- [ ] Nenhum dado pessoal visível
- [ ] Zoom sem tremor (só no master QHD dá para julgar)
- [ ] Nenhum shot congelado sem querer (`tpad`)
- [ ] Narração sem palavra cortada pelo jumpcut
- [ ] Volume: narração em -15 LUFS, trilha baixa, sem clipping
- [ ] Versões com e sem trilha geradas
- [ ] Thumbnail renderizada (1280x720)
- [ ] Título, descrição, capítulos e hashtags (ver `youtube.md`); capítulos calculados da timeline
