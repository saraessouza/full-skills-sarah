---
name: audit-revenue-factory
description: Auditar um sistema de receita ponta a ponta, localizar sua principal restrição e priorizar a próxima intervenção com base em dados. Usar quando houver queda ou estagnação de receita, funil inconsistente, CAC alto, conversão baixa, no-show, churn ou dúvida sobre onde marketing, vendas e retenção estão travando.
---

# Auditar Fábrica de Receita

Tratar aquisição, engajamento, monetização e retenção como um único sistema cujo produto é throughput, não como departamentos independentes.

## Fluxo obrigatório

1. Definir período, moeda, unidade de análise e significado de receita, venda, cliente e throughput.
2. Mapear o fluxo real desde exposição até retenção. Não preencher lacunas com benchmarks sem identificá-los como hipótese.
3. Validar volumes, conversões, tempo de ciclo, capacidade e qualidade dos dados.
4. Classificar sintomas nas oito travas e registrar cada efeito indesejado com evidência.
5. Localizar a restrição que limita o sistema agora. Distinguir causa, sintoma e consequência.
6. Quantificar a oportunidade de elevar essa restrição e verificar impactos a jusante.
7. Recomendar uma intervenção principal, métricas de controle e critérios de saída.

Ler [references/playbook.md](references/playbook.md) para aplicar as travas, fórmulas e scorecard. Quando houver um CSV ordenado com colunas `stage,count`, executar `scripts/funnel_metrics.py` para calcular conversões e perdas sem refazer aritmética manual.

## Regras de decisão

- Priorizar evidência observável sobre opinião.
- Evitar otimizar uma etapa sem capacidade a jusante.
- Não declarar uma trava apenas porque sua taxa é a menor; considerar volume perdido, capacidade, variabilidade e causalidade.
- Manter uma restrição principal por ciclo e registrar restrições secundárias como riscos.
- Separar ausência de dado de desempenho ruim. Ausência de visibilidade é, por si, uma trava.

## Entrega mínima

Produzir:

- planta do fluxo de receita;
- tabela de volumes, taxas, tempos e perdas;
- scorecard das oito travas;
- lista de efeitos indesejados com evidências;
- hipótese da restrição principal e teste de confirmação;
- intervenção recomendada, dono, prazo e métrica;
- limitações dos dados e perguntas ainda abertas.

Encaminhar um diagnóstico formal e completo para `$deliver-dr-x`. Encaminhar a execução recorrente após o diagnóstico para `$run-dr-ote-cycle`.
