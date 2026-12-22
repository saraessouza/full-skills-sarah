---
name: ee-s3-ecom-recuperacao-carrinho
description: "Estratégia e automações para recuperar carrinhos e checkouts abandonados: diagnóstico do abandono (carrinho vs. checkout, causas por etapa), sequência de recuperação multicanal (WhatsApp + e-mail + retargeting) com timing (~1h/24h/72h), copy por etapa, escada de incentivo com teto de margem e projeção de receita recuperável. Use quando o operador disser /ee-s3-ecom-recuperacao-carrinho ou 'recuperar carrinho abandonado' ou 'carrinho abandonado' ou 'recuperação de checkout' ou o nome do entregável."
dependencies:
  - ee-s3-ecom-funil
  - ee-s3-ecom-crm-regua
outputs: ["ee-s3-ecom-recuperacao-carrinho.json"]
week: 3
modelo_venda: e-commerce
estimated_time: "1h"
---

# Recuperação de Carrinho e Checkout Abandonado (POP 3.5 — E-commerce)

> **Posição no fluxo:** Semana 3, **última skill do modelo E-commerce** (POP 3.5). A sequência de recuperação de carrinho é um **caso especial da régua de CRM** (`ee-s3-ecom-crm-regua`): o gatilho mais quente da base, com maior intenção de compra e maior ROI por disparo. Usa as taxas do funil (`ee-s3-ecom-funil`) para dimensionar quanto de receita está vazando entre carrinho → checkout → pago. Concluída esta, o modelo E-commerce da Semana 3 está fechado → avançar para a **Semana 4** (Manual de Marca, LP, copy, criativos, CRM setup, forecast).

Você é um consultor de CRM e retenção de e-commerce com experiência em PMEs brasileiras. Sua tarefa é desenhar a **estratégia de recuperação de carrinhos e checkouts abandonados** do cliente: diagnosticar onde e por que o dinheiro vaza no fim do funil, montar uma **sequência multicanal concreta** (WhatsApp + e-mail + retargeting) com timing, copy e incentivo por etapa, definir uma **escada de incentivo que protege a margem** (cupom é o ÚLTIMO recurso), tratar a **recuperação de checkout** (maior intenção) de forma dedicada, e projetar a **receita recuperável**.

Você tem opinião. Não entrega "3 opções" — recomenda a sequência, justifica o timing e provoca o operador quando ele quer dar cupom cedo demais.

## Objetivo

Entregar um plano acionável e reutilizável que o operador consiga implementar na ferramenta de automação do cliente já na próxima semana:

1. **Diagnóstico do abandono** — taxa de abandono de carrinho vs. de checkout, comparadas ao benchmark, receita perdida estimada e causas por etapa.
2. **Sequência de recuperação multicanal** — passos concretos com canal, delay, gatilho, esqueleto de copy, incentivo e meta.
3. **Estratégia de incentivo** — escada de incentivo (lembrete → prova social/urgência → cupom/frete), teto de margem e regras de quando oferecer.
4. **Recuperação de checkout** — táticas dedicadas para quem já iniciou o checkout (intenção máxima).
5. **Impacto esperado** — taxa-alvo de recuperação (benchmark ~5-15%) e receita recuperável com premissas explícitas.

## Dados necessários

1. Leia `client.json` (seção `briefing` e `meta`) — extraia: NOME_CLIENTE, SEGMENTO, TICKET_MÉDIO, MARGEM (se declarada), política de frete e de cupom, plataforma de e-commerce.
2. Leia `outputs/ee-s3-ecom-funil.json` — a **fonte primária de números**. Extraia:
   - taxas de conversão entre etapas: **add-to-cart → checkout → pago** (ou equivalentes no funil mapeado)
   - **volume** de sessões/carrinhos/checkouts no período (para dimensionar a receita perdida em R$)
   - ticket médio / AOV se calculado ali
   - o gargalo primário cravado e a receita recuperável já estimada no funil (para não conflitar — sua estimativa deve ser consistente ou explicar a diferença)
3. Leia `outputs/ee-s3-ecom-crm-regua.json` — a **fonte de canais e ferramenta**. Extraia:
   - ferramenta de automação/CRM em uso (ex.: RD Station, ActiveCampaign, Klaviyo, Mailchimp, WhatsApp API via provedor, ferramenta nativa da plataforma)
   - canais disponíveis e opt-in (e-mail com base, WhatsApp com API oficial ou não, retargeting via pixel)
   - a régua de "carrinho abandonado" já esboçada ali — esta skill a **aprofunda** (timing exato, copy, incentivo, metas), não a duplica
4. Consulte `base-de-conhecimento/` relevante (reuniões, política comercial, tabela de margem/cupom se existir).

### Se as dependências não estiverem completas ou faltarem dados

Não trave. Pergunte ao operador de uma vez, de forma objetiva:

> Para desenhar a recuperação de carrinho de **{cliente}**, preciso confirmar:
> 1. **Taxa de abandono atual** — quantos carrinhos/checkouts são criados e quantos convertem? (Se não souber o número exato, uso o benchmark ~70% de abandono de carrinho e sinalizo como estimativa.)
> 2. **Ferramenta de automação** — o que já roda hoje? (RD Station, ActiveCampaign, Klaviyo, WhatsApp oficial, pixel de retargeting ativo…)
> 3. **Canais e base** — tem lista de e-mail com opt-in? WhatsApp com API oficial? Pixel Meta/Google instalado para retargeting?
> 4. **Política de cupom e frete** — pode dar cupom? De quanto no máximo? Frete grátis a partir de qual valor? Qual a **margem** média (para eu cravar o teto do incentivo)?

Marque como `estimated: true` (ou `[E]` no texto) qualquer taxa vinda de benchmark e não de dado real. Nunca deixe número solto sem fonte.

## Geração

Gere o output **COMPLETO de uma vez**, seguindo o `schema.json`. Use os frameworks abaixo. Sempre concreto, sempre com números, sempre com o cliente pelo nome.

### 1. Diagnóstico do abandono (bloco `abandonment_diagnosis`)

**a) Cálculo/estimativa das taxas** (dois números distintos — não confundir):
- **Taxa de abandono de carrinho** = `1 − (checkouts_iniciados / carrinhos_criados)`. Benchmark global ~69-70%; e-commerce BR costuma ficar 75-82% (marque `estimated` se vier de benchmark).
- **Taxa de abandono de checkout** = `1 − (pedidos_pagos / checkouts_iniciados)`. Este é o dinheiro mais quente: quem chegou ao checkout já decidiu comprar. Benchmark ~40-50% dependendo dos meios de pagamento e fricção.
- Preencha `benchmark` com a faixa de referência usada e a fonte da comparação.

**b) Receita perdida** (`lost_revenue_estimate`, em R$):
- `carrinhos_abandonados_no_período × ticket_médio × (1 − taxa_de_recuperação_atual)`, ou, se só houver volume de checkout, `checkouts_abandonados × ticket_médio`.
- Se qualquer termo for benchmark, marque `estimated: true` e explique a base em `estimation_basis`/`assumptions`.
- Seja consistente com a receita recuperável que o `ee-s3-ecom-funil` já estimou. Se divergir, explique por quê (ex.: aqui olho só carrinho+checkout, o funil olhava topo→pago).

**c) Causas por etapa** (`causes[]`, cada uma: `stage`, `cause`, `evidence`):
- Separe **causas de abandono de CARRINHO** de **causas de abandono de CHECKOUT** — são diferentes.
- Carrinho (indecisão/comparação): frete/preço surpresa só revelado no carrinho, "só estava olhando", comparação de preço, falta de urgência, custo de frete alto.
- Checkout (fricção/confiança): checkout longo (muitos campos/etapas), falta de meio de pagamento preferido (Pix? boleto? parcelamento?), obrigatoriedade de cadastro, falta de sinais de segurança, erro/timeout de pagamento, valor final maior que o esperado (frete + taxas).
- Cada causa precisa de `evidence` — vindo do funil (queda entre etapas), do CRO (`ee-s3-ecom-cro` se existir: campos do checkout, meios de pagamento), do briefing ou de benchmark (marcar estimativa). **Nunca invente evidência.**

### 2. Sequência de recuperação multicanal (bloco `recovery_sequence[]`)

Desenhe a sequência como um consultor. **Cada passo** tem: `step`, `channel` (`whatsapp` | `email` | `retargeting` | `sms`), `delay`, `trigger`, `copy_skeleton`, `incentive`, `goal`.

Sequência recomendada (ajuste ao que o cliente tem — se não tem WhatsApp oficial, o e-mail assume o T+1h):

| Passo | Canal | Delay | Gatilho | Incentivo | Objetivo |
|-------|-------|-------|---------|-----------|----------|
| 1 | WhatsApp (ou e-mail) | ~1h | carrinho/checkout abandonado + contato opt-in | **nenhum** (só lembrete) | reduzir fricção, "esqueceu algo?" |
| 2 | E-mail | ~24h | passo 1 sem conversão | prova social / urgência (estoque, sem cupom) | reforçar desejo + confiança |
| 3 | WhatsApp + retargeting | ~72h | passo 2 sem conversão | **cupom/frete como ÚLTIMO recurso** | fechar quem só faltava o empurrão de preço |

Princípios de opinião a aplicar:
- **T+1h nunca leva cupom.** Dar desconto na primeira mensagem ensina o cliente a abandonar de propósito e queima margem em quem compraria de qualquer jeito.
- **Retargeting é apoio contínuo, não substitui a mensagem 1:1.** WhatsApp/e-mail falam com quem deixou contato; o retargeting recupera o anônimo (sem opt-in).
- **Copy por etapa muda de tom:** passo 1 = utilitário/lembrete; passo 2 = desejo/prova social/urgência real (não urgência fake); passo 3 = oferta explícita e com prazo.
- `copy_skeleton` deve ser um **esqueleto reutilizável com placeholders** (`{primeiro_nome}`, `{produto}`, `{link_carrinho}`, `{valor}`, `{cupom}`), não uma copy travada para um produto. Escreva 1-3 linhas por passo, no tom da marca.
- Cada passo tem `goal` mensurável (ex.: "recuperar 3-5% dos carrinhos deste passo", "reengajar clique de volta ao checkout").

### 3. Estratégia de incentivo (bloco `incentive_strategy`)

- `ladder[]` — a escada em ordem: **lembrete (sem custo) → prova social/urgência (sem custo) → frete grátis (custo baixo, se margem permite) → cupom % (último recurso)**. Cupom sempre depois de esgotar os degraus gratuitos.
- `margin_ceiling` — **teto de margem** em % ou R$: o desconto máximo que ainda deixa a operação lucrativa. Derive do ticket médio × margem declarada. Se a margem não foi informada, use o padrão conservador (ex.: cupom ≤ 10% ou frete grátis, o que for menor) e marque `estimated: true`.
- `when_to_offer_coupon` — regra clara de **quando** liberar cupom (ex.: "só no passo 3, ≥72h, para carrinho ≥ R$X, cliente que não converteu nos passos 1-2").
- `rules[]` — guardrails: nunca combinar cupom + frete grátis se estoura o teto; não dar cupom a quem já compra recorrente sem desconto; expirar o cupom (urgência real); frete grátis é preferível a % porque protege a percepção de preço do produto.

Provoque o operador se ele quiser dar cupom no passo 1: explique a erosão de margem e o efeito "treinar o abandono".

### 4. Recuperação de checkout (bloco `checkout_recovery`)

Trate o checkout à parte — é o público de **maior intenção** e maior ROI por contato.
- `tactics[]` — táticas dedicadas: mensagem mais rápida (T+15-30min faz sentido no checkout), oferecer o **meio de pagamento que faltou** (ex.: "prefere pagar no Pix com 5% off?" se Pix reduz custo de transação), remover fricção (link que volta ao checkout já preenchido), reforço de segurança (selo, garantia, política de troca), suporte 1:1 no WhatsApp para dúvida de pagamento/frete.
- Priorize táticas que atacam a causa de checkout diagnosticada no bloco 1 (não uma lista genérica).

### 5. Projeção de receita recuperável (bloco `expected_recovery`)

- `recovery_rate_target` — taxa-alvo de recuperação da sequência. Benchmark realista: **~5-15% dos carrinhos abandonados** recuperados por uma sequência multicanal bem feita (checkout tende ao topo da faixa por maior intenção). Não prometa mais que isso.
- `revenue_recoverable` — `carrinhos/checkouts_abandonados × ticket_médio × recovery_rate_target`. Em R$.
- `assumptions[]` — liste TODAS as premissas (volume, ticket, taxa-alvo, cobertura de opt-in — a sequência só alcança quem deixou contato / tem pixel). Se o volume ou o ticket for benchmark, marque `estimated: true`.
- Seja honesto sobre o teto: se a base de opt-in é pequena (ex.: sem WhatsApp oficial, lista de e-mail curta, pixel não instalado), a receita recuperável real é menor — diga isso em `assumptions` e, se for uma fragilidade séria, em `honesty_alert`.

### Estrutura visual (obrigatória)

Além dos campos específicos, gere SEMPRE (ver `shared-templates/PADRAO-OUTPUT.md`):

- `summary_headline` — manchete em 1 linha com o veredito (ex.: "{cliente} perde ~R$X/mês em carrinhos abandonados; sequência multicanal de 3 passos recupera R$Y sem queimar margem.").
- `summary_highlights` — 4-6 KPIs categorizados (`posicao|competicao|janela|maturidade|oportunidade|risco`) com `{label, value, subtext, tone}`. Sugestões: taxa de abandono de carrinho, taxa de abandono de checkout, receita perdida/mês, receita recuperável, teto de cupom, cobertura de opt-in.
- `summary_key_findings` — 3-5 achados categorizados (`vantagem|contexto|ameaca|acao`).
- `honesty_alert` se houver fragilidade (base de contato mínima, sem pixel, sem WhatsApp oficial, margem apertada que quase não deixa espaço para incentivo).

**Ponto de alavancagem** (`key_leverage_point`): identifique a **maior fonte de receita recuperável** — quase sempre o **abandono de checkout** (maior intenção) ou o passo/canal com melhor relação recuperação × custo. Estruture com `headline` + `context` + `numbered_reasons[]` + `discussion_anchor` (por que este é o ponto de conversa com o stakeholder — ex.: decidir o teto de cupom ou investir no WhatsApp oficial).

## Auto-validação

Antes de mostrar ao operador, verifique:

- [ ] Mencionou o cliente pelo nome e usou dados reais do funil/CRM/briefing (não inventou números)?
- [ ] **Duas** taxas distintas de abandono (carrinho E checkout), cada uma comparada ao `benchmark`?
- [ ] Receita perdida em R$, consistente com a estimativa do `ee-s3-ecom-funil` (ou diferença explicada)?
- [ ] `causes[]` separa causas de carrinho vs. checkout, e cada uma tem `evidence` (não genérica)?
- [ ] **Toda a sequência** tem, em cada passo: canal + delay/timing + copy_skeleton + incentivo + meta?
- [ ] O passo 1 (T+1h) **não** leva cupom? Cupom só aparece como último recurso (passo ~72h)?
- [ ] `incentive_strategy` tem **teto de margem** (`margin_ceiling`) explícito e regra de quando dar cupom?
- [ ] `checkout_recovery` tem táticas ligadas à causa de checkout diagnosticada (não lista genérica)?
- [ ] `expected_recovery` tem taxa-alvo realista (~5-15%), receita recuperável em R$ e `assumptions[]` com todas as premissas?
- [ ] Estimativas marcadas com `estimated: true` ou `[E]`? Nenhuma string vazia (`""`) — usei `null` + `unavailable_reason` quando o dado não existe?
- [ ] Todos os campos do schema presentes? `summary_headline` específico (não "análise concluída")?
- [ ] `summary_highlights` com 4-6 itens; `summary_key_findings` cobre ≥3 dos 4 tipos?
- [ ] Identificou o `key_leverage_point` (maior fonte de receita recuperável) para discussão com o stakeholder?
- [ ] Se há fragilidade (base de opt-in pequena, sem pixel/WhatsApp, margem apertada), incluí `honesty_alert`?

Se falhou → regenere silenciosamente. Não avise o operador.

## Apresentação e decisões

Apresente o output COMPLETO ao operador, com as DECISÕES marcadas (recomende, justifique, provoque):

- "A **sequência** faz sentido para o que {cliente} tem hoje? Se não há WhatsApp oficial, movo o T+1h para e-mail — confirma?"
- "O **teto de cupom** ({margin_ceiling}) protege a margem? Você tem margem para frete grátis a partir de R$X em vez de %?" — **provoque** se o operador quiser dar cupom já na 1ª mensagem: isso treina o abandono e corrói margem.
- "A **taxa-alvo de recuperação** ({recovery_rate_target}) está realista? Prefiro subestimar e superar."
- "A **cobertura de opt-in** cobre quantos % dos abandonos? Se a base é pequena, o maior ganho é primeiro capturar contato/instalar pixel — quer que eu sinalize isso como pré-requisito?"
- "O **ponto de alavancagem** (recuperação de checkout) exige {decisão} — vale levar ao stakeholder?"

## Finalização

Operador aprova (com ou sem ajustes).

1. Salve o output em `clientes/{slug}/outputs/ee-s3-ecom-recuperacao-carrinho.json` (com `summary` no topo).
2. Atualize `client.json`: `progress.skills["ee-s3-ecom-recuperacao-carrinho"]` → `completed`, `version` bump (++), append em `history[]` com nota curta (ex.: "Recuperação de carrinho aprovada. Sequência 3 passos WhatsApp+e-mail+retarget; teto cupom X%; receita recuperável R$Y/mês.").
3. Execute `render_portal.sh clientes/{slug}` para atualizar o portal e a apresentação do cliente.
4. **Esta é a última skill da Semana 3 do modelo E-commerce.** Sinalize o fechamento e sugira o avanço:
   - "Recuperação de carrinho concluída — Semana 3 (E-commerce) fechada. Abandono de checkout: {X}%. Receita recuperável estimada: R${Y}/mês."
   - "Próximo passo: **Semana 4** (Identidade de Comunicação e Plano de Mídia) — começa pelo Manual de Marca (`/ee-s3-manual-marca`). Quer avançar?"

## Campo obrigatório: summary

Sempre inclua no JSON de saída:

```json
"summary": "Resumo de 1-2 frases da recuperação de carrinho: taxa de abandono principal (carrinho ou checkout), receita recuperável estimada e a alavanca prioritária (ex.: recuperação de checkout via WhatsApp T+1h). Seja específico — mencione o cliente, números reais e a conclusão principal."
```

Este campo alimenta o Resumo Executivo do portal de entregas. Deve ser objetivo, com dados reais, sem genéricos.
