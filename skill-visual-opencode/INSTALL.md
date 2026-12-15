# Template de vídeo (skill do Claude Code)

A skill está em `video-template/`. Para usá-la em outro Claude Code:

- **Para todos os projetos:** copie a pasta `video-template` para `~/.claude/skills/`
  (no Windows: `C:\Users\<você>\.claude\skills\video-template\`).
- **Só em um projeto:** copie para `<projeto>/.claude/skills/video-template/`.

Depois, em uma nova sessão, peça por exemplo: "crie um vídeo novo sobre X usando o video-template".
A skill também é carregada sozinha quando o pedido envolve criar, roteirizar, montar ou publicar um vídeo do canal.

Dependências externas (não vão na pasta): Python com `pillow numpy edge-tts`, `ffmpeg-static` e
`ffprobe-static` via npm, Microsoft Edge (render headless) e, se for usar a voz clonada,
o projeto `C:\Projetos\ai-google-voice-clone`. Detalhes em `video-template/references/pipeline.md`.
