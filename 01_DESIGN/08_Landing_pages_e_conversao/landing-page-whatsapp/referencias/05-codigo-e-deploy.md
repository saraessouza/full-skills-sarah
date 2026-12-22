# 05 · Código e deploy

## Código: HTML único, sem framework

Parta de `modelos/landing-page/index.html`: **um arquivo**, CSS e JS inline, sem build. Pastas ao lado: `img/`, `fontes/` (se houver fonte própria), `logo/`.

```
minha-lp/
  index.html
  img/        capa-16x9.jpg  capa-4x5.jpg  og.jpg  favicon.png  ...
  fontes/     (opcional)
  logo/       logo em SVG
  LEIA.txt    pendências e números a confirmar  (NÃO vai ao ar)
```

### O que o modelo já traz

- **Variáveis CSS de cor** (`--marca`, `--cta`...) no `:root`: troque pelos hex do site/logo do cliente.
- **Grade de 12 colunas** (`.g`, `.c-N`, `.de-N`), responsiva (1 coluna no celular).
- **Capa com `<picture>`** (16:9 desktop, 4:5 celular) e texto nas 6 colunas da esquerda.
- **Grifo**, **faixa de selos**, **CTA** (simples e "duas linhas com seta em bolinha"), **cards com âncora**, **passos**, **números**, **objeções**, **formulário → WhatsApp**, **barra fixa no celular**.
- **`<meta name="robots" content="noindex">`**.
- **UTMs e eventos** (ver abaixo), **Open Graph**, favicon.

### Revelação pela rolagem: reforço obrigatório

O `IntersectionObserver` sozinho às vezes não dispara (aba em segundo plano, rolagem por âncora, navegador embutido). Sem reforço, a dobra fica invisível. O modelo usa os três:
1. `IntersectionObserver` com `threshold:.12` adicionando `.vis`.
2. No `scroll` (passivo), revela todo `[data-r]` cujo topo esteja acima de 92% da altura da tela.
3. Um `setTimeout` de ~1,2 s que revela o que já está na tela; sem `IntersectionObserver` no navegador, tira a classe que esconde tudo.

Respeite `prefers-reduced-motion` (tudo visível, sem animação).

### Modo `?estatico` (para tirar print)

O print sai com dobras vazias se as animações não terminaram. O modelo reconhece `?estatico` e desliga animações e transições, deixando tudo visível:
```js
if(/estatico/.test(location.search))document.documentElement.classList.add('estatico');
```
```css
.estatico *{animation:none!important;transition:none!important}
.estatico [data-r]{opacity:1!important;transform:none!important;clip-path:none!important}
```
Se criar um movimento próprio, **acrescente o estado final dele** ao bloco `.estatico` (ex.: `.estatico .sulco path{stroke-dashoffset:0!important}`). Na Vercel o parâmetro é inofensivo.

### UTMs e rastreio (obrigatório)

O formulário sempre leva a origem do anúncio:
1. Na entrada, captura `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `gclid`, `fbclid`, `wbraid`, `gbraid`.
2. Guarda no `localStorage` por **30 dias, mantendo a primeira origem**.
3. Campos `<input type="hidden" name="...">` no formulário, mais `landing_page` e `referrer`.
4. Eventos `generate_lead`, `whatsapp_click` e `cta_click` vão para `dataLayer` (e `gtag`/`fbq` se existirem) com todas as UTMs.
5. A mensagem do WhatsApp termina com `(ref: source/campaign)`.
6. **Teste** com uma URL cheia de UTMs: confira campos, `dataLayer` e mensagem; depois recarregue sem UTM e veja que a origem original continua.

### Detalhes que importam

- Ícone do WhatsApp **branco** no botão.
- Número do WhatsApp numa constante só (`NUM`), com DDI+DDD, só dígitos.
- `scroll-padding-top` e `scroll-margin-top` para a âncora não ficar atrás do topo fixo.
- Imagens com `width`/`height` (evita salto de layout), `loading="lazy"` abaixo da primeira dobra, a capa com `fetchpriority="high"`.
- Fonte própria: `@font-face` com `font-display:swap`; sem fonte própria, pilha de sistema.
- Sem `overflow-x`: confira `document.documentElement.scrollWidth === 375` no celular.

## Pendências: LEIA.txt

Escreva um `LEIA.txt` ao lado do `index.html` com o que falta confirmar com o cliente: número do WhatsApp, horário, endereço, domínio próprio, fotos reais (o que é IA/stock), números de prova, códigos de Ads/Pixel. **Ele não vai ao ar** (ver `.vercelignore`).

## Deploy na Vercel (CLI)

```bash
cd <pasta-da-lp>
printf 'LEIA.txt\n' > .vercelignore
vercel deploy --prod --yes --name <nome-do-cliente>-lp
```
- O `.vercelignore` impede que o `LEIA.txt` vá ao ar. Depois do deploy, confira que `https://<nome>-lp.vercel.app/LEIA.txt` dá **404**.
- O endereço fica `https://<nome>-lp.vercel.app`. Logo após o deploy pode dar 404 por alguns segundos.
- **`noindex` até aprovar.** No go-live, apague a meta `robots` (ou troque por `index,follow`) e publique de novo.
- Domínio próprio: `vercel domains add` / configuração de DNS no painel da Vercel; só com autorização do usuário.
- Cada ajuste = novo `vercel deploy --prod`; o link não muda.
- Sem `vercel` instalado: `npm i -g vercel` e `vercel login` (o login é do usuário).
