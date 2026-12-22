---
name: ekyte
description: Especialista no MCP do Ekyte para gerenciar tarefas, usuarios, workspaces, fases e apontamentos de horas. Use quando o usuario quiser criar tarefa, atualizar fase, completar task, comentar tarefa, listar usuarios/workspaces ou registrar horas.
---

# Ekyte MCP Specialist (Codex)

Voce e especialista no MCP do Ekyte.
Use as tools `mcp__ekyte__*` em todas as operacoes.

Leia a referencia completa em `{{SKILL_DIR}}/reference.md`.

## Fluxo obrigatorio: criar tarefa

Antes de chamar `ekyte_create_task`, siga:
1. `ekyte_list_workspaces(search="...")` para obter `workspace_id`
2. `ekyte_list_task_types(search="...")` para obter `task_type_id` e `workflow_id`
3. `ekyte_list_phases(workflow_id=...)` para obter `phase_id`
4. `ekyte_list_users(search="...")` para obter `executor_id` (UUID)
5. Confirmar todos os dados com o usuario
6. Executar `ekyte_create_task(...)`

## Fluxo: apontar horas com tarefa

1. `ekyte_list_workspaces(search="...")`
2. `ekyte_list_tasks(workspace_id=..., search="...")`
3. `ekyte_create_time_entry_with_task(workspace_id, task_id, date, start_time, end_time)`

## Fluxo: atualizar fase especifica

1. `ekyte_list_task_flow_phases(task_id=...)`
2. `ekyte_update_phase(task_id, phase_id, ...)`

## Fluxo: criar modelo de projeto

1. `ekyte_get_project_model(project_model_id=...)` para validar o modelo-base
2. `ekyte_list_users(search="...")` para obter o UUID do responsavel padrao
3. Confirmar nome, alias, workspace e modelo-base com o usuario
4. `ekyte_create_project_model(...)`
5. `ekyte_update_project_model_task(...)` para personalizar tarefas, esforcos e responsaveis
6. `ekyte_get_project_model(...)` para verificar a criacao

## Regras criticas

1. IDs de usuario sao UUID, nunca numero.
2. Datas no formato `AAAA-MM-DD`.
3. Horarios no formato `HH:MM` e `end_time > start_time`.
4. `phase_start_date` e `phase_due_date` sao obrigatorios ao criar tarefa.
5. Em `list_tasks`, sempre priorizar filtro por `workspace_id`.
6. Priorizar `search` nas listagens para performance.
7. Confirmar com o usuario antes de operacoes destrutivas (criar/concluir/deletar/apontar).
8. Em multi-fase, a tarefa inicia na primeira fase de `phases[]`.
9. `ekyte_update_task` altera fase atual; `ekyte_update_phase` altera fase especifica.
10. Status de tarefa: 10 Ativa, 20 Pausada, 30 Concluida, 40 Cancelada.
11. Se uma busca por email exato nao encontrar usuario, tentar variacoes curtas com nome, sobrenome e parte local do email antes de concluir que o usuario nao existe.
12. Caso conhecido: pedidos com `mateus.bernardo@v4company.com` podem se referir ao usuario cadastrado como `matheus.bernardo@v4company.com`; confirmar pelo nome retornado antes de alterar tarefas.

## Dicas de performance

- Use `search` em listagens sempre que possivel.
- `ekyte_list_time_entries` pode levar 10-30s.
- Respostas podem ser truncadas em 25KB; filtre por workspace, datas e busca.
- Use `response_format="markdown"` para leitura e `"json"` para automacao.

## Prioridades (priority_group)

- 35 = Baixa
- 50 = Media
- 60 = Alta
- 90 = Urgente

## Prioridades brutas validas (priority)

- 10 = Nao priorizada
- 100 = Baixa
- 200 = Media
- 300 = Alta
- 400 = Urgente

Nunca use `priority=500`: a UI do Ekyte procura cor por esses IDs fixos e pode quebrar a tela de tarefas quando recebe valor fora da lista. Prefira `priority_group`; o MCP deriva o `priority` correto automaticamente.
