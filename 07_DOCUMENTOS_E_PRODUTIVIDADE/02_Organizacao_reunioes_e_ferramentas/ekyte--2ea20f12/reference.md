# Ekyte MCP - Referencia Completa (Codex)

## Tools de leitura (9)

### ekyte_get_project_model
- Retorna os dados completos de um modelo de projeto e suas tarefas.
- Parametro obrigatorio: `project_model_id`

### ekyte_list_workspaces
- Lista workspaces
- Filtros: `search`, `active_only`, `page`, `response_format`
- Retorna: `id`, `name`, `active`

### ekyte_list_users
- Lista usuarios/membros
- Filtros: `search`, `page`, `response_format`
- Retorna: `id` (UUID), `name`, `email`
- Se a busca por email exato nao encontrar resultado, tente buscar por nome, sobrenome e parte local do email. Exemplo observado: `mateus.bernardo@v4company.com` retornou como `matheus.bernardo@v4company.com`.

### ekyte_list_task_types
- Lista tipos de tarefa
- Filtros: `search`, `active_only`, `page`, `response_format`
- Retorna: `id`, `name`, `workflow_id`, `group`

### ekyte_list_phases
- Lista fases de um workflow
- Parametro obrigatorio: `workflow_id`
- Retorna: `id`, `name`, `sequential`, `active`

### ekyte_list_tasks
- Lista tarefas
- Filtros principais: `workspace_id`, `status`, `task_type_id`, `phase_id`, `executor_id`, datas, `search`, `page`
- Retorna: `id`, `title`, `status`, `workspace`, `task_type`, `phase_id`, executor e datas

### ekyte_get_task
- Detalhes completos de uma tarefa
- Parametro obrigatorio: `task_id`

### ekyte_list_task_flow_phases
- Lista fases reais de uma tarefa
- Parametro obrigatorio: `task_id`
- Retorna `phase_id`, executor e datas por fase

### ekyte_list_time_entries
- Lista apontamentos de horas
- Obrigatorio: `workspace_id`, `date_from`, `date_to`
- Opcionais: `user_id`, `task_id`, `page`

## Tools de escrita (10)

### ekyte_create_project_model
- Cria um modelo vazio ou duplica um modelo-base.
- Para duplicar, informe `source_project_model_id`.
- Obrigatorios: `name`, `alias`, `workspace_id`.

### ekyte_update_project_model_task
- Atualiza titulo, descricao, responsavel, esforco e posicionamento de tarefa do modelo.
- Obrigatorios: `project_model_id`, `task_id`, `executor_id`, `title`, `effort_minutes`, `days_to_start`.

### ekyte_create_task
Dois modos:
- Fase unica: `executor_id` + `phase_id`
- Multi-fase: `phases[]` com `phase_id`, `executor_id`, `effort_minutes`, datas

Obrigatorios: `title`, `workspace_id`, `task_type_id`, `phase_start_date`, `phase_due_date`.

### ekyte_update_task
Atualiza campos top-level da tarefa (`title`, `description`, `executor_id`, `phase_id`, datas, `priority_group`, `priority`).
Prefira `priority_group`; o MCP deriva `priority` automaticamente. Valores brutos validos de `priority`: 10=Nao priorizada, 100=Baixa, 200=Media, 300=Alta, 400=Urgente. Nao use `priority=500`.

### ekyte_update_phase
Atualiza fase especifica (`executor_id`, `effort_minutes`, datas).

### ekyte_complete_task
Conclui tarefa (`situation=30`).

### ekyte_add_task_comment
Adiciona comentario na timeline da tarefa.

### ekyte_create_time_entry_with_task
Cria apontamento com tarefa.

### ekyte_create_time_entry_without_task
Cria apontamento sem tarefa.

### ekyte_delete_time_entry
Remove apontamento (soft delete).

## Tipos de ID
- Workspace, Task, Task Type, Phase, Workflow, Time Entry: `number`
- User/Executor: `UUID`

## Validacoes importantes
- `end_time > start_time`
- Datas no formato `AAAA-MM-DD`
- Horarios no formato `HH:MM`
- `executor_id` sempre UUID
- Sempre filtrar listagens por workspace quando possivel

## Erros comuns
- 400: parametros invalidos
- 401: token invalido/expirado
- 404: ID inexistente
- 500: erro temporario do Ekyte
- Timeout: endpoint de horas pode demorar
