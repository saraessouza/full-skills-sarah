<div align="center">

# Landing Page, uma skill para o Claude Code

**Peça "faz uma LP para..." e receba uma landing page completa, no ar, com formulário que abre o WhatsApp.**

HTML único · sem framework · 12 colunas · responsivo · UTMs · noindex até aprovar · deploy na Vercel

</div>

---

## O que é

Uma [skill](https://docs.claude.com/en/docs/claude-code/skills) do Claude Code que conduz o trabalho de ponta a ponta, parando para você aprovar entre as etapas:

```
Briefing → Coleta → Direção (2 opções) → Fotos → Código → Conferência por print → Deploy → Ajustes
```

Ela guarda o que costuma dar errado em LP (cor inventada, título comprido, capa com foto esticada, animação copiada do projeto anterior, dobra invisível no celular) como **regras**, para você não repetir o erro.

## Instalar

```bash
git clone <url-deste-repositorio> ~/.claude/skills/landing-page
```

Ou baixe e **copie a pasta inteira para `~/.claude/skills/landing-page`** (o arquivo `SKILL.md` tem que ficar na raiz dela). Abra uma sessão nova do Claude Code: a skill aparece como `landing-page`.

Para os prints de conferência (opcional, mas recomendado):

```bash
pip install playwright && playwright install chromium
```

Para publicar: [Vercel CLI](https://vercel.com/docs/cli) (`npm i -g vercel` e `vercel login`).

## Como pedir

> "Faz uma LP para a **Padaria Alvorada**, em Recife. O site é alvorada.com.br e a logo está nesta pasta."

> "Faz uma landing page de captura para o meu curso de [tema]. O botão leva ao WhatsApp."

> "Refaz essa LP: [link]. Está com cara de modelo."

O que ajuda: o **site e a logo oficiais** do cliente (as cores saem de lá), a **copy oficial** se existir, fotos reais, o número de WhatsApp e uma referência que ele admira.

## O que ela entrega

- `index.html` único (CSS e JS inline), em grade de **12 colunas**, responsivo, com o visual **da marca** (não do modelo).
- **Capa** com foto 16:9 e versão 4:5 para o celular (`<picture>`), título com **grifo**, faixa de **selos**, CTA grande para o WhatsApp.
- **Formulário que abre o WhatsApp** com a mensagem pronta, **UTMs** guardadas por 30 dias e eventos de conversão (`generate_lead`, `whatsapp_click`, `cta_click`).
- Link na Vercel (`https://<nome>-lp.vercel.app`) com `noindex` até a aprovação.
- **Prints** desktop 1440 e celular 375, conferidos.
- Lista **"a confirmar com o cliente"** e aviso do que é foto de IA ou stock.

## Regras principais

| | |
|---|---|
| **Cores** | Vêm do site e da logo oficiais do cliente. Nunca da foto, nunca "no olho". |
| **Copy** | Puxa a copy oficial antes de escrever. Título curto, com verbo, em linguagem do cliente final, sem sigla. Confere a quebra de linha no celular. |
| **Layout** | 12 colunas, tudo no esquadro. Nada decorativo que não gere lead. |
| **Originalidade** | Pesquisa referência (Behance, no nicho) antes. Não reusa a diagramação nem a animação de outro projeto. |
| **Capa** | Foto gerada já em 16:9, com área livre do lado do texto, mais 4:5 para o celular. Produto perto e grande. |
| **Grifo** | Barra reta na cor da marca, uma por linha, texto branco centrado. Sem ponta inclinada. |
| **Selos** | Logo abaixo do topo, juntos, à esquerda, separados por traço vertical fino. |
| **CTA** | Grande, cor que contrasta com a página, leva ao WhatsApp. |
| **Entrega** | `noindex` até aprovar, deploy por CLI, conferência por print antes de entregar. |
| **Fotos** | IA (Nano Banana / Gemini image ou Magnific) quando a real for ruim, sempre avisando. |

## Estrutura da pasta

```
landing-page/
├── SKILL.md                         fluxo e regras (é o que o Claude lê primeiro)
├── referencias/
│   ├── 01-briefing-e-coleta.md      perguntas, site, logo, hex, copy oficial, fotos
│   ├── 02-direcao-visual.md         referências, 2 direções, capa, grifo, selos, CTA, fotos
│   ├── 03-copy.md                   título, quebra no celular, provas, objeções
│   ├── 04-estrutura-das-dobras.md   ordem das dobras
│   ├── 05-codigo-e-deploy.md        código, UTMs, ?estatico, Vercel
│   └── 06-checklist-de-entrega.md   conferência por print e entrega
├── modelos/landing-page/index.html  modelo base (placeholders)
├── scripts/print_lp.py              print de página inteira em 1440 e 375
└── assets/resultados/               prints da galeria abaixo
```

## Conferir uma LP

```bash
python3 scripts/print_lp.py https://minha-lp.vercel.app --saida prints --nome minha-lp
# gera prints/minha-lp-desktop.png (1440) e prints/minha-lp-celular.png (375)
# avisa se o celular tem rolagem lateral
```
Opções: `--so desktop|celular`, `--estatico` (acrescenta `?estatico`), `--primeira-tela`.

---

## Galeria: resultados reais

LPs feitas com este fluxo (clique no print para ver a página inteira). Primeira dobra em desktop e celular.

### Gustare Buffet
**buffet corporativo, Recife** · [gustare-lp.vercel.app](https://gustare-lp.vercel.app)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/gustare-desktop.jpg"><img src="assets/resultados/capas/gustare-desktop.jpg" width="620" alt="Gustare Buffet, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/gustare-celular.jpg"><img src="assets/resultados/capas/gustare-celular.jpg" width="200" alt="Gustare Buffet, celular"></a></td>
</tr></table>

### Tuca Embalagens
**fábrica de sacos, Diadema (SP)** · [tuca-embalagens-lp.vercel.app](https://tuca-embalagens-lp.vercel.app)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/tuca-desktop.jpg"><img src="assets/resultados/capas/tuca-desktop.jpg" width="620" alt="Tuca Embalagens, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/tuca-celular.jpg"><img src="assets/resultados/capas/tuca-celular.jpg" width="200" alt="Tuca Embalagens, celular"></a></td>
</tr></table>

### Agrilab
**laboratório agrícola, Botucatu (SP)** · [agrilab-lp.vercel.app](https://agrilab-lp.vercel.app)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/agrilab-desktop.jpg"><img src="assets/resultados/capas/agrilab-desktop.jpg" width="620" alt="Agrilab, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/agrilab-celular.jpg"><img src="assets/resultados/capas/agrilab-celular.jpg" width="200" alt="Agrilab, celular"></a></td>
</tr></table>

### Top Food
**alimentação corporativa, São Paulo** · [topfood-lp.vercel.app](https://topfood-lp.vercel.app)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/topfood-desktop.jpg"><img src="assets/resultados/capas/topfood-desktop.jpg" width="620" alt="Top Food, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/topfood-celular.jpg"><img src="assets/resultados/capas/topfood-celular.jpg" width="200" alt="Top Food, celular"></a></td>
</tr></table>

### Elo.net
**internet por fibra, Zona da Mata** · [elo-net-lp.vercel.app](https://elo-net-lp.vercel.app)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/elo-net-desktop.jpg"><img src="assets/resultados/capas/elo-net-desktop.jpg" width="620" alt="Elo.net, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/elo-net-celular.jpg"><img src="assets/resultados/capas/elo-net-celular.jpg" width="200" alt="Elo.net, celular"></a></td>
</tr></table>

### Fundiudi
**fundição de tampões, Uberlândia** · [fundiudi-lp.vercel.app](https://fundiudi-lp.vercel.app)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/fundiudi-desktop.jpg"><img src="assets/resultados/capas/fundiudi-desktop.jpg" width="620" alt="Fundiudi, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/fundiudi-celular.jpg"><img src="assets/resultados/capas/fundiudi-celular.jpg" width="200" alt="Fundiudi, celular"></a></td>
</tr></table>

### Sobral Magazine
**loja de moda, Gravatá (PE)** · [sobral-magazine-lp.vercel.app](https://sobral-magazine-lp.vercel.app)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/sobral-desktop.jpg"><img src="assets/resultados/capas/sobral-desktop.jpg" width="620" alt="Sobral Magazine, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/sobral-celular.jpg"><img src="assets/resultados/capas/sobral-celular.jpg" width="200" alt="Sobral Magazine, celular"></a></td>
</tr></table>

### InsidersAI
**comunidade de IA, infoproduto** · [insidersai.com.br](https://insidersai.com.br)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/insidersai-desktop.jpg"><img src="assets/resultados/capas/insidersai-desktop.jpg" width="620" alt="InsidersAI, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/insidersai-celular.jpg"><img src="assets/resultados/capas/insidersai-celular.jpg" width="200" alt="InsidersAI, celular"></a></td>
</tr></table>

### Fanloop
**SaaS de social selling** · [fanloop.com.br](https://fanloop.com.br)

<table><tr>
<td valign="top"><a href="assets/resultados/inteiro/fanloop-desktop.jpg"><img src="assets/resultados/capas/fanloop-desktop.jpg" width="620" alt="Fanloop, desktop"></a></td>
<td valign="top"><a href="assets/resultados/inteiro/fanloop-celular.jpg"><img src="assets/resultados/capas/fanloop-celular.jpg" width="200" alt="Fanloop, celular"></a></td>
</tr></table>


> Os prints foram tirados em 16/11/2026 com `scripts/print_lp.py`. Cada página tem a identidade do próprio cliente: o que se repete é o processo e as regras, não o visual.

## Licença

Escolha a licença antes de publicar (por exemplo MIT).
