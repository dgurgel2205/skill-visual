# OpenCode + Browse: roteiro e plano de cortes

**Título (sugestão):** OpenCode agora controla o SEU navegador (Browse + MCP)
**Duração alvo:** ~6:15 (mínimo pedido: 5:00) | **Formato:** 1920x1080, 30 fps | **Idioma:** pt-BR
**Ritmo:** cortes de 3 a 8 s, nada fica parado por mais de 8 s; B-roll acelerado (x2 a x4) enquanto a narração explica.

Fontes de conteúdo: (1) post do @opencode no X, 6 nov 2026; (2) página opencode.ai/product/browse; (3) sua gravação `0-conf.mp4` (4:15, 2560x1550).
Tudo que a narração afirma vem dessas três fontes. Nada foi inventado além disso.

**Conta de tempo:** a narração tem ~680 palavras (~4:25 a 155 ppm). A linha do tempo fecha em 6:15 porque inclui título, 7 cartões de capítulo, trilha, e os trechos de demo em que o agente trabalha e a tela fala sozinha. Se você preferir mais fala, dá para expandir as cenas 2 e 6.

## Regras de zoom (terminal)
Sempre que houver comando sendo digitado em terminal (PowerShell ou OpenCode):
1. **Zoom in** de 1.0x para **1.4x** em **1,6 s**, `cubic-bezier(.65,0,.35,1)` (ease-in-out), com a câmera centralizada na linha do prompt. 1.4x (janela de ~1370 px de largura) foi escolhido para o comando inteiro caber; em 1.9x a linha era cortada. Prompts longos do OpenCode que quebram em 2 linhas usam 1.25x.
2. **Segura** enquanto digita (câmera acompanha o cursor com deriva lenta de ~2% para não ficar estática).
3. **Zoom out** de volta a 1.0x em **1,6 s** assim que o comando é executado ou a saída começa.
Demonstração animada: abra `assets/motion/elements.html` e role até "Zoom suave no terminal".

## Mapa de cenas

| # | Tempo | Visual | Narração (pt-BR) | Motion |
|---|-------|--------|------------------|--------|
| 0 | 0:00 - 0:22 | Cold open: clipe do agente abrindo o YouTube (vídeo fonte 136-168 s, x3), cortes a cada 3 s: terminal -> aba do canal abrindo -> resposta final | "Imagina dizer pro seu agente: abre o meu canal do YouTube e me diz qual foi o último vídeo. E ele fazer isso no seu navegador de verdade, com as suas abas, os seus logins, as suas extensões. Isso não é futuro: o OpenCode lançou isso essa semana, e se chama Browse. Neste vídeo eu mostro o que é, como instalar e como funciona na prática." | Callout `[1] servidor MCP` aos 0:12 |
| 1 | 0:22 - 0:34 | **Título** `title.png` | (música sobe, sem fala) | Título digita em 0,8 s; cursor pisca |
| 2 | 0:34 - 1:12 | **[01] O anúncio.** `chapter-01` (1,2 s) -> captura do X `x-feed.png` com pan suave de cima para baixo -> `xcard.png` | "Tudo começou em 6 de novembro, quando a conta oficial do OpenCode postou: OpenCode Browse já está disponível, e ele deixa o seu agente controlar o seu navegador real, com as suas abas, logins e extensões. O post passou de 335 mil visualizações, 5 mil curtidas e 473 reposts. E na busca você já vê gente testando e comentando, inclusive em português. O ponto que mais chamou atenção: não é só para o OpenCode. A página fala que funciona com qualquer cliente MCP." | `lt-x.png` aos 0:40; contadores do `xcard` sobem de 0 até o valor em 1 s |
| 3 | 1:12 - 2:00 | **[02] O que é.** `chapter-02` -> docs `docs-dark-viewport.png` (zoom lento no hero) -> `features.png` -> destaques um a um | "Então o que é o Browse? Segundo a documentação, são duas peças: um servidor MCP e uma extensão para navegadores Chromium. Os agentes abrem e controlam abas usando Playwright, tiram screenshots, gravam a tela, e tudo isso em abas de segundo plano, agrupadas, fora do seu caminho. Quando chega a sua vez, num login, num código de 2FA ou num pagamento, o agente devolve a aba pra você e só continua quando você clica em Continue. Funciona em Chrome, Edge, Brave, Arc, Vivaldi, Opera e outros Chromium. E o melhor: sem chaves e sem setup, porque ele usa os sites em que você já está logado." | `lt-docs.png` em 1:14; cada item do `features` acende ao ser citado (opacidade 40% -> 100%, 200 ms) |
| 4 | 2:00 - 3:00 | **[03] Instalando.** `chapter-03` -> fonte 16-40 s (Chrome Web Store, instalado no Edge) x1.5 -> `install.png` -> fonte 40-72 s (onboarding + PowerShell) | "A instalação começa pela extensão. Você abre a Chrome Web Store, procura por browse e instala. Eu fiz no Edge, e funcionou do mesmo jeito. A extensão abre uma página, Connect your agent, que te guia pelo resto. Se preferir a linha de comando, a página oferece quatro caminhos: curl, PowerShell, npm ou bun. No Windows, é esse comando aqui: irm, o endereço do instalador, pipe, iex. [ZOOM IN no terminal digitando] Ele baixa a versão 0.0.16, instala o browse e já mostra o trecho de configuração do MCP. Repara que ele pergunta em qual agente configurar. Eu marquei o OpenCode, mas tem Claude Code, Codex, Gemini CLI, Copilot CLI, VS Code e outros na lista." | `lt-ext.png` em 2:04; zoom no PowerShell (fonte 56-64 s) conforme regras acima; callout `✓ browse 0.0.16 installed` |
| 5 | 3:00 - 3:40 | **[04] Conectando.** `chapter-04` -> fonte 72-112 s (tela "Connected", Settings) -> fonte 112-120 s (OpenCode `/status`) | "Voltando na página da extensão, o status muda pra Connected. Nas configurações dá pra escolher onde os agentes abrem as abas, agrupar por sessão ou todos juntos, fechar abas ociosas depois de um tempo e até mostrar o cursor do agente na página. No OpenCode, o comando barra status mostra: um servidor MCP, browse, conectado. Pronto, nenhuma linha de código." | Zoom suave no `/status` (fonte 112-120 s); callout `browse · Connected` em verde |
| 6 | 3:40 - 5:00 | **[05] Demo.** `chapter-05` -> fonte 120-255 s com cortes e aceleração (x2 a x4), pausando em 4 momentos-chave | "Agora a parte divertida. No OpenCode eu digito: abra o canal gugas-ai no YouTube e me diga qual o último vídeo publicado. [ZOOM IN digitando] Olha o que acontece: o agente chama browse_session_new, depois browse_execute, que roda código Playwright na página. Uma janela do navegador abre, com o canal carregado, e o agente lê a página, extrai os títulos e responde: o último vídeo é esse, publicado há 12 horas. Aí eu peço outra coisa: qual é o primeiro vídeo? [ZOOM IN digitando] Esse dá mais trabalho: o agente tenta uma abordagem, esbarra num erro, ajusta o código e tenta de novo, até chegar na resposta, com a data de publicação. Tudo isso sem eu encostar no mouse." | `callouts.png`: `✓ browse_session_new` (3:55), `✓ browse_execute` (4:00), `! erro -> ajuste` (4:35); zoom in/out nos dois prompts (fonte 120-128 s e 184-192 s); contador de tempo discreto no canto |
| 7 | 5:00 - 5:40 | **[06] Handoff e allowlist.** `chapter-06` -> `handoff.png` animado em 3 passos -> `features.png` com [3] e [8] em foco | "Mas e se o agente precisar entrar numa conta? É aqui que o handoff entra. O agente chama handoff, a aba volta pra você, você faz o login ou o 2FA e clica em Continue. E se você quer um limite, existe a allowlist: você diz em quais sites as abas daquela sessão podem navegar, e qualquer outro é bloqueado." | Setas do `handoff.png` desenham em sequência (400 ms cada); botão Continue pulsa 1x |
| 8 | 5:40 - 6:15 | **[07] Fechamento.** `chapter-07` -> resumo em 3 bullets -> `outro.png` | "Resumindo: Browse é um servidor MCP mais uma extensão Chromium que deixa o seu agente usar o seu navegador real, em segundo plano, com handoff pra quando você precisa agir e allowlist pra manter o controle. Instalar leva poucos minutos, e como é MCP, funciona fora do OpenCode também. O link da documentação está na descrição. Se você testar, me conta nos comentários o que o seu agente fez. E se curtiu, deixa o like e se inscreve." | `outro.png`: botão Inscrever-se vermelho + Like com a mão do YouTube; CTA aparece em 0,5 s |

## Mapa do vídeo fonte (`0-conf.mp4`, 4:15)
Marcações a cada 8 s, +-8 s de margem; refino frame a frame na montagem.

| Fonte | Conteúdo | Uso |
|-------|----------|-----|
| 0:00 - 0:16 | Página de docs (Install) e topo | Cena 3 (docs) / cortar |
| 0:16 - 0:40 | Chrome Web Store, extensão "browse" instalada no Edge | Cena 4 |
| 0:40 - 0:56 | Onboarding "Connect your agent" | Cena 4 |
| 0:56 - 1:04 | PowerShell: `irm .../install.ps1 | iex` | **Zoom** (Cena 4) |
| 1:04 - 1:12 | Saída: "browse 0.0.16 installed", seletor de agentes | **Zoom** (Cena 4) |
| 1:12 - 1:52 | Status "Connected", tela de Settings | Cena 5 |
| 1:52 - 2:00 | OpenCode `/status`: 1 MCP, browse conectado | **Zoom** (Cena 5) |
| 2:00 - 2:08 | Prompt digitado: "Open http://www.youtube.com.br/@gugas-ai ..." | **Zoom** (Cena 6) |
| 2:08 - 2:48 | Agente executa, janela do YouTube abre | Cena 0 e Cena 6 (x3) |
| 2:48 - 3:04 | Resposta: último vídeo | Cena 6 |
| 3:04 - 3:12 | 2o prompt digitado: "primeiro vídeo" | **Zoom** (Cena 6) |
| 3:12 - 4:08 | Várias tentativas, erro vermelho, ajuste | Cena 6 (x4) |
| 4:08 - 4:15 | Resposta final | Cena 6 |

## Pontos de atenção
- **A confirmar na montagem:** li os quadros da demo (2:08 a 4:15) em baixa resolução. Antes de gravar a narração da cena 6 eu confiro frame a frame o texto exato das respostas do agente (título, data) e o que "primeiro vídeo" significou na sua pergunta.
- **Áudio da gravação fonte:** volume médio de -49,8 dB, praticamente mudo. Vou descartá-lo e usar só a narração + trilha.
- **Dados pessoais visíveis no vídeo:** caminho `C:\Users\Daniel`, avatar do perfil do Edge, extensões instaladas (menu), e (nas capturas do X) seu nome/avatar na barra lateral. Plano: desfoque nesses pontos ou recorte (`x-feed.png` já exclui a lateral).
- **Data de gravação/URL:** o prompt usa `youtube.com.br`; se quiser, posso cortar o trecho em que a URL aparece com o domínio errado ou deixar como está.
- **Contagens do X** (335K, 5,4K, 473) são da hora da captura (10 nov 2026); a narração usa "mais de".
- **Status da página:** o rodapé do site mostrava "Degraded performance" na captura; não é citado no vídeo.
