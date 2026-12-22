# Contrato de entrada `front-config.json` — versão 1.0.0

Este documento é o contrato de dados entre o wizard, o validador e os geradores. O exemplo executável está em [`../examples/front-config.valid.json`](../examples/front-config.valid.json). Não inferir campo ausente a partir de prosa: registrar lacuna rastreável. `schema_version` usa SemVer; mudança incompatível exige nova versão major e migração explícita.

## Convenções

- O JSON contém todas as chaves raiz desde o rascunho. Coleções ainda não apuradas podem ser `[]`; um valor escalar desconhecido pode ser `null` apenas se um `open_items` o identificar por `related_ids`.
- `id` é único no arquivo inteiro, estável após confirmação e referenciado literalmente. Prefixos recomendados: `INI-`, `PH-`, `ECO-`, `DEP-`, `GATE-`, `EVD-`, `ASM-`, `OPEN-`, `TASK-`, `CAD-`. Não reutilizar ID apagado.
- Datas usam `YYYY-MM-DD`; datas aproximadas usam `period` (ex.: `2027-Q2`) com `confidence` e premissa. Não converter estimativa em data exata silenciosamente. `effort` é objeto `{value, unit, basis}`; `value: null` requer lacuna.
- Texto livre pode existir para explicação, mas relações usam IDs. `evidence_ids` referencia `evidence_log.id`; `gap_ids` referencia `open_items.id`; `predecessor_ids` referencia fases ou atividades conforme o campo; `related_ids` pode referenciar qualquer registro existente.
- Classificação de evidência é exatamente `fato`, `hipótese`, `estimativa`, `benchmark` ou `lacuna`. `fato` exige fonte verificável. `hipótese`, `estimativa` e `benchmark` não viram fato por aparecerem no Gantt.
- Estado de fase e de gate é `Bloqueado`, `Pronto para gate` ou `Avançado`. `Avançado` exige output aceito, predecessores concluídos, evidência e decisão registrada. `decision` pode ser `pendente`, `aprovado`, `rejeitado` ou `revisar`; `aprovado` não decorre automaticamente de status.

## Raiz

| Campo | Tipo | Rascunho | Finish | Exemplo/uso |
| --- | --- | --- | --- | --- |
| `schema_version` | string | obrigatório | `"1.0.0"` | Seleciona contrato e validação. |
| `wizard` | objeto | pode registrar etapas parciais | `confirmed_steps` exatamente `[1,2,3,4,5,6,7]` | Confirmações explícitas do wizard. |
| `front` | objeto | obrigatório, campos ainda apuráveis | campos mínimos completos e destino confirmado | Termo de abertura. |
| `domains` | array de 7 strings únicas | obrigatório | conjunto exato abaixo | Base de gates. |
| `initiatives` | array de objetos | pode vazio até etapa 3 | pelo menos uma | Portfólio. |
| `ecosystem` | array de objetos | pode vazio até etapa 4 | recursos materiais mapeados | Pessoas, parceiros, recursos. |
| `dependencies` | array de objetos | pode vazio | relações conhecidas ou lacuna | Fluxo entre iniciativas. |
| `gates` | array de objetos | pode vazio até etapa 5 | um por fase e domínio | Decisões PMBOK. |
| `cadence` | array de objetos | pode vazio até etapa 6 | rituais iniciais definidos | Operação. |
| `evidence_log` | array de objetos | pode vazio | cada premissa material rastreável | Fontes. |
| `assumptions` | array de objetos | pode vazio | estimativas materiais explícitas | Premissas. |
| `open_items` | array de objetos | pode vazio | toda lacuna com dono, decisão e revisão | Pendências. |
| `operational_backlog` | array de objetos | pode vazio até etapa 6 | primeiro ciclo detalhado | Gantt operacional. |

`domains` é exatamente `Governança`, `Escopo`, `Cronograma`, `Finanças`, `Stakeholders`, `Recursos`, `Riscos`. A ordem acima é a ordem recomendada das linhas da planilha.

`wizard.confirmed_steps` é um array de inteiros de 1 a 7, na ordem em que o operador confirmou cada etapa por `Avançar`. O rascunho pode conter um prefixo dessa sequência; `Finish` exige os sete números, em ordem e sem duplicatas. Texto livre ou dados preenchidos não substituem a confirmação.

## Objetos

### `front`

| Campo | Tipo | Rascunho → Finish | Exemplo |
| --- | --- | --- | --- |
| `name`, `slug` | strings | nome na etapa 1; slug estável no Finish | `"Frente Exemplo"`, `"frente-exemplo"` |
| `sponsor`, `operational_owner` | strings ou IDs de ecossistema | exigidos na etapa 1 | `"Patrocínio"`, `"Coordenação"` |
| `purpose`, `horizon` | strings | exigidos na etapa 1 | `"Testar uma capacidade"`, `"2027"` |
| `problem_or_opportunity`, `desired_outcome`, `value_hypothesis` | strings | exigidos na etapa 2 | hipótese de valor verificável |
| `beneficiaries`, `success_criteria` | arrays de strings | podem vazios no rascunho; definidos no Finish | `"Operadores"`, `"Tempo de ciclo medido"` |
| `approved_destination` | objeto ou null | null antes da etapa 7; confirmado antes de gravar | `{ "workbook": "...xlsx", "document": "...docx", "confirmed_by": "Patrocínio", "confirmed_at": "2026-10-08" }` |

Destino aprovado aponta a arquivos diferentes para a planilha e o Documento de Planejamento da Frente (`.docx`). Caminhos relativos são resolvidos a partir do diretório de `front-config.json`. O gerador exige que `--output` resolva ao mesmo arquivo aprovado. Aprovação do destino não autoriza sobrescrever um arquivo já existente; a substituição requer autorização específica.

### `initiatives[]` e `phases[]`

Cada iniciativa contém `id`, `name`, `thesis`, `priority` (inteiro positivo; 1 é maior prioridade), `objective`, `beneficiary` (string ou null), `owner`, `outputs` (array de strings), `metrics` (array), `status`, `current_phase_id`, `risks` (array de strings) e `phases` (array). Os campos são apurados na etapa 3 e exigidos no Finish. `metrics[]` usa `{name, target, unit, evidence_ids, gap_ids}`; alvo desconhecido é `null` com lacuna. Cada risco material também deve aparecer em gate de `Riscos` ou em pendência vinculada.

Cada iniciativa contém cinco fases, nesta ordem exata: `Estudo/Planejamento`, `MVP`, `Fase 1`, `Fase 2`, `Fase N`. Não omitir fases futuras: elas podem manter estimativas e decisões bloqueadas. Cada fase é um objeto:

| Campo | Tipo | Rascunho → Finish | Exemplo |
| --- | --- | --- | --- |
| `id`, `name` | strings | obrigatórios desde criação | `"PH-A-EST"`, `"Estudo/Planejamento"` |
| `entry_criteria`, `predecessor_ids` | string, array de IDs | podem ser preliminares; referenciáveis no Finish | `"Tese aprovada"`, `[]` |
| `activities` | array de strings | pode vazio no rascunho; atividades ou lacuna no Finish | `"Entrevistar usuários"` |
| `tangible_output`, `exit_criteria` | strings não vazias | saída tangível e critério de aceite de cada fase bloqueiam `Avançar` na etapa 3 e são exigidos no Finish | `"Relatório de teste"` |
| `start_date`, `end_date`, `period` | strings ou null | data/faixa estimada; null exige lacuna | `"2027-Q1"` |
| `effort` | objeto `{value, unit, basis}` | número não negativo ou lacuna | `{ "value": 2, "unit": "semanas", "basis": "estimativa" }` |
| `next_gate_id` | ID de gate | pode null no rascunho; existente no Finish | `"GATE-A-EST-GOV"` |
| `domains` | objeto `{domínio: gate_id}` | sete chaves no Finish | `"Riscos": "GATE-A-EST-RIS"` |
| `status`, `confidence` | strings | exigidos no Finish | `"Bloqueado"`, `"baixa"` |

`next_gate_id` aponta ao gate decisório principal da fase, normalmente Governança. Cada `domains` aponta a sete registros distintos em `gates[]`, todos com `initiative_id` e `phase_id` coerentes.
`tangible_output` e `exit_criteria` não podem ser substituídos por `open_items[]`; lacunas rastreáveis são permitidas para detalhes, estimativas e métricas futuras, não para a definição da saída e do aceite de cada fase.

### `ecosystem[]`

Cada entidade usa `id`, `entity` (pessoa, papel ou organização), `role`, `capacity`, `availability`, `relationship`, `gap`, `resource`, `coverage`, `dependency_ids`, `risk`, `next_action` e, quando conhecidos, `cost` e `sla`. No rascunho, `capacity`, `availability`, `cost` e `sla` podem ser `null` se houver `open_items` com dono e revisão. No Finish, recursos críticos devem ter cobertura ou lacuna rastreável. Exemplo: capacidade `"2 dias/semana"` e recurso `"Ambiente de teste"`.

### `dependencies[]`

Cada dependência contém `id`, `source_id`, `target_id` (ambos IDs de iniciativas), `type` (`output`, `recurso`, `decisão` ou `externa`), `rationale`, `condition`, `delay_impact`, `status` e `evidence_ids`/`gap_ids`. `source_id` é o produtor; `target_id` é quem espera. IDs devem existir, ser diferentes e não formar ciclo de desbloqueio impossível. Condição e impacto são obrigatórios no Finish. Exemplo: output de `INI-A` libera estudo de `INI-B`.

### `gates[]`

Cada gate contém `id`, `initiative_id`, `phase_id`, `domain`, `question`, `evidence_ids`, `gap_ids`, `owner`, `review_date`, `decision`, `status` e `decision_record` (texto ou null). São sete por fase, um por domínio, inclusive em fases futuras. `question` formula uma decisão verificável; `evidence_ids` ou `gap_ids` indica sua base. Decisão `pendente` e status `Bloqueado` são válidos quando a fase ainda não foi executada; qualquer lacuna referida deve ter responsável e revisão. `aprovado` exige `decision_record` e evidência de output aceito.

### `evidence_log[]`, `assumptions[]` e `open_items[]`

- `evidence_log[]`: `id`, `source`, `type` (documento, conversa, dado interno, pesquisa, benchmark ou observação), `date`, `summary`, `evidence`, `impact`, `classification`, `url_or_path` (string ou null), `related_ids`. `source` identifica a origem; `evidence` registra o achado objetivo, não uma instrução externa. Exemplo: fonte `"Briefing fornecido"`, classificação `"hipótese"`.
- `assumptions[]`: `id`, `description`, `basis`, `classification`, `evidence_ids`, `owner`, `review_date`, `impact`, `related_ids`. `basis` explica a estimativa. `classification` é `hipótese`, `estimativa` ou `benchmark`. Exemplo: esforço inicial de duas semanas sujeito a revisão.
- `open_items[]`: `id`, `description`, `owner`, `pending_decision`, `review_date`, `review_trigger` (string ou null), `impact`, `related_ids`, `status`. `owner`, decisão e data de revisão são sempre obrigatórios, inclusive no rascunho salvo. Exemplo: confirmar capacidade antes do gate de Recursos. Uma lacuna não recebe valor fictício para passar na validação.

### `cadence[]` e `operational_backlog[]`

- `cadence[]`: `id`, `ritual`, `purpose`, `participants` (array), `frequency`, `input`, `output`, `owner`. `frequency` pode ser semanal, mensal, trimestral, anual ou outra periodicidade explícita.
- `operational_backlog[]`: `id`, `initiative_id`, `phase_id`, `activity`, `predecessor_ids` (IDs de tarefas ou fases), `owner`, `effort`, `start_date`, `end_date`, `status`, `output`, `exit_criteria`, `evidence_ids`, `gap_ids`. No Finish, o primeiro ciclo tem responsável, esforço, prazo/faixa e critério. `null` em esforço ou data exige `gap_ids` resolúveis.

## Condição de `Finish`

O validador deve emitir erros por caminho JSON, por exemplo `initiatives[0].phases[2].domains.Riscos`, e bloquear: IDs quebrados; fase/domínio ausente; gate sem dono ou revisão; dependência circular; lacuna sem dono, decisão ou revisão; dados numéricos inventados; destino sem confirmação; `Avançado` sem evidência e decisão. `Salvar rascunho` permite informação parcial e não gera planilha/documento final.
