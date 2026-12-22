# Método de restrição, hipótese e estabilidade

## Cartão da restrição

Registrar:

- `R-ID` e enunciado observável;
- fronteira do sistema;
- efeitos indesejados explicados;
- dados, amostra, período e fonte;
- teste de que limita o fluxo global;
- throughput perdido e capacidade a jusante;
- exploração, subordinação e eventual elevação;
- critério quantitativo de saída;
- lista de observação de outras restrições.

Uma restrição é aceita quando explica múltiplos efeitos, limita o ganho global, possui evidência consistente, sua melhoria aumentaria throughput e o restante do sistema pode absorver o fluxo.

## Economia TOC

- `T`: receita menos custos totalmente variáveis.
- `I`: dinheiro preso no sistema para gerar throughput.
- `OE`: dinheiro gasto para transformar investimento em throughput.

Avaliar efeitos esperados e realizados. Otimização local não é sucesso se o efeito líquido global for desfavorável.

## Formulação da hipótese

### User Story INVEST

`Como um [tipo de usuário], eu quero [realizar uma ação], para que [eu obtenha este benefício/valor].`

Verificar:

- Independente: começa sem outro experimento.
- Negociável: descreve resultado, não contrato rígido.
- Valiosa: altera restrição e valor do cliente.
- Estimável: escopo, esforço e dados são compreendidos.
- Pequena: preparação e ativação cabem numa Sprint.
- Testável: possui métrica, amostra, prazo e regra de decisão.

### Hipótese causal

`Se [intervenção] for aplicada a [população], então [métrica primária] mudará em pelo menos [MDE] na direção [esperada], dentro de [janela], porque [mecanismo].`

- H0: efeito nulo, adverso ou menor que o mínimo economicamente relevante.
- H1: efeito atinge ou supera esse mínimo na direção prevista.
- Contraprova: observação que faria abandonar ou revisar a teoria.

## Pré-registro estatístico

Congelar antes da ativação:

- baseline e período;
- população, inclusões e exclusões;
- unidade de randomização, observação e análise;
- controle, tratamento e alocação;
- métrica primária única e fórmula;
- secundárias, guardrails e limites;
- MDE absoluto/relativo, alfa e poder;
- amostra por variante e correção por cluster, se necessária;
- duração mínima/máxima e maturação;
- regra de parada e decisão;
- segmentos pré-especificados;
- dados ausentes, duplicidades e outliers;
- método analítico e análise econômica.

Usar desenho randomizado quando viável. Quando não for, declarar o contrafactual, pressupostos e ameaças de identificação; não chamar associação de causalidade.

## Duração

Usar o maior entre tempo para amostra, dois ciclos relevantes, maturação da métrica e janela de sazonalidade previsível. Preferir semanas completas quando houver padrão semanal. Separar leading indicators de receita, retenção ou expansão ainda não maturadas.

## Validade

Verificar seleção, desequilíbrio, SRM, instrumentação, dados ausentes, contaminação, interferência, sazonalidade, regressão à média, novidade, aprendizagem, carryover, eventos concorrentes, múltiplas comparações e poder insuficiente.

Usar intenção de tratar como análise principal em testes randomizados. Não alterar hipótese, público, métrica ou variante durante o teste tradicional. Análise sequencial exige regra e controle de alfa pré-registrados.

## Decisão

### Validado

- qualidade e desenho válidos;
- amostra e duração cumpridas;
- intervalo de confiança sustenta o limiar econômico;
- guardrails protegidos;
- efeito líquido global favorável;
- mecanismo permanece plausível após refutação.

### Refutado

- efeito adverso ou economicamente insuficiente;
- limite superior abaixo do efeito mínimo relevante;
- guardrail piora além do limite;
- custos, inventário ou risco eliminam o ganho;
- evidência contradiz o mecanismo.

Um resultado estatisticamente significativo, porém economicamente irrelevante, refuta a hipótese prática.

### Inconclusivo

- intervalo inclui ausência e benefício relevante;
- amostra, exposição ou duração insuficientes;
- falha de instrumentação, contaminação ou desequilíbrio grave;
- eventos externos ou análise pós-hoc impedem atribuição.

## Estabilidade

Classificar evidência como:

1. Sinal inicial.
2. Evidência causal.
3. Replicado.
4. Estável.
5. Reaberto por inércia ou mudança de contexto.

Exigir replicação em outro período, coorte ou unidade; desaparecimento do efeito novidade; guardrails estáveis; economia durável; acompanhamento 30/60/90 dias ou um ciclo completo; monitoramento e limiar de reversão.

## Base metodológica

Síntese operacional, sem reprodução extensa, baseada em:

- Goldratt e Cox, *A Meta*; cinco passos de focalização e métricas globais da TOC.
- Lawrence P. Leach e literatura de Corrente Crítica; foco, buffers, variabilidade e cadência.
- Winning by Design, *Revenue Architecture* e SPICED; impacto recorrente, seis modelos e jornada de receita.
- V4 Company, *Fábrica de Receita DR-OTE*, DR-X e *The Red Book*; restrições de receita, GROWTH e documentação.
- Sutherland e Sutherland, *Scrum*; Sprint, time multidisciplinar e aprendizado iterativo.
- Bill Wake, *INVEST in Good Stories, and SMART Tasks*; qualidade de User Stories.
- Princípios consolidados de desenho de experimentos e A/B testing; pré-registro, poder, guardrails e validade.
