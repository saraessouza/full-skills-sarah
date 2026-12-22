# Esquema do backlog e do Ekyte

## Identificadores

- Fase lógica: `R001 | [Restrição]`.
- Tarefa: `E001 | [Verbo + objeto + resultado esperado]`.
- Subtarefa de workflow: `E001-T01`.
- Usar sequência com três dígitos e não reutilizar IDs.

## Campos essenciais

### Restrição

`restriction_id`, `restriction_name`, `restriction_evidence`, `restriction_exit_criterion`.

### Experimento

`experiment_id`, `experiment_name`, `objective`, `user_story`, seis flags INVEST, `causal_hypothesis`, `h0`, `h1`, `falsification_condition`, `channel`.

### Medição

`primary_metric`, `primary_formula`, `secondary_metrics`, `guardrails`, `baseline`, `mde`, `alpha`, `power`, `sample_size`, unidades, janela e método.

### Operação

`dri`, `workflow`, preparação, teste, maturação e leitura. Cada linha do workflow informa profissional, responsável individual, atividade, esforço, dependência, critério de pronto e entregável.

### Priorização e economia

`ice_impact`, `ice_confidence`, `ice_ease`, `ice_score`, `expected_delta_t`, `expected_delta_i`, `expected_delta_oe`.

Usar `ICE = I × C × E`:

- 700–1000: `priority_group=90`;
- 400–699: `priority_group=60`;
- 200–399: `priority_group=50`;
- 1–199: `priority_group=35`.

### Output

`concluido`, `status_automatico`, `resultados`, `aprendizados`, `decisao`, deltas realizados e estágio de estabilidade.

## Status automático

Derivar, sem digitação livre:

1. Cancelado: decisão cancelada.
2. Backlog: sem aprovação/pré-registro ou datas.
3. Preparação: workflow ainda incompleto.
4. Pronto para ativar: preparação concluída, início futuro.
5. Ativo: dentro da janela de teste.
6. Aguardando maturação: teste terminou, resultado ainda amadurece.
7. Aguardando leitura: maturação terminou e não há resultado.
8. Aguardando fechamento: há resultado, mas não há decisão final.
9. Concluído — Validado/Refutado/Inconclusivo: decisão registrada e concluída.

No Ekyte, mapear situações técnicas: 10 ativa, 20 pausada, 30 concluída, 40 cancelada. Guardar o substatus analítico em comentário ou descrição.

## Escrita segura no Ekyte

Antes de criar tarefas:

- listar workspaces;
- listar task types e identificar workflow;
- listar fases válidas;
- listar usuários e resolver UUIDs;
- confirmar com o usuário workspace, tipo, fase, executor, datas e prioridade.

Datas usam `AAAA-MM-DD`. Toda tarefa requer início e fim de fase. Depois de escrever, reler e conferir.

O conector pode não criar novas fases nem expor campos customizados. Nesse caso, usar uma tarefa de controle `R001`, prefixos nos títulos e comentários estruturados para resultados e aprendizados.

## Críticas de qualidade

Rejeitar:

- “melhorar engajamento”, “postar mais”, “otimizar funil” ou equivalente sem mecanismo e magnitude;
- múltiplas mudanças inseparáveis;
- mais de uma restrição ativa;
- vanity metric como resultado final sem nexo econômico demonstrado;
- teste que não altera decisão;
- volume insuficiente, métrica imatura ou instrumentação ausente;
- ICE baseado somente em opinião;
- melhoria local que piora o sistema.
