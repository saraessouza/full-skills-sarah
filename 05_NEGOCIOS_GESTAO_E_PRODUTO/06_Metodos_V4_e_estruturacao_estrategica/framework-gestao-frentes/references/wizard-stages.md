# Etapas do wizard de criação

Estas perguntas são feitas na ordem abaixo. Em cada etapa, consolidar respostas no `front-config.json` conforme [o contrato de entrada](input-schema.md), apresentar o resumo indicado e esperar `Avançar`. O comando só é aceito após confirmação explícita desse resumo e suficiência dos dados. Texto livre, anexos ou respostas de uma etapa futura não são `Avançar`. Os campos essenciais não podem ser substituídos por open_items: ausência de campo listado em “Bloqueia Avançar” mantém a etapa aberta. `open_items[]` só representa incerteza investigável listada em “Lacuna permitida”, sempre com `owner`, `pending_decision`, impacto e `review_date`; não usar pergunta opcional como atalho. `Voltar` retrocede uma etapa, retira sua confirmação e as posteriores e reapresenta o resumo; alteração material também exige rever os valores dependentes.

## 1. Identidade

**Perguntas exatas:** “Qual é o nome desta frente? Quem é o sponsor ou chairman que receberá o planejamento? Quem será o responsável operacional? Qual é o objetivo da frente em uma frase? Qual é o horizonte de planejamento (data ou período)?”

**Campos:** `front.name`, `front.slug` derivado e estável, `front.sponsor`, `front.operational_owner`, `front.purpose`, `front.horizon`.

**Suficiência:** nome distinto, sponsor/chairman, responsável, objetivo compreensível e horizonte explícito; confirme quem tem papel de patrocínio e quem opera. Se o nome mudar, reveja slug, IDs e destinos dependentes.

**Bloqueia Avançar:** falta de `front.name`, `front.sponsor`, `front.operational_owner`, `front.purpose` ou `front.horizon`, ou papéis/objetivo/horizonte ambíguos. Nenhum desses campos essenciais é substituível por `open_items[]`.

**Lacuna permitida:** apenas detalhe investigável adicional, como extensão futura do horizonte ou contato ainda não identificado para um papel já nomeado; registrar `owner` e `review_date` sem apagar os cinco campos acima.

**Resumo para confirmação:** “Identidade — frente: [nome]; sponsor/chairman: [pessoa ou papel]; responsável operacional: [pessoa ou papel]; objetivo: [frase]; horizonte: [período]. Confirma com `Avançar`?”

## 2. Resultado e valor

**Perguntas exatas:** “Qual problema ou oportunidade justifica esta frente e que evidência o sustenta? Qual resultado observável se deseja obter? Como a frente produzirá valor, segundo a hipótese atual? Quem recebe o valor e quem mais é afetado? Por quais critérios e métricas saberemos que houve sucesso?”

**Campos:** `front.problem_or_opportunity`, `front.desired_outcome`, `front.value_hypothesis`, `front.beneficiaries`, `front.success_criteria`; achados em `evidence_log[]`, suposições em `assumptions[]` e métricas ainda sem base em `open_items[]`.

**Suficiência:** problema/oportunidade, resultado e mecanismo de valor distinguíveis; pelo menos um beneficiário/stakeholder e um critério verificável. Valor numérico sem base é estimativa explícita ou lacuna, nunca fato.

**Bloqueia Avançar:** falta de problema/oportunidade, resultado desejado, hipótese de valor, ao menos um beneficiário/stakeholder ou critério de sucesso verificável em `front`.

**Lacuna permitida:** linha de base, meta numérica ou evidência ainda a obter para critério já definido; manter o critério e registrar `owner` e `review_date` no `open_items[]`.

**Resumo para confirmação:** “Resultado e valor — situação: [problema/oportunidade]; resultado: [observável]; hipótese: [mecanismo]; stakeholders: [lista]; sucesso: [critérios e base]. Confirma com `Avançar`?”

## 3. Teses e iniciativas

**Perguntas exatas:** “Quais teses e iniciativas concretas compõem a frente? Qual a prioridade de cada uma, seu objetivo, beneficiário, dono, outputs e métrica de resultado? Para cada iniciativa, o que acontece em Estudo/Planejamento, MVP, Fase 1, Fase 2 e Fase N, com critérios de entrada, atividades, saída tangível e aceite? Quais fases dependem de outras?”

**Campos:** `initiatives[]` com `id`, `name`, `thesis`, `priority`, `objective`, `beneficiary`, `owner`, `outputs`, `metrics`, `risks`, `current_phase_id`, `status` e `phases[]`; cada fase com `id`, `name`, `entry_criteria`, `activities`, `tangible_output`, `exit_criteria`, `predecessor_ids`, `status`, `confidence`. Dados de prazo, esforço e gates podem ser refinados nas etapas 5 e 6 sem dispensar as cinco fases.

**Suficiência:** ao menos uma iniciativa, prioridades sem ambiguidade, donos e outputs definidos; cinco fases na ordem contratual para cada iniciativa, cada uma com saída tangível e critério de aceite descritos. Não marcar fase como avançada apenas por estar planejada.

**Bloqueia Avançar:** nenhuma iniciativa; tese, prioridade, objetivo, dono ou output principal ausente; ausência de qualquer uma das cinco fases ou de sua saída e critério de aceite. A saída e o aceite essenciais devem ser descritos, ainda que a confiança seja baixa.

**Lacuna permitida:** alvo numérico de métrica, atividade futura detalhada ou estimativa de fase ainda incerta; vincular a `open_items[]` com `owner` e `review_date`.

**Resumo para confirmação:** “Teses e iniciativas — [ID, tese, prioridade, dono, output e métrica de cada iniciativa]; fases e critérios de aceite: [síntese por iniciativa]; dependências preliminares: [lista]. Confirma com `Avançar`?”

## 4. Ecossistema

**Perguntas exatas:** “Quem compõe a equipe e que papel cada pessoa ou organização terá? Quais parceiros, ferramentas e recursos serão necessários? Qual é a capacidade e a disponibilidade de cada recurso crítico, incluindo custo ou SLA quando conhecido? Que cobertura falta? De quais entregas, decisões ou recursos externos cada iniciativa depende, e qual o efeito do atraso?”

**Campos:** `ecosystem[]` com `entity`, `role`, `capacity`, `availability`, `relationship`, `resource`, `coverage`, `gap`, `risk`, `next_action`, `cost`, `sla`, `dependency_ids`; `dependencies[]` com produtor `source_id`, consumidor `target_id`, `type`, `rationale`, `condition`, `delay_impact`, `status`, `evidence_ids`/`gap_ids`; `open_items[]` para capacidades ou custos desconhecidos.

**Suficiência:** equipe, parceiros/ferramentas/recursos relevantes e dependências materiais mapeados; capacidade e disponibilidade explícitas ou lacuna com dono e revisão. Dependência identifica quem produz, quem espera e condição de liberação; não criar ciclo de desbloqueio.

**Bloqueia Avançar:** ausência do mapa de equipe, parceiros, ferramentas e recursos relevantes; dependência material sem produtor, consumidor ou condição; falta de resposta explícita de que não há dependências quando for esse o caso. O responsável por cada recurso crítico deve estar identificado.

**Lacuna permitida:** quantidade de capacidade, disponibilidade, custo, SLA ou cobertura ainda incertos para recurso já identificado; abrir `open_items[]` com `owner` e `review_date`.

**Resumo para confirmação:** “Ecossistema — equipe e parceiros: [papéis]; recursos e ferramentas: [lista]; capacidade/disponibilidade: [dados ou lacunas]; dependências e impacto de atraso: [lista]. Confirma com `Avançar`?”

## 5. PMBOK e riscos

**Perguntas exatas:** “Qual escopo entra e fica fora de cada fase? Quem tem alçada para aprovar outputs, orçamento e mudanças? Quais limites financeiros, custos ou premissas devem constar? Quem são os stakeholders e como participam? Quais recursos e riscos materiais exigem decisão? Qual cronograma por data ou faixa é defensável? Para cada fase, qual pergunta decisória, dono, evidência ou lacuna e data de revisão há em Governança, Escopo, Cronograma, Finanças, Stakeholders, Recursos e Riscos?”

**Campos:** `domains` fixos; `gates[]` com sete registros por fase, `question`, `owner`, `review_date`, `decision`, `status`, `decision_record`, `evidence_ids`/`gap_ids`; `phases[].domains`, `phases[].next_gate_id`, `phases[].start_date`, `end_date`, `period`, `effort`, `confidence`; riscos em `initiatives[].risks`, ecossistema, gates e `open_items[]`; premissas em `assumptions[]`.

**Suficiência:** sete domínios cobertos por fase, com gate verificável, dono, revisão e base de evidência ou lacuna; alçadas, finanças, recursos, stakeholders, cronograma e riscos materiais documentados. Fases futuras podem permanecer `Bloqueado` e decisões `pendente`; datas e custos desconhecidos ficam como lacunas, não como números inventados.

**Bloqueia Avançar:** qualquer domínio ou gate de fase ausente, pergunta decisória sem dono ou `review_date`, escopo sem delimitação, alçada sem papel decisor, risco material sem registro ou cronograma sem ao menos ordem/faixa de fases. Gate pendente é válido, gate inexistente não.

**Lacuna permitida:** valor financeiro, duração exata, data precisa ou evidência futura ainda incertos; manter gate e decisão pendente com `open_items[]`, `owner` e `review_date`.

**Resumo para confirmação:** “PMBOK e riscos — escopo e alçadas: [síntese]; finanças, recursos e stakeholders: [síntese]; cronograma: [datas/faixas e confiança]; riscos: [riscos e resposta]; gates por fase/domínio: [decisão, dono e revisão]. Confirma com `Avançar`?”

## 6. Execução inicial

**Perguntas exatas:** “Qual será o primeiro ciclo de trabalho e qual output encerrará esse ciclo? Quais atividades formam o backlog inicial, em que iniciativa e fase, com responsável, esforço e fundamento, início/fim ou faixa, predecessores e critério de aceite? Que cadência de revisão e decisão ocorrerá, com participantes, entrada, saída e dono?”

**Campos:** `operational_backlog[]` com `initiative_id`, `phase_id`, `activity`, `predecessor_ids`, `owner`, `effort`, `start_date`, `end_date`, `output`, `exit_criteria`, `status`, `evidence_ids`, `gap_ids`; `cadence[]` com `ritual`, `purpose`, `participants`, `frequency`, `input`, `output`, `owner`; fases e premissas de prazo/esforço afetadas.

**Suficiência:** primeiro ciclo delimitado, ao menos uma atividade executável ou bloqueada com condição de liberação, responsável, esforço e prazo/faixa defensáveis ou lacuna rastreável, predecessores válidos e cadência com dono. Backlog de execução é planejamento: não iniciar tarefas.

**Bloqueia Avançar:** primeiro ciclo ou seu output indefinido, backlog vazio, atividade sem iniciativa/fase, responsável, output, critério de aceite ou predecessores coerentes; cadência sem ritual, frequência, participantes e dono.

**Lacuna permitida:** esforço quantificado, data precisa ou disponibilidade de executor ainda incertos; manter tarefa, dono e condição de liberação e registrar `open_items[]` com `owner` e `review_date`.

**Resumo para confirmação:** “Execução inicial — primeiro ciclo e output: [síntese]; backlog: [atividade, dono, esforço, prazo, predecessor e aceite]; cadência: [ritual, participantes, frequência e dono]. Confirma com `Avançar`?”

## 7. Revisão final

**Perguntas exatas:** “Esta síntese representa a frente e suas iniciativas? Quais evidências, premissas e lacunas ainda precisam de validação, por quem e quando? Os primeiros gates e bloqueios estão corretos? Em quais caminhos deverão ficar a planilha `.xlsx` e o documento `.docx`? Quem confirma esses destinos e autoriza concluir somente o planejamento?”

**Campos:** revisar todas as seções do `front-config.json`; `open_items[]`, `assumptions[]`, `evidence_log[]`, `gates[]`; registrar `front.approved_destination.workbook`, `.document`, `.confirmed_by`, `.confirmed_at` reais após `Avançar` explícito sobre o resumo, incluindo destinos; `wizard.confirmed_steps` recebe 7 no mesmo comando.

**Suficiência:** síntese, lacunas com dono/decisão/revisão, gates, dois destinos distintos e autoridade para concluir apresentados; o operador confirma o resumo e os destinos com `Avançar`. Isso não executa nem atualiza a frente. `Finish` faz validação formal, confirmação final dos destinos e geração conforme `SKILL.md`; saída inválida permanece aberta para correção.

**Bloqueia Avançar:** etapa anterior não confirmada, síntese ou gates não apresentados, lacuna sem `owner` ou `review_date`, destino `.xlsx` ou `.docx` indefinido/igual, ou pessoa que confirma sem identificação. Autorização para concluir o planejamento não pode ser presumida.

**Lacuna permitida:** somente incerteza residual de execução ou de validação futura com `owner`, decisão e `review_date` em `open_items[]`; não substitui destino, confirmação ou gate necessário.

**Resumo para confirmação:** “Revisão final — frente e resultado: [síntese]; iniciativas e primeiro ciclo: [síntese]; evidências, premissas, lacunas e gates: [síntese com donos]; destinos propostos: [xlsx] e [docx]; pessoa que confirma: [nome/papel]. Confirma com `Avançar` para habilitar `Finish`?”
