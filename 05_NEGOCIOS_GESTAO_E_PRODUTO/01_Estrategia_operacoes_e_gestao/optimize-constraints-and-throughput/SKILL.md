---
name: optimize-constraints-and-throughput
description: Melhorar o desempenho global de operações, serviços, varejo ou sistemas de receita aplicando Teoria das Restrições, throughput accounting, Drum-Buffer-Rope e reposição orientada por consumo. Usar quando houver gargalos, atrasos, excesso de estoque, falta de disponibilidade, prioridades conflitantes ou eficiência local sem resultado global.
---

# Otimizar Restrições e Throughput

Focar o sistema na restrição que governa seu desempenho e medir decisões pelo efeito global.

## Fluxo

1. Definir meta, fronteira, throughput, investimento/estoque e despesa operacional.
2. Mapear fluxo, demanda, capacidade, filas, variabilidade e políticas.
3. Identificar a restrição física, de mercado ou de política.
4. Explorar a restrição sem investimento relevante.
5. Subordinar o restante do sistema à decisão anterior.
6. Elevar a restrição quando exploração e subordinação forem insuficientes.
7. Verificar migração da restrição e impedir inércia.
8. Implantar buffer e sinal de reposição adequados ao contexto.

Ler [references/toc-playbook.md](references/toc-playbook.md) para métricas, DBR e varejo.

## Regras

- Não maximizar utilização de recurso não restritivo.
- Considerar uma hora perdida na restrição como perda para o sistema.
- Evitar liberar trabalho sem capacidade protegida.
- Não reduzir estoque indiscriminadamente; proteger disponibilidade e fluxo.
- Separar restrição atual de problema crônico secundário.
- Avaliar decisões incrementais por throughput, investimento e despesa operacional.

## Entrega

Produzir mapa do sistema, restrição e evidências, plano dos cinco passos, política de buffer/liberação, cenário econômico, riscos, métricas e regra para reiniciar o ciclo.
