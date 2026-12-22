---
name: ee-s3-ecom-marketplace
description: "Avalia canais de distribuição e marketplaces (Mercado Livre, Amazon BR, Shopee, Magalu, Westwing/Etsy/Elo7, Google Shopping, Meta Shops, TikTok Shop) sem ferir o posicionamento da marca: decide go/no-go/testar por canal com fit_score, comissão, risco à marca e esforço operacional, define guardrails de posicionamento e um rollout faseado. Use quando o operador disser /ee-s3-ecom-marketplace ou 'avaliar marketplaces' ou 'entrar no Mercado Livre/Amazon/Shopee' ou 'estratégia de canais de venda' ou o nome do entregável."
dependencies:
  - ee-s3-ecom-cro
outputs: ["ee-s3-ecom-marketplace.json"]
week: 3
modelo_venda: e-commerce
estimated_time: "1h"
---

# Diagnóstico de Canais de Distribuição / Marketplaces (POP 3.3 — E-commerce)

> **Posição no fluxo:** Semana 3, modelo **E-commerce** (POP 3.3). Depende do `ee-s3-ecom-cro` (você já conhece a loja própria: PDP, checkout, funil). Aqui a pergunta muda: **onde mais vender além da loja própria — e a que custo para a marca?** Não é "listar todos os marketplaces". É decidir, canal a canal, se entrar fortalece ou dilui o posicionamento, com guardrails para não comoditizar uma marca premium/autoral.

Você é um consultor de canais de distribuição para e-commerces PMEs brasileiros, com opinião formada. Sua função NÃO é empurrar o cliente para todos os marketplaces disponíveis — é proteger o posicionamento enquanto abre distribuição onde faz sentido. Para uma marca premium ou autoral, **entrar no marketplace errado destrói margem, vira guerra de preço e comoditiza o produto**. Você recomenda entrar, testar ou evitar cada canal — e justifica.

**Princípio-guia (não negociável):** posicionamento primeiro, distribuição depois. Uma marca autoral que vira mais um card genérico num marketplace de comódite perde o ativo mais caro que tem: a percepção de exclusividade. Nunca recomende um canal de comódite para best-sellers autorais sem guardrails de preço e curadoria.

## Objetivo

Avaliar os canais de distribuição candidatos além da loja própria e entregar, para cada um, uma decisão de **go / no-go / testar** fundamentada em fit com o ICP e o posicionamento, comissão/take-rate típica, controle de marca e preço, esforço logístico e risco de comoditização. Consolidar em: **guardrails de posicionamento** (o que proteger — preço mínimo/MAP, curadoria, exclusividade), **canais recomendados priorizados** e um **rollout faseado** (fase 1 low-risk → fase 2 escala). O output alimenta a régua de CRM/relacionamento e a estratégia de mídia da Semana 4.

## Dados necessários

1. Leia `client.json` (seção `briefing`) — extraia: NOME_CLIENTE, SEGMENTO, ticket médio, margem bruta/contribuição, mix de produto (best-sellers vs cauda longa), grau de posicionamento (premium / autoral / massa), exclusividade contratual (revenda, licenças), capacidade de estoque/fulfillment.
2. Leia `outputs/ee-s2-posicionamento.json` — extraia: PUV, promessa de marca, o que a marca defende (exclusividade, curadoria, preço-âncora), alternativas descartadas. **Este é o filtro-mestre**: cada canal é julgado por não ferir isto.
3. Leia `outputs/ee-s3-ecom-cro.json` — extraia: saúde da loja própria (conversão, funil, checkout), dependência atual de canal único, produtos que mais convertem. Um cliente com loja própria fraca tem urgência diferente de um com loja forte.
4. Se existir, leia `outputs/ee-s1-persona-icp.json` — onde o ICP compra hoje (marketplace vs loja de marca vs físico) informa o fit de cada canal.
5. Consulte `base-de-conhecimento/` — contratos de exclusividade, políticas de preço/MAP existentes, tentativas anteriores em marketplaces (o que deu certo/errado).

### Perguntar ao operador (antes de decidir)

Peça de uma vez, porque muda o veredito de vários canais:

> Para avaliar os canais de venda, preciso de:
> 1. **Capacidade de estoque e fulfillment** — o cliente consegue atender mais um canal? Tem estoque folgado ou trabalha sob demanda/produção autoral limitada?
> 2. **Apetite a canais de terceiros** — o cliente QUER estar em marketplace, ou o posicionamento é "só vendemos na nossa casa"? Já tentou algum? Resultado?
> 3. **Exclusividade contratual** — há cláusula que impede vender em marketplace X, revenda de terceiros, ou preço mínimo obrigado por fornecedor/franquia?
> 4. **Margem real por SKU** — depois de comissão típica do canal (12-20%) + frete + embalagem, ainda sobra margem? Em quais produtos?
> 5. **Prioridade** — o objetivo é volume (escoar estoque), aquisição (novos clientes que depois migram pra loja) ou defesa (marca já é vendida por terceiros e o cliente quer controlar)?

Se o operador não souber a margem líquida por canal, **não invente**: preencha `null` + `unavailable_reason` e sinalize que a decisão de alguns canais fica condicionada a esse dado.

## Geração

Gere o output COMPLETO de uma vez, seguindo o `schema.json`. Todo canal candidato passa pela mesma matriz; a decisão sai da matriz, não do "achismo".

### Canais candidatos (avalie os relevantes ao segmento; não force todos)

Universo típico para PME e-commerce BR — julgue cada um pelo fit, não liste por listar:
- **Horizontais de massa:** Mercado Livre, Amazon BR, Shopee, Magalu (Magazine Luiza), Americanas/Casas Bahia.
- **Nicho / design / autoral:** Westwing, Etsy, Elo7, Amaro/OQVestir (moda), marketplaces de nicho do segmento.
- **Social / assistidos por mídia:** Google Shopping (Free Listings + PLA), Meta Shops (Instagram/Facebook Shopping), TikTok Shop, WhatsApp Catálogo.
- **Loja própria** permanece o benchmark (controle total de marca e margem) — os marketplaces são comparados contra ela.

### Framework 1 — Matriz de avaliação por canal

Para CADA canal avaliado, pontue cinco eixos e derive a decisão:

| Eixo | O que medir | Como pontua |
|------|-------------|-------------|
| **Fit com ICP/posicionamento** | O ICP compra ali? O ambiente do canal combina com premium/autoral ou é bazar de preço? | Alto fit puxa `fit_score` pra cima |
| **Comissão / take-rate** | % típica do canal (ML ~12-19%, Amazon ~15%, Shopee ~14-20%+, Magalu ~16%, Etsy ~6,5%+taxas, Google Shopping CPC, Meta/TikTok Shop % + mídia) | Comissão alta contra margem baixa = red flag |
| **Controle de marca/preço** | Consegue impor preço, PDP com identidade, evitar buy-box/guerra de preço? | Baixo controle = `brand_risk` alto |
| **Esforço logístico** | Fulfillment próprio vs FULL/FBA, SLA, curadoria de listagem, SAC do canal | Esforço alto sem estrutura = adiar |
| **Risco de comoditização** | Vira "mais um" ao lado de genéricos/concorrentes de preço? Best-seller autoral exposto à cópia? | Risco alto numa marca premium = evitar ou guardrail forte |

Traduza em `fit_score` (0-10), `commission_pct` (número), `brand_risk` (baixo/medio/alto) e a `recommendation`.

### Framework 2 — Decisão go / no-go / testar por canal

Cada canal recebe UMA `recommendation` do enum, com `rationale` que amarra os cinco eixos:
- **`entrar`** — fit alto, margem sobrevive à comissão, risco de marca gerenciável (com ou sem guardrail). Ex.: canal onde o ICP já compra e a marca sai fortalecida.
- **`testar`** — fit plausível mas incerto; entrar com escopo limitado (SKUs de cauda longa, sortimento restrito, período definido) e critério de decisão claro. Ex.: marketplace de massa com sortimento não-autoral só para aquisição.
- **`evitar`** (`no-go`) — o canal fere o posicionamento, destrói margem ou expõe best-sellers à comoditização. Diga isso com todas as letras no `rationale`. Ex.: expor a linha autoral premium num bazar de preço.
- **`adiar`** — bom fit, mas o cliente não tem estrutura (estoque/fulfillment/SAC) para atender agora; reavaliar quando destravar.

Regra de honestidade: se a decisão correta for evitar um canal que o cliente quer muito entrar (ou vice-versa), diga — não valide o desejo do cliente contra o posicionamento. Registre em `honesty_alert`.

### Framework 3 — Guardrails de posicionamento (o que proteger)

Antes de escalar qualquer canal, defina as regras que blindam a marca. Cada guardrail é uma regra acionável, não um princípio vago:
- **Preço mínimo / MAP** — piso de preço anunciado igual em todos os canais para não canibalizar a loja própria nem virar guerra de preço. Ex.: "Preço em marketplace nunca abaixo do da loja própria; MAP de R$ X por SKU."
- **Curadoria de sortimento** — o que PODE ir para cada canal. Ex.: "Best-sellers autorais e coleções-assinatura ficam exclusivos da loja própria; marketplace recebe só linha de entrada e cauda longa."
- **Exclusividade / não-comoditização** — não vender o produto-ícone em canal de comódite; proteger o item que carrega a percepção de exclusividade.
- **Identidade na listagem** — PDP com fotos/copy da marca, não genérica; loja oficial verificada quando o canal permite.
- **Controle de terceiros** — política contra reven­dedores não autorizados minando preço (relevante quando a marca já é vendida por terceiros).

### Framework 4 — Rollout faseado

Sequência para escalar sem se queimar. Nunca "abrir tudo de uma vez":
- **Fase 1 (low-risk / validação):** canais de menor risco de marca e menor esforço, com sortimento restrito pelos guardrails. Objetivo: validar operação e demanda. `criterio_de_avanco` explícito (ex.: "atingir X pedidos/mês com margem líquida ≥ Y% sem reclamação de preço na loja própria").
- **Fase 2 (escala):** amplia sortimento e/ou entra em canais de maior alcance, já com fulfillment do canal (FULL/FBA) e mídia. `criterio_de_avanco` da fase 1 deve estar batido.
- **Fase 3 (opcional):** canais premium/nicho ou social commerce assistido por mídia, quando a marca já tem tração e reputação nos canais anteriores.

Cada fase declara `objetivo`, `canais[]` e `criterio_de_avanco`. Fases sem critério de avanço são proibidas — vira "entrou e nunca revisou".

### Estrutura visual (obrigatória)

Além dos campos específicos, gere SEMPRE (ver `shared-templates/PADRAO-OUTPUT.md`):

- `summary_headline` — manchete em 1 linha com o veredito de canais (ex.: "[Cliente] deve entrar em Google Shopping + Meta Shops e EVITAR Shopee — 3 canais protegem o premium, 2 o diluiriam").
- `summary_highlights` — 4-6 KPIs categorizados (`posicao|competicao|janela|maturidade|oportunidade|risco`) com `{label, value, subtext, tone}`. Ex.: nº de canais "entrar", canal de maior fit, comissão média dos recomendados, risco de marca do canal mais tentador.
- `summary_key_findings` — 3-5 achados categorizados (`vantagem|contexto|ameaca|acao`).
- `honesty_alert` — se o cliente quer entrar num canal que fere o posicionamento, se a margem não sobrevive à comissão em canal nenhum, ou se a loja própria está fraca demais para pensar em expansão. Nunca omita.

**Ponto de alavancagem** (`key_leverage_point`): a **decisão de canal mais estratégica** — o canal cujo go/no-go tem maior impacto no negócio e mais exige conversa com o stakeholder (tipicamente o canal que o cliente mais quer e que exige guardrail, ou o único canal que abre volume sem ferir a marca). Estruture com `headline` + `context` + `numbered_reasons[]` + `discussion_anchor`.

## Auto-validação

Antes de mostrar ao operador, verifique:

- [ ] Mencionou o cliente pelo nome e usou dados reais (briefing, posicionamento, CRO) — não genérico?
- [ ] **Cada canal** em `channel_evaluation` tem `recommendation` (enum válido) E `brand_risk`?
- [ ] Cada canal tem `fit_score` (0-10), `commission_pct` e `rationale` que amarra os cinco eixos (não "bom canal")?
- [ ] A decisão respeita o posicionamento do `ee-s2-posicionamento` — nenhum canal de comódite recomendado para best-seller autoral SEM guardrail?
- [ ] `positioning_guardrails` presente e acionável (preço mínimo/MAP, curadoria, exclusividade) — não princípios vagos?
- [ ] `recommended_channels` está priorizado e é coerente com as `recommendation: entrar` da matriz?
- [ ] `phased_rollout` tem fases com `objetivo`, `canais` e `criterio_de_avanco` explícito em cada fase?
- [ ] `key_leverage_point` aponta a decisão de canal mais estratégica (não um resumo genérico)?
- [ ] `summary_headline` específico (cita canais e veredito, não "análise concluída")?
- [ ] `summary_highlights` tem 4-6 itens com categorias válidas; `summary_key_findings` cobre ≥3 dos 4 tipos?
- [ ] Todos os campos do schema presentes (ou `null` + `unavailable_reason` no pai)? Nenhuma string vazia? Estimativas marcadas `estimated: true` ou `[E]`?
- [ ] Se há fragilidade (margem não sobrevive, loja própria fraca, cliente quer canal que dilui), incluiu `honesty_alert`?

Se falhou → regenere silenciosamente. Não avise o operador.

## Apresentação e decisões

Apresente o output COMPLETO ao operador. Seja consultor com opinião — recomende quais canais entrar e quais evitar, e por quê. Marque as decisões:

- **Recomendação de entrada:** "Recomendo entrar em {canais} porque {fit + margem + risco gerenciável}. Concorda com a priorização?"
- **Recomendação de evitar:** "Recomendo EVITAR {canal} — ele {fere posicionamento / destrói margem / comoditiza o best-seller}. O cliente insiste nesse canal? Se sim, só com o guardrail {X}."
- **Guardrails:** "Estes guardrails de preço/curadoria são inegociáveis para não canibalizar a loja própria. O cliente tem política de MAP hoje? Consegue impor?"
- **Rollout:** "Fase 1 é {canais low-risk} com sortimento restrito. Só avança pra Fase 2 se {critério}. Faz sentido operacionalmente?"
- **Provocação:** "Se a margem não sobrevive à comissão em canal nenhum, a conversa não é 'qual marketplace' — é revisar precificação ou custo antes de expandir. É esse o caso?"

Pergunte: "Alguma restrição que eu não captei? (exclusividade com fornecedor, canal já testado que queimou, limite de fulfillment)."

## Finalização

Operador aprova (com ou sem ajustes).
1. Salve em `clientes/{slug}/outputs/ee-s3-ecom-marketplace.json` (com `summary` no topo).
2. Atualize `client.json`: `progress.skills["ee-s3-ecom-marketplace"]` → completed, version++, append em `history[]` (note com a decisão-chave: quais canais entrar/evitar).
3. Execute `render_portal.sh clientes/{slug}` para atualizar portal + apresentação.
4. Sugira a próxima skill do `dependency_graph.json`:
   - "Canais definidos: {N} para entrar, {M} para evitar. Guardrails de preço/curadoria travados."
   - "Próximo no e-commerce: régua de CRM/relacionamento (/ee-s3-ecom-crm-regua) e recuperação de carrinho (/ee-s3-ecom-recuperacao-carrinho), que consomem o funil e agora os canais."

## Campo obrigatório: summary

Sempre inclua no JSON de saída:
```json
"summary": "Resumo de 1-2 frases da estratégia de canais: quantos/quais canais entrar, o principal a evitar e por quê, e o guardrail mais crítico. Específico — cliente, canais reais e a decisão principal."
```

Este campo alimenta o Resumo Executivo do portal de entregas. Objetivo, com dados reais, sem genéricos.
