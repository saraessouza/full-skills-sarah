---
name: manage-projects-with-critical-chain
description: Planejar e controlar projetos únicos ou multiprojetos com Critical Chain Project Management, considerando dependências de recursos, incerteza agregada, buffers, foco individual e limite de WIP. Usar quando projetos atrasam, estimativas incham, equipes multitarefam ou muitos projetos disputam os mesmos recursos.
---

# Gerenciar Projetos por Corrente Crítica

Proteger a data do projeto com buffers agregados e execução focada, em vez de segurança escondida em cada tarefa.

## Fluxo

1. Confirmar objetivo, escopo, critérios de sucesso e full kit de início.
2. Construir rede lógica de entregas e dependências.
3. Identificar recursos e adicionar dependências de recurso.
4. Usar durações agressivas, porém possíveis, separando compromisso de estimativa.
5. Nivelar recursos e identificar a corrente crítica.
6. Inserir project buffer, feeding buffers e alertas de recurso.
7. Definir regra de liberação, prioridade e foco sem multitarefa nociva.
8. Acompanhar consumo de buffer versus progresso da corrente crítica.
9. Em multiprojetos, escalonar pela restrição compartilhada e limitar WIP.

Ler [references/ccpm.md](references/ccpm.md) antes de modificar cronogramas ou buffers. Para comparar heurísticas de dimensionamento, executar `scripts/buffer_sizing.py` com um CSV `task,safe,aggressive` e calibrar o resultado com histórico.

## Regras

- Não somar segurança local e buffer agregado sem justificativa.
- Não medir pessoas por cumprimento de estimativas individuais.
- Evitar iniciar tarefas cedo apenas para mostrar ocupação.
- Atualizar tempo restante, não percentual subjetivo concluído.
- Não abrir novos projetos além da capacidade da restrição.
- Escalar ameaça ao buffer cedo; evitar expediting permanente.

## Entrega

Produzir charter, rede de projeto, corrente crítica, buffers, plano de recursos, regra multiprojeto, painel de buffer, cadência de atualização, riscos e política de mudança.
