# Ekyte MCP - Referencia Completa (Codex)

## Tools de leitura (8)

### ekyte_list_workspaces
- Lista workspaces
- Filtros: `search`, `active_only`, `page`, `response_format`
- Retorna: `id`, `name`, `active`

### ekyte_list_users
- Lista usuarios/membros
- Filtros: `search`, `page`, `response_format`
- Retorna: `id` (UUID), `name`, `email`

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

## Tools de escrita (8)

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

## Tools da aba Conhecimento (7)

Na aba Conhecimento, o eKyte organiza o conteúdo em **quadros** (boards) com **colunas** (categories) e **notas** (notes, conteúdo em HTML). Na API, a nota referencia o quadro como `plan`.

### ekyte_list_boards
- Lista quadros. Filtros: `workspace_id`, `search`, `include_templates`.

### ekyte_get_board
- Quadro + colunas + notas (id e título) de cada coluna. Use para descobrir `category_id`.

### ekyte_get_note
- Conteúdo HTML de uma nota (`board_id`, `note_id`).

### ekyte_create_board
- Cria quadro em um workspace (`workspace_id`, `title`, `description_html`). Retorna `board_id`.

### ekyte_create_board_category
- Cria coluna (`board_id`, `title`, `sequential`). Retorna `category_id`.

### ekyte_create_note
- Cria nota (`board_id`, `title`, `content_html`, `category_id` opcional). Retorna `note_id`.

### ekyte_update_note
- Atualiza `title`, `content_html` ou `category_id` de uma nota (JSON Patch).

Endpoints: `GET/POST boards`, `GET boards/{id}/categories`, `POST boards/{id}/categories`, `GET notes?boardId=`, `GET/POST boards/{id}/notes`, `PATCH boards/{id}/notes/{noteId}`.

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
