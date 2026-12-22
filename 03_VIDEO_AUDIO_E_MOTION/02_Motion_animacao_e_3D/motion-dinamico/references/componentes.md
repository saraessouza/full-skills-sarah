# API do motor (`assets/motion.js`)

Tempos em segundos. Dentro de `m.cena`, os tempos `t` são relativos ao início da cena.

## Motion.criar(cfg)
`const m = Motion.criar({ largura:1080, altura:1920, fps:30, tema:'brasa', duracao })`
- `tema`: `'brasa'`, `'neon'`, `'rosa'` ou objeto `{ fundo, fundo2, cor, cor2, texto, suave, fonte, fonteDestaque, peso }`.
- `m.sons`: lista `{nome, t, volume}` lida pelo render. `m.duracao`, `m.pronto` (promessa de fontes e imagens).
- `m.desenhar(t)`: desenha o instante `t` (determinístico). `m.tocar()`: prévia com play/pause, barra de tempo e espaço.

## m.cena(t0, t1, opcoes, (c) => {...})
Opções: `transicao: 'direita'|'esquerda'|'cima'|'baixo'` (entrada por câmera, a tela anterior sai junto), `sai: 'esmaecer'` (padrão) ou `false`, `orbita: true` (padrão), `som: 'obturador'` (padrão), outro nome ou `null`.

### c.texto(frase, opcoes)
`{ t, y, x, tamanho, destaque, marca, falas, tempos, passo, largura, cor, easing }`
- `\n` quebra linha. `destaque`: palavra, índice (aceita negativo) ou lista. `marca: true` usa marca-texto em vez de cor+itálico.
- `falas: FALAS` pega o tempo de cada palavra da narração; `tempos: [..]` força tempos manuais.
- O tamanho encolhe sozinho se a frase não couber.
```js
c.texto('Pare de editar\nvídeo na mão', { y: .5, destaque: 'mão', falas: FALAS });
```

### c.icone(nome, { t, y, tamanho, cor, fundo })
Nomes: `raio check estrela seta play coracao camera relogio alvo foguete dinheiro`. Qualquer outro texto (emoji) é desenhado como está.

### c.imagem(src, { t, y, largura, raio, de, rotacao })
Print de tela em moldura com sombra. `largura` é fração da tela (0,8). Aceita caminho relativo ou data URI.

### c.numero(valor, { t, duracao, prefixo, sufixo, decimais, tamanho, rotulo, y })
```js
c.numero(97, { prefixo: 'R$ ', rotulo: 'por mês' });
```

### c.pilula(txt, opcoes) e c.botao(txt, { clique })
`clique` (tempo local) faz o botão afundar, solta um anel e registra SFX com volume 0,4.

### c.logo(txtOuImagem, { t, y, tamanho, glitch })
Logo com aberração cromática e cortes (RGB split). Use no fim.

### c.som(nome, t, volume)
Registra SFX. Nomes sem arquivo viram sons sintéticos: `obturador`, `pop`, `clique`, `whoosh`. Para usar um som seu, ponha `sfx/<nome>.wav` ao lado do HTML.

## Outros
- `m.legenda(FALAS, { destaques:[...], palavras:3, tamanho:84, y:.74, maiuscula:true })`
- `m.filmagem({ src, inicio })` devolve `f`; `f.zoom(t, escala, { ate, x, y })` (tempos absolutos).
- `m.audio('narracao.wav')`: só para ouvir na prévia (o render usa `--audio`).
- Easings: `Motion.easings.inOutMola | inOutMolaSuave | inOutMolaForte | linear` (passe `easing:` nas opções).

## Render
`node scripts/render.mjs projeto.html --saida final.mp4 [--sub 4] [--fps 30] [--audio voz.wav] [--trilha musica.mp3] [--ate 6]`
`--quadros 1.2,3.4` grava JPGs em `quadros/` ao lado do HTML. Áudio: voz + trilha com ducking + SFX, normalizado em -14 LUFS (sem voz nem trilha só limita picos).
