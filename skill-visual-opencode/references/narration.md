# Narração: estilo, estrutura e pipeline

> O **processo** de escrever o roteiro (fontes, mapa da gravação, orçamento, frase ↔ imagem ↔ chip, revisão) está em `roteiro.md`. Aqui ficam o tom e a produção da voz.

## 1. Voz e tom

- **pt-BR coloquial, de criador para criador.** Fala com "você", nunca com "vocês" ou "o usuário". É empolgado, mas preciso: o entusiasmo vem do que aparece na tela, não de adjetivos.
- **Primeira pessoa quando é demonstração:** "eu pedi", "eu digito", "eu não encostei no mouse".
- **Marcas de oralidade (use, sem exagero):** "pra", "tá", "bora", "olha", "repara", "presta atenção", "olha que legal", "e aqui vem o pulo do gato", "mas calma, que fica melhor", "sem eu falar nada!", "certinho", "zero trabalho", "na rédea curta".
- **Frases curtas.** Média de 8 a 12 palavras. Uma ideia por frase. Pontos de exclamação só em momentos de virada (no máximo 1 por cena).
- **Perguntas retóricas para mudar de assunto:** "Mas o que é o Browse, na prática?" · "E se o agente precisar entrar numa conta?" · "Quer deixar o agente na rédea curta?"
- **Não traduza termos técnicos em inglês.** Use o termo como a comunidade dev fala. Escreva e fale em inglês: nomes de produtos e recursos, comandos, flags, nomes de ferramentas e funções, mensagens de tela e jargão.
  - **Fica em inglês:** `prompt`, `handoff`, `allowlist`, `screenshot`, `login`, `2FA`, `token`, `deploy`, `commit`, `pull request`, `feature`, `plugin`, `endpoint`, `backend`, `debug`, `cache`, `build`, `browse_execute`, `/status`, "Connected", "Continue".
  - **Errado:** "lista de permissões", "captura de tela", "entrega", "solicitação", "ficha".
  - Mensagens de tela são citadas como aparecem: "o status muda pra Connected", "clica em Continue".
  - Não explique o termo traduzindo-o. Se precisar explicar, explique a **ideia** em português, mantendo o termo: "o handoff: a aba volta pra você".
  - Palavras já consagradas em português no meio dev continuam em português: navegador, aba, extensão, servidor, chave de API, conta.
  - **Na dúvida, mantenha em inglês.**
  - Se o TTS pronunciar mal, corrija **só a fala** com o markup `{termo|pronúncia}`. O texto exibido fica em inglês.
- **Precisão factual:** toda afirmação vem da fonte (post, docs, gravação). Números arredondados para baixo com "mais de" ("mais de trezentas e trinta mil visualizações"). Sem superlativos inventados ("o melhor", "revolucionário").
- **Honestidade com falhas:** mostrar e narrar o erro é parte do roteiro ("toma um erro, vermelho na tela, ajusta o código e tenta de novo") e serve de gancho de retenção.

## 2. Estrutura (8 blocos, `s0` a `s7`)

| Bloco | Função | Duração | Fórmula |
|---|---|---|---|
| **s0 Gancho** | prender em 5 s | ~20 s | afirmação forte + reforço curto ("O seu mesmo!") → o que eu fiz e o resultado → nome do produto → "Neste vídeo eu te mostro o que é, como instalar e como funciona de verdade." → **promessa de retenção**: "Fica até o final, porque tem uma parte em que ..., e olha o que ele faz." |
| *(título)* | sem fala | 2,6 s | sting |
| **s1 O anúncio** | contexto e prova social | ~28 s | data em frase nominal ("Seis de novembro.") → quem anunciou e o que disse → números → repercussão → "E repara: ..." (o detalhe que surpreende) |
| **s2 O que é** | modelo mental | ~33 s | pergunta → "São duas peças: ..." → capacidades em lista → onde funciona → "pulo do gato" → pergunta + resposta sobre o limite |
| **s3 Instalando** | passo a passo | ~44 s | "Bora instalar. Passo um: ..." → caminho principal → alternativas ("são quatro caminhos: ...") → comando lido em voz alta → o que a saída mostra → ressalva honesta → "O resto, zero trabalho." |
| **s4 Conectando** | confirmação | ~20 s | status → configurações em lista rápida → prova no terminal → **ponte**: "Tudo pronto. Agora a parte que importa." |
| **s5 Demo** | clímax | ~44 s | "Prompt na tela: ..." → "Agora presta atenção!" → cada passo do agente nomeado → resultado → detalhe que prova ("o canal tem cinco vídeos") → "Mas calma, que fica melhor." → tarefa mais difícil → erro → recuperação → resultado → resumo do feito ("Tudo isso sem chave de API e sem eu abrir uma aba.") |
| **s6 Detalhes** | recursos de controle | ~20 s | 2 ou 3 recursos, cada um aberto por uma pergunta |
| **s7 Fechamento** | resumo + CTA | ~25 s | "Resumindo: ..." (1 frase com a definição completa) → facilidade → abrangência → "O link da documentação está na descrição." → **pergunta de engajamento** ("Testa aí e me conta nos comentários o que o seu agente fez.") → "Se curtiu, deixa o like e se inscreve no canal. Valeu, e até o próximo!" |

Total: ~780 palavras, ~4 min de fala.

## 3. Ritmo medido

- Depois do jumpcut: **~200 palavras/min** em média. O gancho e o clímax vão a 215-245 ppm, e a instalação desce a ~160 ppm (o espectador acompanha o comando).
- O jumpcut remove de 2 a 4 s de pausa por bloco (~8%).

## 4. Escrita para TTS (`scenes.json`)

```json
{
  "voice": "pt-BR-AntonioNeural", "rate": "+10%", "pitch": "+0Hz",
  "scenes": { "s0": "texto...", "s1": "...", "...": "..." }
}
```
- **Markup de pronúncia `{exibido|falado}`:** a legenda/âncora usa o exibido e o TTS lê o falado. Pontuação colada depois da chave fica junto.
  Exemplos reais: `{Chrome|Crôme}` · `{irm|i érre eme}` · `{iex|i é xis}` · `{browse_session_new|browse session new}`.
- **Números por extenso** quando falados: "zero ponto zero ponto dezesseis", "trezentas e trinta mil", "dois fatores".
- **Comandos lidos devagar e por partes:** "{irm|...}, o endereço do instalador, pipe, {iex|...}".
- **Âncoras de corte:** o build procura frases da narração para posicionar shots (`A(s5, "o agente chama")`). Escreva frases de abertura **únicas** dentro do bloco para cada mudança de imagem, e evite repetir a mesma abertura duas vezes no mesmo bloco (senão é preciso usar `nth`).
- Siglas que a voz clonada lê bem ficam escritas normalmente (`KEEP_DISPLAY = {'Chrome'}` no `voice_dub.py`).

## 5. Pipeline de voz

Duas opções; o vídeo final usou a **B**.

**A. edge-tts (rápida, gratuita):** `scripts/narration.py`. Voz `pt-BR-AntonioNeural`, `rate +10%`, com tempos por palavra via `WordBoundary`. Saída `narration/sN.mp3 + sN.json`.

**B. Voz clonada do criador (Gemini TTS):** `scripts/voice_dub.py`, que depende do projeto local `C:\Projetos\ai-google-voice-clone` (ou `$VOICE_CLONE_DIR`), com `.env` e `voice_profile.json`.
1. Gera o áudio com a voz registrada (`language_code pt-BR`, estilo de `TTS_STYLE`).
2. Faz ASR independente com timestamps.
3. **Confere o conteúdo:** rejeita se o erro passar de 15% ou houver um trecho divergente de 6 palavras ou mais (grava `sN_rejected.json` e tenta de novo).
4. Remove ruído com perfil medido nas pausas reais (`NOISE_REDUCTION_DB=20`, `NOISE_FLOOR_DB=-50`).
5. Alinha cada palavra do roteiro aos tempos reconhecidos e interpola as que não casaram.
Saída: `narration_daniel/sN.wav + sN.json`.

**Depois de A ou B:** `scripts/jumpcut.py <ffmpeg> <pasta>`, que encurta as pausas no estilo YouTube:
- silêncio = RMS < **-38 dB** em janelas de 10 ms; pausas < 0,25 s ficam intactas
- pausa > 0,5 s (fim de frase) vira **0,42 s**; pausa curta (vírgula) vira **0,22 s**
- cabeça 0,02 s, cauda 0,08 s, micro-fade de 6 ms nas emendas
- remapeia os tempos das palavras → `sN_cut.wav + sN_cut.json` (é isso que o build consome)

## 6. Exemplo completo

Ver `examples/opencode-browse/scenes.json`: é o texto exato do vídeo de referência e o melhor guia de tom.
