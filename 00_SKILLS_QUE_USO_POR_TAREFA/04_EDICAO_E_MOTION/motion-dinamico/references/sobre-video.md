# Modo sobre vídeo gravado

```js
const m = Motion.criar({ largura:1080, altura:1920, fps:30, tema:'brasa', duracao: 30 });
const f = m.filmagem({ src: 'gravacao.mp4', inicio: 0 });   // camada de baixo
m.legenda(FALAS, { destaques: ['IA','grátis'], y: 0.74 });  // legenda cinética
f.zoom(4.2, 1.2, { ate: 5.0 });                              // zoom de soco (tempos absolutos)
m.cena(8, 10.5, { transicao: 'direita' }, (c) => {           // motion por cima
  c.imagem('print.png', { y: 0.45 });
  c.texto('Olha esse resultado', { y: 0.12, tamanho: 90, destaque: 'resultado' });
});
m.tocar();
```

- Gere `falas.js` da própria gravação: `python3 scripts/transcrever.py gravacao.mp4`.
- No render, o `render.mjs` extrai os quadros da filmagem com ffmpeg e usa o áudio dela (a não ser que você passe `--audio`).
- Sem `m.cena` cobrindo o trecho, só a filmagem aparece. Fundo vivo fica oculto; use `Motion.criar({fundo:true})` para mantê-lo.
- `duracao` no `criar` define o tamanho quando só há filmagem; sem ele vale a duração do vídeo.
- Prefira cenas curtas (1 a 2,5 s) e deixe o rosto livre: texto no terço de cima ou de baixo (`y`).
