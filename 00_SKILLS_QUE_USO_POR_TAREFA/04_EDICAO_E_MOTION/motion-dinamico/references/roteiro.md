# Roteiro e decupagem

Antes de escrever código, monte a tabela:

| início | fim | frase na tela | recurso visual | transição |
|---|---|---|---|---|
| 0,0 | 2,4 | Pare de editar vídeo na mão | texto + `c.icone('camera')` | (abertura) |
| 2,4 | 4,6 | Uma ideia por tela | texto com marca-texto | direita |
| 4,6 | 7,0 | 30 mil views | `c.numero` + `c.imagem` (print) | baixo |
| 7,0 | 9,5 | Entre na comunidade | texto + `c.botao` com clique | cima |
| 9,5 | 12,0 | InsidersAI | `c.logo` com glitch | esquerda |

Cada linha dura 0,7 a 2,5 s. Alterne transições horizontais e verticais.

## Qual recurso para cada tipo de frase
- **Número ("30 mil", "3x"):** `c.numero(valor, {sufixo, rotulo})`. O número sobe e pulsa no fim.
- **Preço:** `c.numero(97, {prefixo:'R$ ', decimais:0})` e um `c.som('obturador', t, 0.4)` na revelação.
- **Ferramenta ou produto:** `c.imagem` com o print da tela, mais `c.pilula` com o nome.
- **CTA ("entre", "baixe", "comente"):** `c.botao(txt, {clique: t})` com o clique marcado; fecha com `c.logo`.
- **Pergunta:** texto grande com a palavra-chave em destaque, sem ícone, para dar respiro.
- **Lista de itens:** uma cena por item, cada um com `c.icone` diferente.
- **Gancho (primeira frase):** texto grande, 1 ícone, entrada imediata (`t` baixo).
