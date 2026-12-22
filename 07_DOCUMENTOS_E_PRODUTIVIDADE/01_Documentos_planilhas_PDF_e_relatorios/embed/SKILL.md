---
name: embed
description: Lê uma Landing Page completa em HTML e extrai os componentes complexos (que o GreatPages não reproduz nativamente) como arquivos HTML standalone, prontos pra colar no bloco de código `</>` do GreatPages. Use quando o usuário pedir para "preparar a LP pro GreatPages", "extrair embeds", "gerar bloco de código", "separar componentes da LP", "transformar LP em embeds", ou fornecer um arquivo HTML de LP e mencionar GreatPages. Cada embed gerado é auto-contido, com CSS escopado, JS prefixado, fundo transparente e responsivo.
---

# /embed — Extrator de componentes para GreatPages

Esta skill recebe uma LP em HTML e devolve **um arquivo HTML por componente complexo**, pronto pra colar no bloco `</>` do GreatPages. Componentes simples ficam de fora — esses o usuário monta nativo no editor.

## Quando usar

- Usuário tem uma LP em HTML pronta e quer publicar no GreatPages.
- Usuário pede "extrair", "separar", "embedar", "preparar pro GreatPages".
- Usuário cola um arquivo `.html` e menciona GreatPages, WordPress (bloco de código) ou qualquer page builder com bloco `</>`.

## Workflow

### Etapa 0 — Carregar referência

**Sempre ler `REFERENCE.md` desta mesma skill antes de classificar.** Ele contém os casos resolvidos anteriores, com classificação e raciocínio. Use como espelho: se o componente atual se parece com algum caso de lá, siga a mesma decisão.

### Etapa 1 — Ler a LP

- Pedir o caminho do arquivo HTML se não foi dado.
- Ler o arquivo inteiro com `Read`.

### Etapa 2 — Classificar cada bloco visual

Percorrer a LP de cima a baixo, identificando cada seção/componente. Para cada um, atribuir uma das três classes:

- 🟢 **Extrair** — GreatPages não faz isso nativo, ou faria mas perderia detalhe importante.
- 🟡 **Caso a caso** — GreatPages faz parecido, mas hover/animação/layout fino justifica extrair.
- 🔴 **Nativo** — Greatpages reproduz bem; não vale virar embed.

#### Critérios de extração 🟢 (regras duras)

Se o componente tiver QUALQUER um destes, é 🟢:

0. **Formulário com tracking V4** (campos ocultos `v4_*` + UTMs + JS que lê URL/persiste em localStorage + first/last-touch + dataLayer.push de eventos): **🟢 obrigatório**. GreatPages não cobre essa lógica nativa, e formulário sem tracking quebra leitura de funil. Validar contra `qa-lp-ponto-conversao` (workshop 08) antes do go-live.
1. **JS com lógica/cálculo**: PMT, countdown, sliders interativos com cálculo, validações dinâmicas.
2. **Pseudo-elementos absolutos decorativos**: `::before`/`::after` com `position: absolute` conectando elementos (timeline, steps numerados com linha, badges flutuantes).
3. **Texto com gradiente** (`-webkit-background-clip: text` em título importante).
4. **Tabelas com células coloridas customizadas** (header colorido + células com cor diferente por coluna).
5. **Modal/overlay** (sempre 🟢, e sempre com truque do `<body>` — ver Regras Técnicas).
6. **Animação condicional**: accordion com `max-height` transition, ícone que rotaciona (`+` virando `×`), reveal on scroll com IntersectionObserver.
7. **Card com badge/tag flutuante** posicionada absoluta por cima do card (`-top-3`, etc.).
8. **Acordeão exclusivo** (abrir um fecha os outros).
9. **Hover sofisticado** que muda mais que cor: `transform: translateY`, `box-shadow` custom, mudança de border + background.
10. **Glassmorphism** (`backdrop-filter: blur` + `rgba` background).

#### Critérios pra deixar nativo 🔴

- Hero **sem** gradient text e sem layout split-com-componente-complexo.
- Stats simples (números grandes + label).
- Cards "ícone + título + texto" sem hover importante.
- Navbar estática.
- Footer.
- Bullet lists, FAQ simples sem animação custom.
- CTA final básico (heading + subtítulo + botão sobre fundo sólido ou gradiente simples).
- Galerias de imagem padrão.

#### Quando 🟡

Componente que cai em 🔴 mas tem **um** detalhe que justifica extrair (hover lift, gradiente sutil, ícone custom). Apresentar pro usuário decidir.

### Etapa 3 — Apresentar a classificação

Mostrar a lista organizada em 🟢 / 🟡 / 🔴 com **justificativa de uma linha** pra cada item. Para 🟢 e 🟡, perguntar: **"Quais você quer extrair? (default: todos os 🟢)"**.

Não extrair sem confirmação. Os 🔴 não entram na pergunta — só listar pra dar visibilidade.

### Etapa 4 — Criar pasta de output

Pasta no mesmo diretório do arquivo de input, nomeada `embeds-{nome-sem-extensao}/`:

- Input: `novas-lps/lp.html` → output: `novas-lps/embeds-lp/`
- Input: `lp-soma-v1.html` → output: `embeds-lp-soma-v1/`

Se a pasta já existir, perguntar antes de sobrescrever.

### Etapa 5 — Gerar um arquivo por componente

Para cada componente escolhido, criar `{nome-do-componente}.html` na pasta. Nome em kebab-case e descritivo: `simulador.html`, `compare-table.html`, `pricing-cards.html`, `faq-accordion.html`, `countdown.html`, `schedule-timeline.html`, etc.

### Etapa 5.1 — Detectar marquees full-bleed e gerar código LP-level

Para cada embed gerado, classificar se ele é **marquee full-bleed** (componente que precisa atravessar a tela inteira borda a borda — marquee horizontal animado, faixa de selos de confiança full-width, etc.).

Heurística pra detectar:
- CSS do componente original tinha `width: 100vw`, ou
- Componente fica no top/bottom de seção ocupando 100% da largura, ou
- Tem `@keyframes` com `translateX` (animação horizontal de marquee), ou
- Usuário explicitou que quer borda a borda.

**Se houver pelo menos 1 marquee full-bleed na lista de extraídos**, gerar **um arquivo extra** na mesma pasta: `_LP-LEVEL-CODE-marquees.html`.

Esse arquivo NÃO é um embed normal — é o código que vai no painel **"Editar código" da LP** (tipo: Funcionamento), não no bloco `</>`. Conteúdo: template completo da seção "Marquee full-bleed (regra fixa)" do SKILL.md, já com:

- Variáveis CSS preenchidas com a paleta do cliente (vermelho/cream/gold etc.)
- Conteúdo de cada marquee preenchido com o texto real extraído da LP
- Placeholders explícitos `#b_XXXXX_SECAO_1`, `.e_XXXXX_BLOCO_1` no lugar dos IDs (com comentário explicando onde o usuário pega)
- Variantes `dark` aplicadas conforme a versão do componente original

No topo do arquivo, header comentado com instruções claras:

```html
<!--
================================================================
CÓDIGO LP-LEVEL — Marquees full-bleed
================================================================
NÃO COLE ESTE ARQUIVO EM UM BLOCO </> NORMAL.
Esse código vai no painel "Editar código" da LP no GreatPages.

PASSOS:
1. Cole cada marquee correspondente no seu bloco </> normal (arquivo
   embed gerado: marquee-XXX.html). Posicione na LP onde quer que
   ele apareça.
2. No painel da seção que contém esse bloco, copie:
   - ID da SEÇÃO (começa com b_, ex: b_3579084_1_xxx)
   - Classe do BLOCO HTML (começa com e_, ex: e_3579084_1_xxx)
3. Substitua os placeholders neste arquivo:
   - #b_XXXXX_SECAO_1 → ID real da 1ª seção
   - .e_XXXXX_BLOCO_1 → classe real do 1º bloco
   - (repetir pros demais)
4. Cole tudo no painel "Editar código" da LP, tipo "Funcionamento".
5. Salve e teste em desktop e mobile.

Detalhes técnicos: veja seção "Marquee full-bleed (regra fixa)" no
SKILL.md da skill /embed.
================================================================
-->
```

Se houver **só 1 marquee full-bleed**, gerar mesmo assim (template suporta 1 ou N marquees — basta remover os entries extras do array `MARQUEES`).

## Regras técnicas do arquivo de embed

Cada arquivo gerado deve seguir estas regras **sem exceção**:

### Estrutura geral

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  /* CSS escopado */
</style>
</head>
<body>
<!-- markup do componente -->
<script>
  /* JS prefixado */
</script>
</body>
</html>
```

### CSS

- **Body transparente**: `body { background: transparent; margin: 0; }` — nunca color de fundo no body.
- **Sem max-width container externo**: o GreatPages controla o wrapper.
- **CSS variables escopadas no namespace**, NUNCA em `:root`. Usar a classe-raiz como escopo:
  ```css
  .{namespace} {
    --cor-primaria: #007ab7;
    --cor-fundo: #f0f7fb;
  }
  .{namespace} .button { background: var(--cor-primaria); }
  ```
- **Reset escopado**:
  ```css
  .{namespace}, .{namespace} *, .{namespace} *::before, .{namespace} *::after {
    box-sizing: border-box;
  }
  ```
- **Namespace = nome do componente em kebab-case + `-wrap`** (ex: `.simulador-wrap`, `.pricing-cards-wrap`, `.faq-accordion-wrap`). Toda regra CSS começa com esse seletor.
- **Sem Tailwind**. Se a LP usava Tailwind, **converter para CSS puro**. Não importar `cdn.tailwindcss.com` no embed (lento, pesa, polui escopo global do GreatPages).
- **Fontes**: se a LP usa Google Fonts, importar `<link>` no `<head>` do embed. Se for fonte exótica, manter fallback robusto.
- **Ícones Lucide**: se a LP usa, importar `<script src="https://unpkg.com/lucide@latest"></script>` e chamar `lucide.createIcons()` no fim do JS do embed. Lucide é idempotente entre embeds.
- **Responsivo**: replicar todos os breakpoints relevantes. Default mobile-first quando possível.

### JS

- **Tudo dentro de IIFE** pra não vazar pro escopo global:
  ```html
  <script>
  (function() {
    'use strict';
    // código aqui
  })();
  </script>
  ```
- **Prefixar IDs**: `cd-days` → `embed-cd-days`. Ou usar querySelector dentro do scope do `.namespace-wrap` do próprio embed pra não bater com outros.
- **Funções nomeadas com prefixo curto**: `simCalcular`, `cdUpdate`, `faqToggle`. Nunca `calcular`, `update`, `toggle` soltos.
- **IntersectionObserver escopado**: observar só elementos dentro do próprio embed.

### Modal (regra fixa)

Sempre que o componente abrir um modal/overlay com `position: fixed`:

```js
// No init, mover o modal pra <body> pra escapar de containers com transform/filter
const modal = document.querySelector('.namespace-wrap .modal');
if (modal && modal.parentElement !== document.body) {
  document.body.appendChild(modal);
}
```

**Por quê**: containers do GreatPages (e WordPress/Elementor) frequentemente aplicam `transform` ou `filter`, o que cria um novo containing block e quebra `position: fixed` do modal.

### Marquee full-bleed (regra fixa)

Quando o componente é um marquee horizontal (ou qualquer barra que precisa atravessar a tela inteira de **borda a borda**), o bloco `</>` do GreatPages **vai limitar a largura** — ele renderiza dentro de uma coluna/seção com largura máxima e padding lateral. O marquee fica "ilhado" no meio da tela em vez de full-bleed.

#### O que NÃO funciona

1. ❌ **`width: 100vw` + `margin-left: calc(50% - 50vw)` dentro do embed**: o GP não centraliza a seção/coluna no viewport de forma consistente — o offset gera overflow assimétrico (escapa pra um lado e corta no outro), e quebra ainda mais em mobile.
2. ❌ **CSS no painel "Editar código" da LP mirando a seção (`#b_xxx`) com mesmo truque vw**: mesma matemática, mesmo problema. Funciona em desktop, quebra em mobile.
3. ❌ **Esconder o bloco via toggle "Mostrar no desktop/mobile" do GP**: tira o elemento do DOM e o JS perde a âncora de posição.

#### O que funciona — injetar no `<body>` via JS

O marquee é gerado por JS e anexado direto no `<body>`, escapando de qualquer container. Posicionamento via `position: absolute` + `top` calculado a partir do `getBoundingClientRect()` da seção-âncora.

**Setup necessário no GreatPages:**

1. **Bloco `</>` original** com o marquee fica onde tá — só serve de âncora de posição agora.
2. **Identificar 2 seletores do GP**:
   - **ID da SEÇÃO** (ex: `#b_3579084_1_xxx`) — pai do bloco, serve de âncora.
   - **Classe do BLOCO HTML** (ex: `.e_3579084_1_xxx`) — o elemento que renderiza o marquee duplicado e precisa ser ocultado.
   - O GP mostra ambos no painel de configurações do bloco/seção em "Classe CSS do elemento".
3. **Criar um código LP-level** em "Editar código" (tipo: Funcionamento) que:
   - Esconde o bloco original via `.e_xxx { visibility: hidden !important; }`
   - Reserva altura na seção via `#b_xxx { min-height: 90px; }`
   - Injeta o marquee no body com JS
   - Reposiciona via `ResizeObserver` + `scroll` + `resize` + timeouts

**Template do código LP-level** (substituir IDs/classes/conteúdo):

```html
<style>
/* Esconde o conteúdo do BLOCO original (mantém só como referência DOM) */
.e_XXXXX_BLOCO_1, .e_XXXXX_BLOCO_2 { visibility: hidden !important; }

/* SEÇÃO reserva espaço pro marquee injetado sobrepor */
#b_XXXXX_SECAO_1, #b_XXXXX_SECAO_2 { min-height: 90px; }

/* Body como containing block do absolute */
body { position: relative !important; overflow-x: hidden !important; }

.tm-marquee-fb {
  position: absolute; left: 0; width: 100vw;
  padding: 22px 0; overflow: hidden; z-index: 2;
  font-family: 'Manrope', sans-serif;
  background: #B8362E; color: #F4EDDD;
  border-top: 3px solid #F2C94C; border-bottom: 3px solid #F2C94C;
  box-sizing: border-box; visibility: visible;
}
.tm-marquee-fb.dark { background: #1F1410; border-color: #B8362E; }
.tm-marquee-fb .content {
  display: inline-block; white-space: nowrap;
  animation: tmScroll 28s linear infinite;
  font-weight: 800; font-size: clamp(20px, 3.6vw, 40px); line-height: 1;
}
.tm-marquee-fb .star { color: #F2C94C; margin: 0 24px; }
.tm-marquee-fb em { font-style: normal; color: #F2C94C; }
@keyframes tmScroll { from {transform: translateX(0)} to {transform: translateX(-50%)} }
@media (max-width: 360px) {
  .tm-marquee-fb { padding: 14px 0; }
  .tm-marquee-fb .star { margin: 0 16px; }
}
</style>

<script>
(function() {
  var MARQUEES = [
    { id: 'b_XXXXX_SECAO_1', dark: false, content: 'Texto 1 <span class="star">&#10022;</span> Texto 2 <span class="star">&#10022;</span> ' },
    { id: 'b_XXXXX_SECAO_2', dark: true,  content: '<em>Destaque</em> <span class="star">&#10022;</span> Texto <span class="star">&#10022;</span> ' }
  ];
  function build() {
    MARQUEES.forEach(function(cfg) {
      var anchor = document.getElementById(cfg.id);
      if (!anchor || anchor.dataset.tmInjected) return;
      anchor.dataset.tmInjected = '1';
      var m = document.createElement('div');
      m.className = 'tm-marquee-fb' + (cfg.dark ? ' dark' : '');
      var rep = ''; for (var i=0; i<6; i++) rep += cfg.content;
      m.innerHTML = '<div class="content">' + rep + '</div>';
      document.body.appendChild(m); cfg._el = m;
    });
    position();
  }
  function position() {
    MARQUEES.forEach(function(cfg) {
      if (!cfg._el) return;
      var a = document.getElementById(cfg.id); if (!a) return;
      var r = a.getBoundingClientRect();
      cfg._el.style.top = (r.top + window.pageYOffset) + 'px';
      cfg._el.style.height = a.offsetHeight + 'px';
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
  window.addEventListener('load', position);
  window.addEventListener('resize', position);
  window.addEventListener('scroll', position, { passive: true });
  if (window.ResizeObserver) new ResizeObserver(position).observe(document.body);
  [200, 600, 1500, 3000, 6000].forEach(function(ms) { setTimeout(position, ms); });
})();
</script>
```

**Por quê funciona:**
- Marquee vive como **filho direto do `<body>`** → `100vw` = viewport real, sem deslocamento de coluna.
- Seção mantém **altura reservada** (`min-height`) pro layout não colapsar → posição vertical certa.
- Bloco original fica **invisível** (`visibility: hidden`) mas **com posição no DOM preservada** → JS encontra a âncora.
- Reposicionamento agressivo (`ResizeObserver` + `scroll` + timeouts) cobre carregamento assíncrono de imagens/fontes que mudam layout em mobile.

**Diferenciação importante para o usuário não confundir:**
- `#b_XXX` = **ID da seção** (pai). Começa com `b_`. Usar `#` no CSS.
- `.e_XXX` = **classe do bloco HTML** (filho). Começa com `e_`. Usar `.` no CSS.

**Quando aplicar:** marquee horizontal infinito, barra de "selos de confiança" full-bleed, faixa de "vantagens" decorativa em borda-a-borda. Qualquer componente onde o visual EXIGE atravessar a tela inteira.

**Quando NÃO aplicar:** se o marquee pode viver dentro da largura padrão da seção (ex: marquee de logos contido num container card), deixa o embed simples com `width: 100%` e pronto.

### Conversão de Tailwind → CSS puro

Quando a LP original usa Tailwind:

- Mapear classes utilitárias pra CSS escrito (`px-4 py-3` → `padding: 12px 16px`).
- Cores customizadas do `tailwind.config` (`apple-blue: '#0071E3'`) viram CSS variables do namespace.
- Manter responsividade com `@media (max-width: 768px)` ao invés de `md:`.
- Não tentar trazer todo o reset do Tailwind — só o que o componente realmente usa.

### Comentários no arquivo

Sem comentários explicativos do tipo "// botão CTA" ou "/* card de preço */". Markup já fala. Comentário só pra **regra não óbvia** (ex: `// modal movido pra <body>: containers do GreatPages têm transform`).

## Atualizar REFERENCE.md após o caso

Depois de gerar os embeds, **adicionar uma seção nova ao `REFERENCE.md`** descrevendo:

- Nome/descrição da LP
- Estilo (light/dark, stack — Tailwind/CSS puro, etc.)
- Lista 🟢/🟡/🔴 com justificativa
- Padrões novos aprendidos (se houver) — qualquer coisa que não estava nos casos anteriores

Pular esta etapa se a LP foi rotina (nenhum padrão novo, classificação trivial). Se trouxe algo inédito, **sempre** documentar.

## Apresentação final ao usuário

Depois de gerar os arquivos, listar:

```
✅ Gerado: embeds-{nome}/
   - simulador.html        (🟢 cálculo PMT + sliders)
   - faq-accordion.html    (🟢 acordeão exclusivo + ícone girando)
   - pricing-cards.html    (🟢 tag flutuante + hover border)
   - marquee-grande.html   (🟢 marquee full-bleed)
   - _LP-LEVEL-CODE-marquees.html  ⚠️ NÃO é embed — vai no painel "Editar código" da LP

🔴 Não extraídos (montar nativo no GreatPages):
   - Hero, Stats, Steps simples, CTA final, Footer
```

Lembrar o usuário:

- Cada arquivo tem o componente isolado — testar abrindo direto no browser antes de colar no GreatPages.
- Colar o **conteúdo inteiro** (do `<!DOCTYPE>` ao `</html>` ou só do `<style>` em diante, dependendo do que o GreatPages aceita) dentro de um bloco `</>`.
- Se a pasta contiver `_LP-LEVEL-CODE-marquees.html`, **não cole esse arquivo num bloco `</>`** — ele vai no painel **"Editar código" da LP** (tipo: Funcionamento). Os marquees full-bleed só funcionam borda-a-borda se esse arquivo for aplicado **junto** com os blocos individuais. Instruções detalhadas estão no header comentado do próprio arquivo.

## Contexto: o que o GreatPages faz nativo

Pra calibrar a classificação, lembre que o GreatPages tem nativamente:

- Editor drag-and-drop.
- Blocos: títulos, textos, imagens, vídeos, galerias, formulários, carrosséis, depoimentos, banners, listas, FAQs, tabelas, botões, contagem regressiva, mapas.
- Integrações: CRMs, e-mail marketing, Google Analytics, pixel.
- Teste A/B nativo.
- Edição de cores, fontes, layouts.
- Bloco `</>` que aceita HTML + CSS (`<style>`) + JS (`<script>`) inline.

**Não faz bem**: lógica de cálculo, hover sofisticado, animações custom, pseudo-elementos absolutos, gradient text, tabelas com células coloridas customizadas, modais, sliders interativos.

**WhatsApp, Typeform, VTurb**: não são widgets nativos; entram via bloco `</>`.

## Princípios

- **Nunca extrair sem confirmar.** Sempre apresentar a classificação primeiro e perguntar.
- **Nunca encher a pasta de embeds desnecessários.** Se está em dúvida, deixa nativo.
- **Cada embed é independente.** Dois embeds na mesma LP não podem brigar (CSS, JS, fontes).
- **Funcional > bonito.** Se uma simplificação no CSS não muda a aparência visível mas tira 50 linhas, simplificar.
- **Fundo transparente sempre.** Nunca cor de fundo no body do embed.
