---
name: set-pricing-strategy
description: Analisar ou definir preço, pacotes e descontos considerando valor percebido, willingness to pay, custos, margem, markup, elasticidade e resposta competitiva. Usar para lançamento, reajuste, mudança de pacote, queda de margem, guerra de preços ou simulação do impacto de preço e volume no lucro.
---

# Definir Estratégia de Pricing

Tratar preço como decisão estratégica ligada a posicionamento, segmentação e economics.

## Fluxo

1. Definir objetivo: lucro, adoção, penetração, posicionamento, utilização ou retenção.
2. Reunir custos variáveis, custos fixos, impostos, volume, descontos, mix, churn e capacidade.
3. Mapear valor percebido, alternativas, segmentos e willingness to pay.
4. Calcular margem, markup, ponto de equilíbrio e cenários de lucro.
5. Estimar elasticidade com dados históricos, experimento ou intervalo de hipóteses.
6. Desenhar métrica de cobrança, níveis, fences, descontos e condições.
7. Simular efeito em receita, margem, aquisição, win rate, velocidade e retenção.
8. Definir rollout, teste, comunicação e guardrails.

Ler [references/pricing.md](references/pricing.md) para fórmulas e decisões. Para cenários com hipótese linear de elasticidade, executar `scripts/pricing_scenarios.py`; declarar que a projeção não substitui experimento ou modelo causal.

## Regras

- Não usar custo como único determinante de preço.
- Não reduzir preço sem diagnosticar valor, risco, segmento e processo de decisão.
- Avaliar margem de contribuição, não apenas receita bruta.
- Evitar desconto sem contrapartida de prazo, volume, escopo, risco ou comportamento.
- Separar elasticidade observada de suposição.
- Considerar canibalização e migração entre pacotes.

## Entrega

Produzir diagnóstico, árvore de drivers, cenários financeiros, recomendação de preço/pacote, regras de desconto, riscos, plano de teste e métricas pós-lançamento.
