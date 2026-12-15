# Publicação no YouTube: título, descrição, capítulos e hashtags

## Título
- Fórmula: **`Produto` + verbo de ação + benefício para "você"** e, entre parênteses, as tecnologias.
  Ex.: `OpenCode agora controla o SEU navegador (Browse + MCP)`
- Uma palavra em CAIXA ALTA no máximo (a mesma ênfase da thumbnail e do hook). Até ~60 caracteres. Sem emoji no título.
- Entregue 1 título principal + 2 alternativas.

## Descrição (modelo exato)
```
<Parágrafo único, 2 a 4 frases, 1ª pessoa: "Neste vídeo eu mostro ..."; o que é, o diferencial (ex.: "via OAuth em vez de chave de API"), o que fazemos do zero e o resultado final.>

🔗 Documentação: <url oficial>          ← só se a narração mencionar "link na descrição"

0:00 Introdução
0:24 <Capítulo 1>
...
M:SS <Último capítulo>

💬 <pergunta de engajamento ligada ao tema>?
👍 Se curtiu, deixa o like, se inscreve no canal e ativa o sininho!

#Hashtag1 #Hashtag2 ... (12 a 16, sem acento, CamelCase)
```
- **Capítulos:** sempre calculados a partir da timeline do build, nunca estimados: o capítulo N começa em `gancho (0,12 + fala s0 + 0,30) + 2,6 + Σ(0,45 + fala + 0,35)` dos blocos anteriores (o build imprime o `t=` de cada cartão). O primeiro é `0:00 Introdução`. Use os mesmos nomes dos cartões de capítulo, podendo detalhar ("Passo 1: instalar na VPS").
- Emojis só nas 3 linhas fixas (🔗 💬 👍).
- **Termos técnicos em inglês não são traduzidos** no título, na descrição, nos capítulos e nas hashtags (ex.: "Handoff e allowlist", não "Repasse e lista de permissões"; `#Playwright`, `#MCP`).
- **Hashtags:** produto, recurso, protocolo/tecnologias, categoria (`#AgenteDeIA #InteligenciaArtificial #IA #Automacao #OpenSource`) e plataformas mostradas. Se o canal tiver hashtags fixas, pergunte e acrescente no fim.

## Exemplo real (vídeo de referência, 4:04)
```
Neste vídeo eu mostro o OpenCode Browse, lançado em 6 de novembro: um servidor MCP mais uma extensão para navegadores Chromium que deixa o seu agente de IA controlar o seu navegador de verdade, com as suas abas, logins e extensões. Instalamos do zero no Windows, conectamos ao OpenCode e testamos na prática, inclusive uma parte em que o agente dá erro e se corrige sozinho. E como é MCP, funciona também fora do OpenCode.

🔗 Documentação: https://opencode.ai/product/browse

0:00 Introdução
0:24 Capítulo 1: O anúncio do OpenCode Browse
0:53 Capítulo 2: O que é o Browse
1:27 Capítulo 3: Instalando a extensão e o CLI
2:12 Capítulo 4: Conectando ao OpenCode
2:33 Capítulo 5: Demo: o agente abre o meu canal do YouTube
3:18 Capítulo 6: Handoff e allowlist
3:39 Capítulo 7: Fechamento

💬 O que você pediria pro seu agente fazer no navegador? Conta nos comentários!
👍 Se curtiu, deixa o like, se inscreve no canal e ativa o sininho!

#OpenCode #OpenCodeBrowse #MCP #Playwright #AgenteDeIA #InteligenciaArtificial #IA #Automacao #OpenSource #ClaudeCode #Chrome #Edge #Windows
```
