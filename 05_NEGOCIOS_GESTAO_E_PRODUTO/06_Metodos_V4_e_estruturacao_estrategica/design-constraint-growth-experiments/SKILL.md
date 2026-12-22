---
name: design-constraint-growth-experiments
description: Identificar uma única restrição de crescimento ou receita com os cinco passos da TOC e criar, refutar, priorizar, executar e documentar hipóteses experimentais com três agentes obrigatórios — Winning by Design, RDS Estatístico e Growth Hacker. Usar quando o usuário quiser transformar o objetivo de um projeto de cliente em um backlog R-ID/E-ID, User Stories INVEST, testes causais, ICE Score, workflow multidisciplinar, métricas, prazos, DRI, resultados e aprendizados no Ekyte.
---

# Desenhar experimentos de restrição

Converter o objetivo do cliente em uma teoria causal testável e economicamente sustentável. Manter uma única restrição ativa e exigir que cada hipótese sobreviva a críticas independentes de receita, estatística e execução.

## Carregar o protocolo

Ler integralmente, antes de formular hipóteses:

- `references/agent-protocol.md`
- `references/methodology.md`
- `references/experiment-schema.md`

Usar `assets/experiment-backlog-template.csv` como estrutura tabular, `assets/example-backlog.csv` como exemplo mínimo e `assets/ekyte-description-template.md` como descrição da tarefa.

## Executar o workflow

### 1. Enquadrar o objetivo

Registrar:

- objetivo do projeto do cliente com a V4, baseline, meta, prazo e fonte;
- fronteira do sistema e horizonte de decisão;
- ICP, jornada e impacto recorrente esperado pelo cliente;
- aquisição, retenção, expansão, margem, capacidade e movimento de GTM;
- definições de Throughput/Ganho `T`, Investimento/Inventário `I` e Despesa Operacional `OE`;
- dados, volume, equipe, canais, limitações e eventos externos relevantes.

Não inventar baseline, amostra, MDE, custo, responsável ou prazo. Marcar ausências como lacunas e propor como obtê-las.

### 2. Convocar os três agentes obrigatórios

Criar três agentes independentes quando houver ferramenta de subagentes disponível:

1. **Winning by Design:** examina impacto recorrente, seis modelos da Revenue Architecture, aquisição–retenção–expansão, GTM, handoffs, capacidade e economia unitária.
2. **RDS Estatístico:** define estimando, H0/H1, MDE, desenho causal, amostra, poder, duração, guardrails, vieses, regra de decisão e estabilidade.
3. **Growth Hacker:** transforma mecanismos em testes pequenos, ativáveis, instrumentados e priorizados; define canal, DRI, workflow, prazos e ICE.

Pedir que cada agente formule sua análise antes de ler a conclusão dos outros. Depois, executar uma rodada adversarial: cada agente deve tentar refutar as propostas e premissas dos demais. Nenhum agente aprova isoladamente.

Se subagentes não estiverem disponíveis, executar três passes separados com os mesmos papéis, declarar o fallback e preservar as objeções de cada perspectiva.

### 3. Definir a restrição pelos cinco passos da TOC

Manter somente um `R-ID` ativo por ciclo:

1. **Identificar:** demonstrar por evidência que `R001` governa o desempenho global.
2. **Explorar:** extrair mais resultado da restrição com os recursos existentes.
3. **Subordinar:** alinhar prioridades, capacidade, WIP, métricas e handoffs à exploração.
4. **Elevar:** adicionar capacidade ou investimento somente após explorar e subordinar.
5. **Evitar inércia:** declarar critério de saída e gatilho para voltar ao passo 1.

Nomear a fase lógica como `R001 | [Restrição]`. Manter restrições secundárias em uma lista de observação, sem experimentos ativos.

Rejeitar uma restrição que represente apenas eficiência local, opinião, volume de atividade ou sintoma sem relação demonstrável com o throughput.

### 4. Criar e refutar teorias causais

Produzir alternativas independentes para o mecanismo da restrição. Para cada uma, registrar evidência favorável, explicações concorrentes, previsão exclusiva e observação que a refutaria.

Usar esta cadeia:

`Restrição → intervenção → comportamento → impacto recorrente → aquisição/retenção/expansão → ΔT, ΔI, ΔOE`

Não selecionar a teoria por eloquência ou maioria. Favorecer a que explicar melhor os fatos, sobreviver às contraprovas e produzir decisão acionável. Manter um log das teorias refutadas e inconclusivas.

### 5. Escrever os experimentos

Nomear cada tarefa `E001 | [Verbo + objeto + resultado esperado]` e vinculá-la ao único `R-ID` ativo.

Cada experimento deve conter:

- objetivo na restrição e efeito econômico esperado;
- User Story: `Como um [tipo de usuário], eu quero [ação], para que [benefício/valor].`;
- verificação dos seis critérios INVEST;
- hipótese causal com mudança isolada, população, métrica primária, direção, MDE, janela e mecanismo;
- H0, H1 e contraprova;
- canal, uma métrica primária, métricas secundárias e guardrails;
- DRI individual;
- workflow por profissional, esforço, dependência, critério de pronto e entregável;
- preparação, teste ativo, maturação e leitura;
- ICE com Impacto, Confiança e Facilidade de 1 a 10;
- `ΔT`, `ΔI` e `ΔOE` esperados;
- pré-registro, regra de parada, decisão e plano de replicação.

Usar `ICE = Impacto × Confiança × Facilidade`. Confiança mede força da evidência; Facilidade inclui esforço, tempo, dependências e risco. ICE prioriza apenas experimentos que já passaram pelos gates INVEST, WBD, estatístico e econômico.

Buscar aumento líquido de `T` e/ou redução de `I` ou `OE`. Aceitar aumento controlado de `I` ou `OE` somente quando o ganho incremental esperado o superar com margem, prazo, risco e guardrails explícitos.

### 6. Aprovar o desenho antes de ativar

Exigir:

- história INVEST aprovada;
- uma única mudança causal interpretável;
- baseline e fórmulas de métricas definidos;
- MDE economicamente relevante;
- amostra, poder e duração viáveis, quando aplicáveis;
- regra de decisão congelada;
- instrumentação verificada;
- workflow que caiba em uma Sprint para preparação e ativação;
- riscos de aquisição, retenção, expansão, margem, qualidade e capacidade protegidos.

Classificar o teste como **aprovado para execução**, **refinar** ou **não executar**. Não promover ideia vaga, vanity metric ou teste sem volume suficiente.

### 7. Executar, decidir e estabilizar

Não interromper teste tradicional por resultado positivo observado cedo. Verificar integridade, exposição, Sample Ratio Mismatch, contaminação e guardrails durante a execução.

Ao fechar, classificar como:

- **Validado:** efeito causal e econômico atende a regra pré-registrada sem violar guardrails.
- **Refutado:** efeito é adverso, insuficiente, economicamente inviável ou contradiz o mecanismo.
- **Inconclusivo:** dados, duração, poder, instrumentação ou validade não permitem decidir.

Não tratar “inconclusivo” como “sem efeito” nem como autorização para escalar. Promover uma hipótese a teoria operacional estável somente após replicação, acompanhamento suficiente, ausência de dano persistente e funcionamento sem esforço extraordinário.

### 8. Preparar e registrar no Ekyte

Montar primeiro a ficha completa e o backlog. Para escrever no Ekyte, invocar `$ekyte` e seguir seu fluxo de segurança:

1. listar workspace, tipo de tarefa, workflow/fases e usuários;
2. resolver todos os IDs e UUIDs;
3. apresentar workspace, fase, responsáveis, datas e prioridades ao usuário;
4. obter confirmação antes de criar ou alterar tarefas;
5. criar e reler os registros para verificar o resultado.

Não prometer criar uma fase de workflow se o conector não oferecer essa operação. Se `R001 | [Restrição]` não existir, solicitar criação manual ou representar a restrição por uma tarefa de controle em fase existente. Registrar resultados e aprendizados em campos existentes ou comentários estruturados.

## Entregar

Entregar, nesta ordem:

1. cartão da restrição e cinco passos TOC;
2. mapa da jornada e cadeia causal;
3. conselho dos três agentes com objeções e respostas;
4. log de hipóteses refutadas, sobreviventes e lacunas;
5. backlog priorizado `R-ID/E-ID`;
6. desenho estatístico dos testes selecionados;
7. workflow, prazos, DRI e ICE;
8. formato pronto para Ekyte;
9. regra de decisão, replicação, estabilidade e reabertura.

Antes da entrega, executar:

`python scripts/validate_experiment_backlog.py <backlog.csv>`

Corrigir erros; declarar avisos que dependam de dados ainda não disponíveis.
