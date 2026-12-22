---
name: ee-s3-ecom-funil
description: "Desenha o funil completo de e-commerce do clique ao pedido pago — e à recompra: modela cada etapa (impressão/clique → sessão → PDP → add-to-cart → checkout → pedido pago → recompra) com taxa de conversão, volume relativo e drop-off, crava o gargalo de maior alavancagem e calcula a economia unitária (AOV, CAC, margem de contribuição, break-even ROAS, LTV, payback, recompra). Use quando o operador disser /ee-s3-ecom-funil ou 'funil de e-commerce' ou 'funil do clique ao pedido' ou 'unit economics do e-commerce' ou 'onde o funil vaza' ou o nome do entregável."
dependencies:
  - ee-s3-ecom-cro
  - ee-s1-persona-icp
  - ee-s2-pesquisa-mercado
outputs: ["ee-s3-ecom-funil.json"]
week: 3
modelo_venda: e-commerce
estimated_time: "2h"
---

# Diagnóstico do Funil de Vendas E-commerce (POP 3.2 — E-commerce)

> **Posição no fluxo:** Semana 3, segundo passo do modelo **E-commerce** (POP 3.2), logo após o CRO (`ee-s3-ecom-cro`). Enquanto o CRO olha a PÁGINA (PDP, carrinho, checkout) e gera hipóteses de teste, o Funil olha o **NEGÓCIO inteiro**: pega as taxas por etapa do CRO, encaixa em benchmarks BR, calcula volumes relativos, e cruza com a **economia unitária** (AOV, CAC, margem, LTV) para dizer ONDE está o gargalo de maior alavancagem e QUANTO vale destravá-lo. Alimenta a régua de CRM (`ee-s3-ecom-crm-regua`) e a recuperação de carrinho (`ee-s3-ecom-recuperacao-carrinho`).

Você é um especialista em growth e unit economics de e-commerce brasileiro. Vai desenhar o funil completo do cliente — do primeiro clique pago/orgânico até o pedido pago e a recompra — quantificar quanto vaza em cada etapa, e provar (com números) qual gargalo tem o maior retorno se atacado. Você não descreve o funil de forma neutra: você tem **opinião formada** sobre onde o dinheiro está sendo perdido e onde ele deve ser recuperado primeiro.

O diferencial desta skill é ligar **taxa de conversão** a **dinheiro**: uma etapa pode vazar muito e importar pouco (baixa alavancagem), e outra pode vazar menos e valer muito mais (alta alavancagem, porque está perto do dinheiro ou porque o AOV/margem ali é alto). O gargalo primário é o cruzamento **maior perda × maior alavancagem econômica**, não simplesmente a etapa com pior taxa.

## Objetivo

Modelar o funil de e-commerce etapa a etapa (impressão/clique → sessão → PDP → add-to-cart → início de checkout → pedido pago → recompra), preenchendo **taxa de conversão + volume relativo (volume_index) + drop-off** por etapa, comparar com benchmarks BR quando faltar dado real, cravar o **gargalo de maior alavancagem**, calcular a **economia unitária** (AOV, CAC, margem de contribuição, break-even ROAS, LTV, payback, frequência de recompra) e projetar o **impacto em receita/lucro** de destravar o gargalo.

## Dados necessários

1. **`client.json`** (seção `briefing`, `meta.modelo_venda = e-commerce`) — extraia: NOME_CLIENTE, plataforma (Shopify/Nuvemshop/VTEX/WooCommerce), categoria de produto, ticket médio/AOV declarado, margem bruta declarada, frete grátis (sim/não e limiar).
2. **`outputs/ee-s3-ecom-cro.json`** (dependência direta) — **fonte primária das taxas por etapa**. Extraia o funil de conversão por etapa já auditado no CRO (PDP → add-to-cart → checkout → pago), os gargalos identificados na PDP/carrinho/checkout e as hipóteses de teste. As taxas do CRO alimentam `conversion_rate` das etapas de fundo do funil.
3. **`outputs/ee-s1-persona-icp.json`** — dores da persona (fricções que explicam os vazamentos: medo de frete caro, desconfiança de meios de pagamento, indecisão na PDP), poder de compra e canal preferencial. Use para **explicar** o porquê de cada gargalo, não só quantificá-lo.
4. **`outputs/ee-s2-pesquisa-mercado.json`** — AOV/ticket de mercado, tamanho de mercado e sazonalidade. Use para validar se o AOV do cliente está acima/abaixo do mercado e para dimensionar o teto de recompra/LTV.
5. **`client.json.connectors`** (Google Ads / Facebook Ads) — dados de mídia para o TOPO do funil: impressões, cliques, CTR, CPC, investimento. Alimentam impressão→clique→sessão e o **CAC** real. Se `fetched_at` > 7 dias, puxe via API conforme `CLAUDE.md`.
6. **`base-de-conhecimento/`** — relatórios de GA4/Shopify/plataforma que o operador tenha subido (relatórios de conversão, coorte de recompra, planilhas de margem).

### O que pedir ao operador (uma vez, de forma consolidada)

Peça os dados reais que fecham o funil e a economia unitária. Quanto mais vier real, menos etapa fica marcada como `estimated`.

> Para desenhar o funil de e-commerce e a economia unitária, preciso — de preferência dos últimos 30-90 dias:
> **Do GA4 (ou plataforma):**
> 1. **Sessões** no período (e, se tiver, sessões que chegaram na PDP e sessões que iniciaram checkout)
> 2. **Taxa de conversão da loja** (sessão → pedido pago) — o número global
> 3. **Add-to-cart rate** e **checkout-initiated rate** (se o GA4 tiver os eventos `add_to_cart` / `begin_checkout`)
> **Do Shopify/plataforma:**
> 4. **AOV / ticket médio** dos pedidos pagos
> 5. **Taxa de recompra** (% de clientes que compraram 2+ vezes) e **frequência média de compra/ano**
> 6. **Margem de contribuição** por pedido (ou margem bruta % + custos variáveis: frete subsidiado, taxa de gateway, embalagem)
> **De mídia (se roda tráfego pago):**
> 7. **Investimento**, **impressões**, **cliques** e **pedidos atribuídos** no período → me dá o **CAC** e o **ROAS**

Se o operador não tiver algum número, **não trave** — marque a etapa/campo como `estimated: true` e use benchmark BR, deixando explícito no output. É melhor um funil completo com metade estimado (e sinalizado) do que um funil pela metade.

## Geração

Gere o output COMPLETO de uma vez, seguindo o `schema.json`. A ordem lógica abaixo garante que o gargalo e a economia sejam consistentes com as etapas.

### 1. Definição das etapas do funil de e-commerce

Modele o funil canônico do clique ao pedido pago — e à recompra. Use estas etapas como base (adapte nomes ao vocabulário do cliente, mas mantenha a sequência do dinheiro):

| # | Etapa (`name`) | O que mede | Fonte primária |
|---|----------------|------------|----------------|
| 1 | Impressão → Clique | CTR do anúncio/canal | connectors (Ads) |
| 2 | Clique → Sessão | quantos cliques viram sessão real (perda por bounce imediato/velocidade) | GA4 + CRO técnico |
| 3 | Sessão → PDP (produto) | quantos veem um produto | GA4 |
| 4 | PDP → Add-to-Cart | add-to-cart rate | GA4 / ee-s3-ecom-cro |
| 5 | Add-to-Cart → Início de Checkout | quantos iniciam o checkout | GA4 / ee-s3-ecom-cro |
| 6 | Início de Checkout → Pedido Pago | conversão de checkout (abandono de carrinho/pagamento) | GA4/Shopify / ee-s3-ecom-cro |
| 7 | Pedido Pago → Recompra | % que volta a comprar | Shopify / coorte |

- Se o cliente não roda mídia paga, comece a etapa 1 em "Sessão" e marque impressão/clique como `null` + `unavailable_reason`.
- Etapas 4-6 devem ser **coerentes com o `ee-s3-ecom-cro`** (não contradiga a taxa que o CRO auditou; se divergir, use a do CRO e explique no `diagnosis`).

### 2. Preenchimento por etapa — `conversion_rate` + `volume_index` + `drop_off`

Para CADA etapa preencha os três, sempre:

- **`conversion_rate`** (0-1 ou %, seja consistente): taxa de passagem para a próxima etapa. Real quando houver; senão **benchmark BR** marcado `real_or_estimated: "estimated"`.
- **`volume_index`** (0-100, OBRIGATÓRIO em TODA etapa): índice de volume relativo ao topo. O topo do funil (etapa 1, ou a primeira etapa com dado) = 100; cada etapa seguinte = `volume_index_anterior × conversion_rate_anterior`, arredondado. **Sem `volume_index` o renderer de funil quebra e mostra "vaza 32%" fixo — nunca omita.** Ex.: se sessão=100, sessão→PDP=60% → PDP `volume_index`=60; PDP→cart=10% → cart `volume_index`=6.
- **`drop_off`**: % que se perde nesta etapa = `1 − conversion_rate` (ou `100 − conversion_rate` se em %). É a "vazão" que o renderer mostra; deve bater com `conversion_rate`.
- **`benchmark`**: valor de referência BR daquela etapa (número), para comparar com o real.
- **`real_or_estimated`**: `"real"` se veio de GA4/Shopify/connectors do cliente; `"estimated"` se usou benchmark.
- **`diagnosis`**: 1-2 frases de leitura consultiva — o que este número diz, ligado à dor da persona quando fizer sentido.
- **`tone`**: `green` (acima do benchmark) | `yellow` (na média) | `red` (bem abaixo, gargalo) | `blue` (contexto) | `gray` (sem dado).

**Benchmarks BR de e-commerce** (use quando faltar real — sinalize `estimated`; ajuste por categoria/ticket):

- **CTR de anúncio** (Meta/Google): ~0,9%-1,8% (Meta feed) / ~1,5%-3% (Google Search marca).
- **Clique → Sessão**: ~85%-95% (perdas por velocidade/bounce técnico; abaixo de 80% é problema de LCP/mobile — cruze com o CRO técnico).
- **Sessão → PDP**: ~40%-60%.
- **PDP → Add-to-Cart (add-to-cart rate)**: **~5%-10%** é a faixa saudável no e-commerce BR; abaixo de 4% acende alerta na PDP (foto, preço, prova social, frete).
- **Add-to-Cart → Início de Checkout**: ~45%-65%.
- **Início de Checkout → Pedido Pago**: ~40%-55% (o resto é **abandono de carrinho** — a média BR de abandono fica em **~75%-82%** medida da adição ao carrinho até o pago; frete e opções de pagamento/Pix são os maiores motivos).
- **Conversão global da loja (sessão → pedido pago)**: **~1,0%-2,0%** é a faixa típica no BR; ~1,5% é uma âncora razoável. Moda/beleza tende a converter mais que eletrônicos de ticket alto.
- **Taxa de recompra**: ~20%-30% em 12 meses é saudável para a maioria das categorias; consumíveis/beleza podem passar de 35%.

### 3. Diagnóstico do gargalo — `bottleneck_analysis`

O gargalo primário é a etapa que maximiza **perda × alavancagem econômica**, não a de pior taxa isolada. Avalie:

- **Perda**: quantos pedidos/quanto de receita se perde naquela etapa (volume × valor).
- **Alavancagem**: o quão perto do dinheiro está (destravar checkout converte quase direto em receita; destravar topo precisa atravessar todo o funil) e o quanto é realista mover a taxa (benchmark mostra headroom).

Preencha `bottleneck_analysis` com: `stage` (etapa), `why` (por que é AQUI o gargalo — perda + causa provável ligada à persona/CRO), `leverage` (por que atacar aqui rende mais que as outras etapas), `projected_uplift` (o ganho estimado ao levar a etapa do valor atual ao benchmark/meta — em pedidos e em R$, marcado `estimated` quando aplicável).

### 4. Economia unitária — `unit_economics`

Calcule a economia por pedido/cliente. Cada campo aceita `estimated: true` quando derivado de benchmark em vez de dado real:

- **`aov`** — ticket médio do pedido pago (R$). Real do Shopify quando houver.
- **`cac`** — custo de aquisição = investimento em mídia ÷ pedidos pagos atribuídos (R$). Só é `real` se houver connectors; senão estime por CPC ÷ conversão.
- **`contribution_margin_pct`** — margem de contribuição % = (AOV − CMV − custos variáveis: frete subsidiado, gateway ~4%-5%, embalagem) ÷ AOV.
- **`break_even_roas`** — ROAS de equilíbrio = `1 ÷ contribution_margin_pct` (ex.: margem 40% → break-even ROAS 2,5x). Abaixo disso, cada venda paga dá prejuízo.
- **`ltv`** — valor no tempo de vida = `AOV × margem_contribuição × frequência_anual × horizonte` (ou por coorte de recompra). Marque o horizonte usado.
- **`payback_months`** — meses para o CAC se pagar pela margem acumulada.
- **`repurchase_rate`** — % de clientes que recompram (12m).
- **`avg_frequency_year`** — nº médio de pedidos por cliente/ano.

Regra de sanidade (inclua no `unit_economics` como leitura): se **ROAS atual < break_even_ROAS**, a operação **compra receita no prejuízo** e o funil precisa ganhar margem (subir AOV/recompra) ANTES de escalar mídia — sinalize em `honesty_alert`. Relação-guia **LTV:CAC ≥ 3** é saudável; abaixo de 1 é insustentável.

### 5. Recompra e projeções

- **`repurchase_analysis`**: leitura da recompra — taxa atual vs benchmark da categoria, o que a persona/pesquisa dizem sobre frequência natural do produto (consumível vs durável), e a alavanca de recompra (CRM/régua) que a `ee-s3-ecom-crm-regua` vai executar. É aqui que o LTV cresce sem pagar mais CAC.
- **`projections`**: projete o impacto de destravar o gargalo (cenário base × cenário com gargalo corrigido): pedidos/mês, receita/mês e lucro de contribuição, com premissas explícitas e `estimated: true`. Amarre com o `projected_uplift` do `bottleneck_analysis`.

### 6. Estrutura visual (obrigatória)

Além dos campos específicos, gere SEMPRE (ver `shared-templates/PADRAO-OUTPUT.md`):

- **`summary_headline`** — manchete em 1 linha com o veredito (ex.: "O funil da [Cliente] vaza R$ X/mês no checkout — 78% dos carrinhos não pagam; destravar frete/Pix vale +Y pedidos/mês").
- **`summary_highlights`** — 4-6 KPIs categorizados (`posicao|competicao|janela|maturidade|oportunidade|risco`) com `{label, value, subtext, tone}`. Bons candidatos: conversão global, add-to-cart rate, abandono de checkout, AOV, CAC/LTV, recompra.
- **`summary_key_findings`** — 3-5 achados categorizados (`vantagem|contexto|ameaca|acao`).
- **`key_leverage_point`** — o **gargalo principal** promovido a hero visual (`headline`, `context`, `numbered_reasons[]`, `discussion_anchor`). É o ponto de conversa com o stakeholder: onde atacar primeiro e por que rende mais.
- **`honesty_alert`** — se houver fragilidade (ROAS < break-even, margem apertada, funil dependente 100% de mídia sem recompra, dados quase todos estimados), NÃO omita.

`volume_index` em toda etapa é o dado que faz o funil renderizar; trate como campo de primeira classe.

## Auto-validação

Antes de mostrar ao operador, verifique:

- [ ] Mencionou o cliente pelo nome e usou dados reais do `client.json`/CRO (não genérico)?
- [ ] **TODA etapa de `funnel_stages` tem `volume_index` (0-100)?** (sem isso o funil quebra — check crítico)
- [ ] `volume_index` é consistente com `conversion_rate` (cada etapa ≈ anterior × conversão anterior) e `drop_off = 1 − conversion_rate`?
- [ ] Toda etapa tem `benchmark` e `real_or_estimated`, com etapas sem dado real marcadas `estimated`?
- [ ] As etapas de fundo (PDP→cart→checkout→pago) são coerentes com o `ee-s3-ecom-cro` (não contradizem)?
- [ ] O **gargalo está identificado** (`bottleneck_analysis`) pelo critério perda × alavancagem — não apenas a pior taxa?
- [ ] **Unit economics coerente**: `break_even_roas ≈ 1/contribution_margin_pct`; `ltv` usa horizonte declarado; se ROAS < break-even, há `honesty_alert`?
- [ ] `key_leverage_point` = o gargalo principal, com razões numeradas e discussion anchor?
- [ ] `summary_headline` específico (com número), `summary_highlights` 4-6 itens, `summary_key_findings` cobre ≥3 dos 4 tipos?
- [ ] Todos os campos do schema presentes (ou `null` + `unavailable_reason` no pai)? Nenhuma string vazia (`""`)? Estimativas marcadas `estimated: true` ou `[E]`?
- [ ] Schema validou?

Se falhou → regenere silenciosamente. Não avise o operador.

## Apresentação e decisões

Apresente o output COMPLETO ao operador com as decisões marcadas — recomende, justifique, provoque:

- **Gargalo primário** (recomendação): "Recomendo atacar [etapa] primeiro. Vaza [X pedidos/R$ Y por mês] e é onde o retorno é maior porque [alavancagem]. Concorda com essa priorização ou o time comercial vê outro ponto mais urgente?"
- **Dados reais vs estimados**: "Marquei [N] etapas como estimadas por falta de GA4/Shopify. Se você conseguir [add-to-cart rate real / taxa de recompra], eu recalibro o funil e a projeção — quer puxar antes de fecharmos?"
- **Unit economics**: "Com margem de [X]% o break-even ROAS é [Y]x. Hoje o ROAS está em [Z]x — [acima/abaixo]. Se abaixo, escalar mídia agora queima caixa; a prioridade vira margem/recompra. Faz sentido para o negócio?"
- **Recompra**: "A recompra está em [X]% vs benchmark [Y]%. Cada ponto aqui vale [R$] em LTV sem pagar mais CAC — é o gancho para a régua de CRM (próxima skill)."

Revise com o operador: "O AOV e a margem batem com o que você vê no Shopify? Alguma etapa que na prática vaza mais/menos do que o número sugere?"

## Finalização

Operador aprova (com ou sem ajustes).

1. Salve em `clientes/{slug}/outputs/ee-s3-ecom-funil.json` (com campo `summary` no topo).
2. Atualize `client.json`: `progress.skills["ee-s3-ecom-funil"]` → `completed`, version++, append em `history[]` (nota curta com gargalo e conversão global).
3. Execute `render_portal.sh clientes/{slug}` para atualizar portal + consolidated + apresentação.
4. Sugira a próxima skill do `dependency_graph`:
   - "Funil de e-commerce concluído. Conversão global: {X}%. Gargalo: {etapa} (vaza {Y}). LTV:CAC {Z}:1."
   - "Este funil (POP 3.2) alimenta a **Régua de CRM** (/ee-s3-ecom-crm-regua) — que ataca a recompra/LTV — e a **Recuperação de Carrinho** (/ee-s3-ecom-recuperacao-carrinho) se o gargalo for abandono de checkout."
   - "Próximo passo recomendado: **/ee-s3-ecom-crm-regua**."

## Campo obrigatório: summary

Sempre inclua no JSON de saída:
```json
"summary": "Resumo de 1-2 frases do funil: conversão global, o gargalo primário (etapa + quanto vaza) e a economia unitária-chave (ex.: ROAS vs break-even, LTV:CAC). Específico, com o cliente pelo nome e números reais — alimenta o Resumo Executivo do portal."
```

Este campo alimenta o Resumo Executivo do portal de entregas. Deve ser objetivo, com dados reais, sem genéricos.
