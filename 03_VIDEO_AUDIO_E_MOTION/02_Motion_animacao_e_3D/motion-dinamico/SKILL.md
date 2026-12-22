---
name: motion-dinamico
description: Cria Reels e vídeos de divulgação animados em código (tipografia cinética, ícones, prints de tela, números, câmera 3D com transições direcionais), 100% em motion ou por cima de um vídeo gravado, com prévia no navegador e render em MP4 com motion blur e áudio mixado. Use quando a pessoa pedir motion, Reels animado, vídeo de lançamento ou legenda cinética.
---

# Motion dinâmico

Skill da comunidade InsidersAI para produzir motion design de nível de agência sem After Effects: o Claude escreve uma página HTML usando o motor `assets/motion.js`, a pessoa vê a prévia no navegador e o `scripts/render.mjs` exporta o MP4 quadro a quadro.

Dois modos, mesmo motor:
- **100% motion:** tipografia, ícones, telas e números animados em cima de um fundo vivo, no ritmo da narração (ou da música).
- **Sobre vídeo gravado:** a filmagem vira a camada de baixo (`m.filmagem`) e o motion entra por cima — legenda cinética, palavras-chave, zoom de soco, telas e CTA.

## Antes de começar
Confirme (ou descubra nos arquivos que a pessoa mandou):
1. **Áudio:** narração pronta? Se sim, gere os tempos de cada palavra com `scripts/transcrever.py` (ou use um JSON de palavras que já exista). Sem narração, o ritmo vem da música (batidas) ou de um tempo fixo por palavra.
2. **Roteiro:** o texto exato que vai aparecer. Uma ideia por tela.
3. **Identidade:** tema (`brasa`, `neon`, `rosa`) ou cores/fontes da marca, logo, prints de tela do produto.
4. **Formato:** 1080×1920 (Reels/TikTok/Shorts) é o padrão; 1080×1080 e 1920×1080 também funcionam.

Dependências na máquina: Node 18+, ffmpeg e Playwright (`npm i -D playwright && npx playwright install chromium`). Para transcrever: `pip install faster-whisper`.

## Fluxo de trabalho
1. **Copie o kit** para a pasta do projeto: `assets/motion.js`, `assets/template.html` (renomeie) e os arquivos de mídia.
2. **Transcreva** (se houver narração): `python3 scripts/transcrever.py narracao.wav` → gera `falas.js` (`window.FALAS = [{p, i, f}]`).
3. **Faça a decupagem** antes de escrever código: uma tabela com `início | fim | frase na tela | recurso visual | transição`. Leia `references/roteiro.md` para escolher o recurso certo para cada tipo de frase.
4. **Escreva as cenas** no HTML (API em `references/componentes.md`). Cada cena é uma tela; os tempos dos elementos são relativos ao início da cena, e as frases podem pegar os tempos direto da narração com `falas: FALAS`.
5. **Revise por quadros parados**, não pelo vídeo inteiro: `node scripts/render.mjs projeto.html --quadros 1.2,3.4,5.6` gera JPGs desses instantes. Monte uma folha de contato e olhe com atenção (texto cortado, sobreposição, área vazia, legibilidade). Inclua sempre quadros **no meio das transições**.
6. **Render final:** `node scripts/render.mjs projeto.html --saida final.mp4` (motion blur com 4 subquadros, áudio mixado com a trilha abaixando sob a voz, normalizado em −14 LUFS).
7. **Entregue** o MP4 e o HTML (a pessoa ajusta texto/tempo e renderiza de novo).

## Princípios de edição (aprendidos com revisões reais — siga sempre)
Esses pontos vieram de correções feitas pelo Leonam na edição do vídeo do InsidersAI. Eles são o que separa "animação de template" de motion sofisticado:

1. **Transições entre telas são direcionais, de câmera.** A tela nova vem da direita (câmera andando para a direita) ou de baixo/de cima (câmera subindo ou descendo). As duas telas andam juntas, como uma câmera passando por elas. **Nunca empilhe uma tela na frente da outra com zoom** — fica esquisito. No motor: `m.cena(t0, t1, { transicao: 'direita' | 'cima' | 'baixo' | 'esquerda' }, ...)`. Alterne horizontal e vertical para dar ritmo.
2. **Esmaeça antes de trocar.** O conteúdo da tela que sai perde opacidade aos poucos antes de a câmera andar e termina de sumir durante o movimento. O motor faz isso sozinho nas transições de câmera; em cortes, use `sai: 'esmaecer'` (padrão).
3. **Toda transição de câmera tem bounce.** A câmera passa um pouco do ponto e volta assentando (`inOutMola`). Transição seca, linear ou que para de uma vez parece dura.
4. **Ease in-out em tudo.** Além do quique, as animações aceleram e desaceleram suavemente (`inOutMolaSuave` nas entradas de texto, `inOutMolaForte` em ícones/botões/pílulas). Evite `linear` em qualquer coisa que se mova na tela (só câmera de deriva lenta usa linear).
5. **Câmera 3D viva + borrão de movimento.** Cada cena tem uma deriva lenta de zoom e uma órbita 3D sutil (`orbita: true`, padrão); as transições inclinam as telas em 3D e a câmera recua no meio do movimento. O render soma subquadros (`--sub 4`), que dá motion blur real em tudo que se move rápido. Não desligue isso no render final.
6. **SFX de obturador de câmera** marca cada troca de tela (o motor registra sozinho; troque com `som: 'outro'` ou `som: null`). Use também em cliques e na revelação do preço, com volume menor (`c.som('obturador', t, 0.4)`).

Outras regras de ofício (ver `references/linguagem.md`): uma ideia por tela (0,7–2,5 s), texto entra palavra a palavra no tempo da fala, uma palavra de destaque por frase (cor + itálico ou marca-texto), nada fica parado, fundo escuro com uma cor dona, logo com glitch no fim.

## Modo sobre vídeo gravado
Leia `references/sobre-video.md`. Resumo: `const f = m.filmagem({ src: 'gravacao.mp4' })`, legenda com `m.legenda(FALAS, { destaques: [...] })`, zoom de soco com `f.zoom(t, 1.2, { ate: t2 })`, telas e ícones em cenas por cima. O render extrai os quadros da filmagem sozinho e usa o áudio dela.

## Quando algo der errado
- Página em branco no render: abra o HTML no navegador e veja o console (erro de JS na decupagem).
- Fonte trocada: o render precisa de internet para as Google Fonts, ou instale as fontes na máquina.
- Texto saindo da tela: diminua `tamanho` ou quebre a linha com `\n`.
- Palavra fora de sincronia: confira `FALAS` (o Whisper às vezes junta/separa palavras); passe `tempos: [...]` manuais para aquela frase.
