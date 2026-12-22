---
name: landing-page-whatsapp
description: 'Faz uma landing page ou site de uma página completo, em HTML/CSS/JS único (sem framework), responsivo, com formulário que abre o WhatsApp e rastreio de UTMs, e coloca no ar na Vercel. Cobre o fluxo inteiro: briefing, coleta (site, logo e cores oficiais, copy), duas direções de referência para aprovar, fotos, código, conferência por print (desktop 1440 e celular 375), deploy e ajustes. Use quando o pedido for "faz uma LP", "faz uma landing page", "site de uma página", "página de vendas", "página de captura", "LP para o cliente X", "refaz essa LP" ou "coloca essa página no ar".'
effort: high
---

# Landing page / site de uma página

Fluxo com **aprovação de quem pediu entre as etapas**. Responda sempre em português.

```
1 Briefing  ->  2 Coleta  ->  3 Direção (2 opções)  ->  4 Fotos  ->  5 Código  ->  6 Conferência  ->  7 Deploy  ->  8 Ajustes
              (site, logo,    PARAR: o usuário escolhe   PARAR: aprova              por print           (Vercel,        (rodadas)
               cores, copy)                               as fotos                   1440 e 375          noindex)
```

Antes de cada etapa, leia a referência dela em `referencias/`. Não pule a aprovação: produzir a página inteira antes de aprovar a direção é a causa nº 1 de retrabalho.

| Etapa | Leia | Resultado | Para e pergunta? |
|---|---|---|---|
| 1. Briefing | `referencias/01-briefing-e-coleta.md` | Resumo de 5 linhas do negócio, da oferta e da ação desejada | Sim: confirmar o resumo |
| 2. Coleta | `referencias/01-briefing-e-coleta.md` | Site e logo oficiais abertos, **hex tirados deles**, copy oficial, fotos disponíveis, lista do que falta | Sim: mostrar paleta e o que falta |
| 3. Direção | `referencias/02-direcao-visual.md` + `referencias/03-copy.md` | **2 direções**, 1 peça de teste (a capa) em cada, com referências do nicho | **Sim: escolher A ou B** |
| 4. Fotos | `referencias/02-direcao-visual.md` | Capa 16:9 + 4:5, fotos das dobras | Sim: aprovar (avisar o que é IA/stock) |
| 5. Código | `referencias/04-estrutura-das-dobras.md` + `referencias/05-codigo-e-deploy.md` | `index.html` único a partir de `modelos/landing-page/index.html` | Não |
| 6. Conferência | `referencias/06-checklist-de-entrega.md` | Prints 1440 e 375 abertos e olhados, checklist ok | Não (mostra o que viu) |
| 7. Deploy | `referencias/05-codigo-e-deploy.md` | Link `https://<nome>-lp.vercel.app`, com noindex | Sim: o usuário aprova no ar |
| 8. Ajustes | `referencias/06-checklist-de-entrega.md` | Nova versão, mesmo link | Até aprovar |

## Regras que não se quebram

**Identidade e conteúdo**
1. **Cores vêm do site e da logo oficiais do cliente.** Abra o site e a logo, tire os hex de lá. Nunca invente paleta pela foto nem "no olho".
2. **Logo oficial, nunca redesenhada.** Se só houver imagem ruim, vetorize fiel (sem trocar letra nem proporção).
3. **Copy oficial primeiro.** Se existir texto aprovado (site, relatório, briefing), puxe e use. Só escreva do zero o que faltar, e marque como proposta.
4. **Nada inventado:** sem depoimento, prêmio, número, prazo, preço ou garantia que o cliente não confirmou. Sem prova real, troque por números da operação ou tire a faixa.
5. **Título curto, com verbo, em linguagem do cliente final, sem sigla técnica.** Confira a quebra de linha no celular (palavra sozinha na linha, destaque estourando a largura).

**Layout**
6. **Grade de 12 colunas, tudo no esquadro.** Nada inclinado "para dar vida".
7. **Nada decorativo que não gere lead.** Cada elemento informa, prova ou leva ao contato. Régua colorida entre dobras, ornamento e ícone solto: fora.
8. **Não reaproveite a diagramação de projeto anterior.** Antes de propor, pesquise referências no nicho (Behance) e escreva o que será aproveitado de cada uma (estrutura, hierarquia, tipo de prova), nunca arte, texto ou foto de terceiros.
9. **Animação diferente de projeto para projeto.** Cada LP tem um movimento que só faz sentido para aquela marca (tirado da logo ou do negócio). Escreva numa linha qual é e por quê, e mostre na aprovação.
10. **Capa:** foto gerada **já em 16:9** com área livre do lado do texto, mais versão **4:5** para o celular via `<picture>`. Nunca foto vertical esticada no desktop. Produto perto e grande.
11. **Grifo** = barra reta na cor da marca, **uma barra por linha**, texto branco centrado na vertical. Sem ponta inclinada, sem escada.
12. **Faixa de selos/provas** logo abaixo do topo: itens juntos numa linha, alinhados à esquerda, separados por traço vertical fino.
13. **CTA grande**, com cor que contrasta com a página, levando ao WhatsApp. O botão "Fale com um especialista" pode ter 2 linhas e seta em bolinha.

**Entrega**
14. **`noindex` enquanto a LP não for aprovada.** Tire só no go-live.
15. **Deploy na Vercel por CLI.** Arquivos internos (pendências, números a confirmar) nunca vão ao ar.
16. **Conferência obrigatória por print**: desktop 1440 e celular 375, página inteira, olhados de verdade, antes de entregar (`scripts/print_lp.py`).
17. **Fotos:** quando a foto real for ruim, use IA (Nano Banana / Gemini image ou Magnific). **Avise sempre o que é IA ou stock** para o cliente trocar depois.
18. **Sem segredos** em arquivo, mensagem ou commit (chaves, tokens, senhas).

## O que tem aqui

```
SKILL.md                         este arquivo
referencias/                     passo a passo de cada etapa (ler antes de fazer)
modelos/landing-page/index.html  modelo base: 12 colunas, variáveis de cor, capa <picture>, selos, CTA WhatsApp, UTMs, noindex
scripts/print_lp.py              print de página inteira em 1440 e 375 (Playwright)
```

O modelo é ponto de partida para **estrutura e código**. O visual, a copy e a animação são de cada marca: não entregue o modelo com cara de modelo.

## Ao terminar

Devolva: o link no ar, os dois prints (desktop e celular) que você conferiu, a lista **"a confirmar com o cliente"** (número do WhatsApp, endereço, horário, domínio próprio, fotos reais, códigos de Ads/Pixel) e o que é IA ou stock.
