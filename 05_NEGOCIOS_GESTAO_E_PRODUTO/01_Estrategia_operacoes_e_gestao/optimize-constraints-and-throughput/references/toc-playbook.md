# Playbook TOC

## Métricas globais

- **Throughput (T):** receita de vendas menos custos totalmente variáveis.
- **Investimento/Inventário (I):** dinheiro preso em itens que o sistema pretende transformar em throughput.
- **Despesa Operacional (OE):** dinheiro gasto para transformar investimento em throughput.

Avaliar mudança por `delta T`, `delta I` e `delta OE`, considerando tempo e risco.

## Cinco passos de focalização

1. Identificar a restrição.
2. Explorar a restrição.
3. Subordinar todo o restante.
4. Elevar a restrição.
5. Voltar ao primeiro passo e evitar inércia.

## Sinais de restrição

- fila persistente antes de um recurso;
- perda de venda ou atraso governado pela mesma etapa;
- alta sensibilidade do throughput à capacidade local;
- política que limita prioridade, lote, aprovação ou disponibilidade;
- mercado insuficiente apesar de capacidade interna.

## Drum-Buffer-Rope

- **Drum:** ritmo definido pela restrição.
- **Buffer:** proteção em tempo, trabalho ou estoque contra variabilidade.
- **Rope:** regra de liberação que impede excesso de WIP.

Gerenciar buffer por zonas e tendência, não apenas por atraso final.

## Varejo e reposição

Proteger disponibilidade no ponto de consumo com reposição frequente baseada em consumo real. Centralizar estoque quando reduzir variabilidade agregada fizer sentido. Monitorar ruptura, excesso, giro, tempo de reposição e penetração no buffer.

## Explorar antes de elevar

- Proteger tempo da restrição.
- Remover trabalho defeituoso antes que chegue nela.
- Priorizar pelo throughput e compromisso do sistema.
- Reduzir setups ou alternância desnecessária.
- Transferir trabalho que não exige a restrição.
- Garantir material, informação e decisão completos.

## Base metodológica

Síntese original de A Meta, Isn't It Obvious?, It's Not Luck, Fábrica de Receita e livros de Critical Chain Project Management.
