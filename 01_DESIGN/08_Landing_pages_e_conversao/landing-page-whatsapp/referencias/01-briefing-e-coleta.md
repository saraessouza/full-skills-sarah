# 01 · Briefing e coleta

Objetivo: em 10 minutos, saber o que a página precisa fazer, para quem, e ter em mãos tudo que é **do cliente** (site, logo, cores, texto, fotos) antes de desenhar qualquer coisa. Sem isso, o design vira chute.

## 1. Briefing (pergunte o que não souber; não invente)

| Pergunta | Por que importa |
|---|---|
| O que a empresa vende e onde atende? | Vira título, subtítulo e a região na capa |
| Quem compra (1 ou 2 perfis) e o que trava a compra? | Define as dobras e as objeções |
| Qual é **a ação** que gera lead? (WhatsApp, formulário, ligação, visita) | É o único CTA da página; todo o resto serve a ele |
| Qual é a oferta de entrada? (orçamento, teste, kit, visita, simulação) | Verbo do botão e da chamada final |
| Quais provas reais existem? (anos, clientes, fábrica, certificação, números) | Faixa de selos e dobra de autoridade; **só o que for confirmado** |
| Tem tráfego pago? Para quais segmentos? | Um card com âncora por segmento (`#segmento-a`) |
| Concorrentes que o cliente cita ou admira | Referência de diferenciação |
| Já existe site, redes, Google Meu Negócio? | Fonte de copy, fotos e cores |

Devolva um **resumo de 5 linhas** (o que é, para quem, ação, oferta, provas) para confirmar.

## 2. Coleta

### 2.1 Site e logo oficiais → cores (regra: nunca inventar paleta)

1. Abra o **site do cliente** (se existir) e a **logo oficial** (arquivo do designer do cliente: SVG, PDF, AI; na falta, o PNG de melhor qualidade).
2. Tire os **hex de lá**:
   - Do site: DevTools → inspecionar o botão/título/fundo → `getComputedStyle`, ou
     `[...document.querySelectorAll('*')].map(e=>getComputedStyle(e).color)` no console e conte os mais frequentes.
   - Da logo: abra o SVG e leia os `fill`, ou, para PNG, extraia as cores dominantes:
     ```python
     from PIL import Image
     im = Image.open("logo.png").convert("RGBA")
     im.thumbnail((200, 200))
     px = [p[:3] for p in im.getdata() if p[3] > 200]
     cores = Image.new("RGB", (len(px), 1)); cores.putdata(px)
     pal = cores.quantize(6).getpalette()[:18]
     print(["#%02X%02X%02X" % tuple(pal[i:i+3]) for i in range(0, 18, 3)])
     ```
3. Monte a paleta de 4 a 6 cores: **marca**, marca escura (hover), **CTA** (ver `02-direcao-visual.md`), texto, fundo, fundo alternado. Mostre os hex e **de onde veio cada um** ("do fill do SVG da logo", "do botão do site").
4. Se a logo for fraca (baixa resolução, fundo branco chapado), vetorize fiel (potrace) ou peça o arquivo. **Nunca redesenhe.**

### 2.2 Copy oficial

Antes de escrever uma linha, procure o texto que já existe: site, relatório de mercado, apresentação, briefing do cliente, posts. **Puxe e use.** Só escreva do zero o que faltar, e entregue como proposta. Detalhes em `03-copy.md`.

### 2.3 Fotos e vídeos

- Liste o que o cliente tem (fachada, produto, equipe, operação, obra entregue). Fotos do Google Meu Negócio e do Instagram do cliente servem.
- Classifique: **boa** (usa), **ruim** (celular tremido, luz estourada, fundo bagunçado → gerar com IA), **falta** (gerar ou pedir).
- Para a capa, você vai **gerar** uma foto 16:9 (ver `02-direcao-visual.md`), mesmo que existam fotos reais: a capa precisa de área livre para o texto.

### 2.4 Referências do nicho

Abra 3 a 5 LPs de concorrentes e 3 a 5 trabalhos do Behance no nicho (ver `02-direcao-visual.md`). Tire print: serve para mostrar ao usuário por que a direção escolhida se diferencia.

## Saída desta etapa (mostrar ao usuário)

- O que é a empresa, em 2 linhas.
- Ação desejada e oferta de entrada.
- **Paleta com a origem de cada hex.**
- Copy oficial encontrada (ou "não há").
- Fotos boas, ruins e que faltam.
- Números que vão aparecer e a fonte de cada um.
- Número do WhatsApp e domínio (ou "a confirmar").
