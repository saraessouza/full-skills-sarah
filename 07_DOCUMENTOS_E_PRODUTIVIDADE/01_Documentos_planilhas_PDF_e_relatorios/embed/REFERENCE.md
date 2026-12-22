# Casos resolvidos — referência de calibração

Banco de LPs que já passaram pela skill, com a classificação 🟢/🟡/🔴 que foi feita e o **raciocínio**. Use como espelho ao classificar uma LP nova: se você está em dúvida sobre um componente, procure aqui o componente análogo.

Quando uma LP nova trouxer um padrão novo (componente que não casa com nenhum caso aqui), **adicionar uma seção nova ao final** após resolver o caso com o usuário.

---

## Caso 1 — LP Soma (crédito com garantia de veículo)

**Arquivo original**: `lp-soma-v1.html`
**Estilo**: clean corporativo, light mode, azul + ciano, CSS puro (sem Tailwind).
**Domínio**: financeiro / lead magnet.

### Classificação

#### 🟢 Extraídos

| Componente | Justificativa |
|---|---|
| **Simulador de crédito** | JS com cálculo PMT, 2 sliders interativos, 4 botões de parcela com estado, animação de número, trava dinâmica de 70% no slider de crédito. Impossível nativo. |
| **Tabela comparativa** | Header com cor por coluna (azul Soma vs preto concorrentes), células com `cyan-light` destacando coluna Soma, ícones ✅/— alinhados. Tabela nativa do GreatPages não pinta célula por coluna assim. |
| **Steps "como funciona"** | Linha gradiente conectando os 4 círculos via `::before` absoluto. Pseudo-elemento decorativo é o detalhe que GreatPages não reproduz. |

#### 🟡 → Extraídos (decisão do usuário)

| Componente | Por que virou 🟢 |
|---|---|
| **Cards de benefícios** | Hover `translateY(-4px)` + sombra customizada. Usuário priorizou hover. |
| **Testimonials** | Avatar gradiente com inicial, estrelas amarelas, layout em 3 colunas. Hover sutil. |

#### 🔴 Mantidos nativos

- Header fixo + logo + CTA
- Hero copy (badge + título + parágrafo + trust row)
- Stats grid (4 números)
- Aplicações/uses (6 cards ícone+texto simples)
- CTA final (gradiente + botão)
- Footer

### Padrões aprendidos com este caso

- **Trava dinâmica entre sliders** (slider B respeita teto baseado em slider A) → sempre 🟢, é lógica de negócio.
- **Modal de Typeform/lead magnet** sempre vai pro `<body>` no init (containers externos com `transform`).
- **CSS variables na LP original em `:root`** → no embed, mover pro escopo do namespace (`.simulator-card`).

---

## Caso 2 — iPhone Experience Day 2026

**Arquivo original**: `novas-lps/lp.html`
**Estilo**: Apple-like, dark mode, glassmorphism, Tailwind CDN + Lucide icons.
**Domínio**: evento / ingressos.

### Classificação

#### 🟢 Extraídos

| Componente | Justificativa |
|---|---|
| **Countdown timer** | JS rodando a cada 1s; layout glassmorphism (`backdrop-filter: blur` + `rgba`); mensagem custom ao zerar. GreatPages tem countdown nativo, mas perde o estilo. |
| **FAQ accordion** | Acordeão **exclusivo** (abre um, fecha os outros), ícone `+` rotaciona pra `×` em azul, transition `max-height` 0.35s. Native FAQ do GreatPages perde o ícone girando + cor azul exclusiva no aberto. |
| **Pricing cards** | Card central com gradiente diagonal + border azul, tag "Mais escolhido" absoluta com `-top-3` em cima do card, ícones Lucide check/x, items "indisponíveis" com `opacity-40`, hover muda border. |
| **Schedule timeline** | `border-left` com bolinha azul `::before` absoluta posicionada em cima da linha. Item destacado tem `border-left-color` azul. Pseudo-elemento absoluto decorativo. |
| **Feature cards (4 experiências)** | Hover lift + border azul. Mantida coerência com a decisão dos benefit-cards da LP Soma. |

#### 🟡 → Extraídos (gradient text)

| Componente | Por que virou 🟢 |
|---|---|
| **Hero title (parte com `gradient-text`)** | `-webkit-background-clip: text` em palavra-chave do título. Usuário definiu: gradient text **sempre** vira embed. Decisão: extrair só o título (embed pequeno) ou a seção hero inteira. |
| **CTA Final title** | Mesmo motivo. |

#### 🔴 Mantidos nativos

- Navbar (efeito blur ao scrollar perde, mas sticky nativo funciona)
- Hero copy sem o título com gradiente
- Stats (3 números com `+` azul — cor configurável no editor)
- Footer
- Sticky CTA mobile (substituir por botão flutuante WhatsApp nativo se fizer sentido)

### Padrões aprendidos com este caso

- **Tailwind CDN na LP original** → no embed, **converter pra CSS puro** (não importar Tailwind no embed). Cores customizadas do `tailwind.config` viram CSS variables no namespace.
- **Lucide icons** → importar `<script src="https://unpkg.com/lucide@latest">` e chamar `lucide.createIcons()` ao final do JS de cada embed que usa.
- **IntersectionObserver global na LP** (`.reveal` em todo lugar) → no embed, observer escopado só ao próprio embed, ou descartar a animação de reveal e deixar só "aparecer".
- **Gradient text é regra dura**: sempre 🟢, mesmo em título isolado.
- **Glassmorphism** (`backdrop-filter: blur` + `rgba`) é regra dura: sempre 🟢.
- **Acordeão exclusivo** (vs. independente) é regra dura: sempre 🟢, porque envolve JS gerenciando estado entre múltiplos itens.

---

## Caso 3 — LP Tropical & Magic (revendedores B2B)

**Arquivo original**: `casos/caso3-tropical-magic-lpRevendedor.html` (incluído nesta skill)
**Estilo**: B2B bebidas, tropical-mas-sério, vermelho marca + cream + gold, Tailwind CDN + fontes locais (JUST Sans + Manrope).
**Domínio**: captação MQL B2B (revendedores de bebidas).

### Classificação

#### 🟢 Extraídos (8 embeds)

| Componente | Justificativa |
|---|---|
| **form-cadastro** | Form 6 etapas com qualificação progressiva, máscaras, gates de desqualificação ("consumo próprio"/"sem estabelecimento" → redirect), validação CNPJ em 2 camadas (dígitos + BrasilAPI), UTM capture, webhook, dataLayer/fbq/gtag, selo flutuante rotacionado. Regra dura 0 (form com tracking V4). |
| **ticker-sticky** | Marquee horizontal animado infinito + sticky top + border gold. |
| **marquee-grande** | Texto display gigante (clamp 24-40px) animado em scroll. Reusável: variante `.mg-dark`. |
| **product-cards** | 4 cards com blob radial colorido por produto + floating animation + hover lift + tag absoluta. Regra dura: tag flutuante + hover sofisticado. |
| **degustacao-bloco** | Bloco gold com 2 stickers rotacionados absolutos flutuantes + selo dashed rotacionado + glassmorphism no mosaico. Regra dura: glassmorphism. |
| **stat-cards-autoridade** | 4 stats com number 72px alternando cores (branco/vermelho/preto) + hover lift. |
| **cta-final-dark** | Background gradient radial duplo + dots animados float + botão amarelo com shine animation via `::before` no hover. Pseudo-elemento + animação custom. |
| **hero-visual** | Banner + overlay gradient + 2 blobs blur + 4 dots flutuantes + headline com underline SVG decorativa + highlight amarelo translúcido + wave divider. SVG decorativo + composição multi-layer. |

#### 🔴 Mantidos nativos

- Logo + nav top
- Footer (3 colunas + legal)
- Wave dividers SVG entre seções

### Padrões aprendidos com este caso

- **Marquee horizontal animado** (`@keyframes scroll: translateX 0 → -50%` com conteúdo duplicado) é sempre 🟢. **Reusável**: 1 embed com variantes de cor via classe modifier.
- **Marquee full-bleed (borda a borda) no GreatPages** precisa de técnica especial — embed simples fica "ilhado" dentro da coluna. Solução é **injetar via JS no `<body>`** a partir de código LP-level (não do embed). Detalhes completos na seção "Marquee full-bleed (regra fixa)" do SKILL.md. **Tentativas que falham**: (a) `100vw` + `margin: calc(50% - 50vw)` dentro do embed; (b) mesmo CSS no painel LP-level mirando a seção; (c) esconder bloco via toggle "Mostrar mobile/desktop" do GP (perde âncora). **Distinção crítica de seletores GP**: `#b_xxx` = ID da seção (pai/âncora de posição), `.e_xxx` = classe do bloco HTML (filho/conteúdo a esconder). Confundir os dois é o erro mais comum.
- **Blob radial colorido por card** (cada card com div absoluto + `radial-gradient` + blur) é 🟢.
- **Sticker rotacionado flutuante** (`position: absolute` + `transform: rotate` + `animation: float`) é 🟢. Truque: esconder em mobile.
- **Underline SVG sob texto** (SVG inline com path stroke posicionado abaixo de span) é 🟢.
- **Botão com shine animation** (`::before` gradient + `translateX` no hover) é 🟢.
- **Glassmorphism em mosaico** confirmou regra dura iPhone case.
- **Validação CNPJ via BrasilAPI** (CORS aberto, sem proxy) — padrão pra forms B2B BR.
- **Gates de qualificação inline** (resposta decide redirect mid-flow) — disparar `gtag` + webhook ANTES do redirect, com `qualificacao` no payload.

### Convenção de tracking pra form B2B (padrão consolidado)

- **Lead desqualificado**: só GA4 + dataLayer (NÃO Meta — Meta só recebe MQL pra otimização).
- **Lead MQL**: `fbq('track', 'Lead')` + `gtag('event', 'generate_lead')` + `dataLayer.push`.
- Webhook recebe ambos com `qualificacao` no payload.

---

## Decisões transversais (regras consolidadas após os 3 casos)

### Sempre extrair (regras duras)

1. JS com lógica/cálculo (PMT, countdown, sliders interativos)
2. Pseudo-elementos absolutos decorativos (`::before` conectando elementos)
3. Texto com gradiente (`-webkit-background-clip: text`)
4. Tabelas com células coloridas customizadas
5. Modal/overlay (sempre + truque do `<body>`)
6. Animação condicional (accordion `max-height`, ícone que rotaciona)
7. Card com badge/tag flutuante absoluta
8. Acordeão exclusivo
9. Hover sofisticado (`transform`, `box-shadow` custom, mudança de border + bg)
10. Glassmorphism

### Sempre nativo

- Hero estático sem gradient text
- Stats simples
- Cards "ícone + título + texto" sem hover importante
- Navbar
- Footer
- Bullets / FAQ simples
- CTA final básico

### Convenções técnicas (nunca quebrar)

- Body do embed transparente
- CSS escopado em `.{nome}-wrap`
- CSS variables dentro do namespace, nunca em `:root`
- JS em IIFE, IDs/funções prefixadas
- Tailwind original → CSS puro no embed
- Modal sempre movido pro `<body>` no init
- IntersectionObserver escopado ao embed
