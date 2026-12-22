---
name: size-market-tam-sam-som
description: Estimar TAM, SAM e SOM com métodos top-down, bottom-up, comparação e triangulação, deixando premissas e incerteza explícitas. Usar em teses de mercado, entrada ou expansão, business cases, planejamento comercial, investimento e validação de metas de crescimento.
---

# Dimensionar TAM, SAM e SOM

Produzir uma estimativa auditável e útil à decisão, não um número decorativo.

## Fluxo

1. Escrever a pergunta, geografia, período, moeda, unidade e fronteiras do mercado.
2. Definir comprador, usuário, ocasião e oferta incluída.
3. Selecionar pelo menos dois métodos independentes.
4. Construir árvore de drivers e registrar fonte para cada premissa.
5. Calcular TAM e restringir explicitamente para SAM.
6. Estimar SOM por capacidade, canais, concorrência, ramp-up e share plausível.
7. Criar cenários baixo, base e alto.
8. Triangular resultados, investigar divergências e executar sanity checks.
9. Traduzir o tamanho em implicações de receita, capacidade e decisão.

Ler [references/methods.md](references/methods.md) antes de calcular ou citar dados. Para um cálculo bottom-up simples, executar `scripts/market_sizing.py` e preservar seus parâmetros junto à entrega.

## Regras

- Não usar share arbitrário para SOM.
- Não misturar estoque de compradores com fluxo anual de transações.
- Evitar dupla contagem entre segmentos, canais ou geografias.
- Converter moedas, datas, inflação e frequência de forma explícita.
- Apresentar intervalo e sensibilidade quando a incerteza for material.
- Separar fato externo, premissa, cálculo e inferência.

## Entrega

Produzir definição do mercado, árvore de cálculo, tabela de premissas e fontes, TAM/SAM/SOM, cenários, triangulação, sensibilidade, limitações e recomendação decisória.
