# 02 · Direção visual, fotos e componentes

## Antes de desenhar: pesquisar referência

1. Pesquise **no Behance, no nicho do cliente** (e no Dribbble quando fizer sentido): `landing page <nicho>`, `website <nicho>`, `web design <nicho> brasil`. Ordene por "mais avaliado".
2. Separe 3 a 5 trabalhos. Para cada um, escreva **uma linha** do que será aproveitado: estrutura da capa, hierarquia, tipo de prova, ritmo das dobras. Nunca arte, texto, logo ou foto de terceiros.
3. **Não reaproveite a diagramação de um projeto anterior** (nem da sua própria última LP). Se a capa ficou "foto à direita, texto à esquerda, 3 selos" no projeto passado, proponha outra estrutura agora.

## Duas direções, uma peça cada (PARAR e perguntar)

Monte **a capa** (topo + faixa de selos) em **duas direções realmente diferentes** (estrutura, cor dominante, tipo de foto), no mesmo cliente, com a mesma copy. Mostre os dois prints e pergunte: "Direção A ou B?". Só depois de aprovado, monte a página inteira.

Cada direção diz em 3 linhas: a ideia, as referências usadas e **o movimento próprio** da marca.

### Movimento próprio da marca

Cada LP tem **um movimento que só faz sentido para aquela marca**, tirado da logo ou do negócio. Escreva em 1 linha qual é e por quê, e mostre na aprovação.

| Origem | Movimento possível |
|---|---|
| Logo com linhas/sulcos | Linhas se desenhando (`stroke-dashoffset`), foto "brotando" de baixo (`clip-path`) |
| Produto que se enche, empilha ou corta | O produto "entrando" na cena; contador que sobe |
| Negócio de movimento (logística, entrega) | Elemento que atravessa a faixa de selos uma vez |
| Serviço de precisão | Linhas de grade que se alinham ao carregar |

Não reaproveite `@keyframes` de outro projeto sem trocar a ideia. Respeite `prefers-reduced-motion`.

## Grade de 12 colunas

Tudo no esquadro: contêiner de 1200 px, 12 colunas, gutter de 24 px (modelo: classes `.g`, `.c-N`, `.de-N`). Texto e foto ocupam colunas inteiras (6+6, 5+7, 8+4). Nada flutuando fora da grade, nada inclinado.

**Nada decorativo que não gere lead.** Cada elemento informa, prova ou leva ao contato. Corte régua colorida entre dobras, ícones soltos, formas ornamentais.

## Capa

- **Foto gerada já em 16:9**, com **área livre do lado do texto** (peça isso no prompt: "espaço negativo à esquerda"). Versão **4:5** da mesma cena para o celular, via `<picture>`:
  ```html
  <picture>
    <source media="(min-width:768px)" srcset="img/capa-16x9.jpg">
    <img src="img/capa-4x5.jpg" alt="..." width="1080" height="1350" fetchpriority="high">
  </picture>
  ```
- **Nunca** uma foto vertical esticada ou cortada no desktop.
- **Produto perto e grande.** Plano aberto demais perde o produto.
- Contraste do texto sobre foto: degradê ou escurecimento atrás do texto.

### Prompt de capa (modelo)
> Fotografia publicitária, 16:9, [produto/serviço] em primeiro plano, grande, [ambiente real do cliente], luz natural, **espaço vazio e limpo à esquerda** para texto, sem texto, sem logo, sem marca d'água. [Cores da marca como acento, se fizer sentido.]

Depois gere a versão 4:5 da **mesma cena**, com o produto centralizado e espaço livre embaixo ou em cima.

## Grifo (destaque no título)

**Barra reta na cor da marca, uma barra por linha, texto branco centrado na vertical.** Sem ponta inclinada, sem escada. No CSS, é um `span` em linha com `box-decoration-break: clone` e padding vertical **simétrico** (é ele que centra o texto):

```css
.grifo{background:var(--marca);color:#fff;padding:.1em .3em;
  -webkit-box-decoration-break:clone;box-decoration-break:clone;line-height:1.5}
```
Confira no celular: cada linha vira uma barra; palavra sozinha numa barra ou barra estourando a tela = reescreva o título.

## Faixa de selos / provas

Logo abaixo do topo. **Itens juntos numa linha, alinhados à esquerda, separados por traço vertical fino** (`border-left:1px`). 3 itens curtos (número + rótulo). Só prova confirmada.

## CTA

- **Grande**, com **cor que contrasta com a página** (se a marca é azul, o botão é laranja; não use a cor de fundo como cor do botão).
- Leva ao **WhatsApp** (ícone branco). Texto com verbo e benefício: "Pedir meu orçamento", "Fale com um especialista".
- O botão "Fale com um especialista" pode ir **em 2 linhas com seta em bolinha** (`.btn.duas` no modelo).
- Repita o CTA: no topo, na capa, nos cards e na chamada final. No celular, barra fixa de ação.

## Fotos: real, IA ou stock

- Foto real boa: use. Foto real ruim (tremida, escura, fundo bagunçado): **gere com IA** (Nano Banana / Gemini image ou Magnific), mantendo o produto fiel ao real (passe a foto real como referência).
- **Avise sempre** o que é IA ou stock (no resumo da entrega e no "a confirmar"), para o cliente trocar por foto própria depois.
- Pessoas e fachadas reais do cliente **não** se inventam: se não há foto, deixe um espaço bem marcado ou use produto/ambiente.
- Comprima: JPG ~80%, capa até ~250 KB, demais até ~150 KB. `og.jpg` 1200×630.
