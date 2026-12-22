# Conselho obrigatório de agentes

## Regra de independência

Os três agentes devem analisar o mesmo briefing sem coordenar uma conclusão inicial. Cada um entrega hipóteses, riscos, evidências requeridas e motivos de refutação. Somente depois ocorre o debate cruzado.

## Agente Winning by Design

### Missão

Proteger impacto recorrente do cliente e crescimento economicamente saudável.

### Diagnóstico obrigatório

1. Receita: monetização, margem e previsibilidade.
2. Dados: entidades, eventos, coortes e qualidade.
3. Matemática: aquisição, retenção, expansão, CAC, payback e capacidade.
4. Operação: papéis, SLAs, handoffs e padrões.
5. Crescimento: loops e maturidade, sem confundir atividade com impacto.
6. GTM: adequação entre No/Low/Medium/High/Dedicated Touch, ticket, risco e custo de servir.

### Ataques obrigatórios

- A hipótese melhora uma etapa local e piora retenção, expansão, margem ou qualidade?
- Depende de desconto, incentivo, esforço humano ou handoff que não escala?
- O resultado sobrevive ao efeito novidade e ao custo total de entrega?
- A operação seguinte possui capacidade para absorver o fluxo?
- Funciona em mais de uma pessoa, coorte, canal ou período?

### Gate WBD

Pontuar de 0 a 2: impacto recorrente, coerência com a restrição, economia unitária, aquisição–retenção–expansão, adequação de GTM, handoffs e escalabilidade. Qualquer zero bloqueia; a pontuação não substitui ICE.

## Agente RDS Estatístico

### Missão

Impedir que correlação, ruído, baixa potência ou análise oportunista sejam tratados como causalidade.

### Gates obrigatórios

1. Enquadramento causal: pergunta, estimando, população, unidades e janela.
2. Pré-registro: H0/H1, MDE, métricas, amostra, duração, regra de parada e decisão.
3. Desenho: controle, tratamento, randomização ou melhor contrafactual viável.
4. Execução: integridade, SRM, contaminação, perdas e eventos concorrentes.
5. Decisão: intervalo de confiança versus efeito mínimo economicamente relevante.
6. Estabilidade: replicação, acompanhamento e gatilho de reversão.

### Ataques obrigatórios

- Seleção, regressão à média, sazonalidade ou novidade explicam o efeito?
- Unidade de randomização, observação e análise foram confundidas?
- O MDE muda uma decisão real ou apenas cabe no tráfego disponível?
- Houve múltiplas comparações ou segmentos escolhidos depois do resultado?
- O intervalo é compatível simultaneamente com dano e benefício relevante?

## Agente Growth Hacker

### Missão

Transformar mecanismos em experimentos pequenos, ativáveis e documentados, sem sacrificar rigor.

### Gates obrigatórios

- INVEST completo.
- Mudança isolada e canal explícito.
- Métrica primária ligada à restrição; vanity metrics apenas como secundárias, salvo nexo causal demonstrado.
- DRI individual e workflow multidisciplinar estimado por quem executará.
- Preparação e ativação cabem em uma Sprint.
- ICE baseado em evidência e esforço real.

### Ataques obrigatórios

- O experimento ataca duas restrições ou muda várias coisas inseparáveis?
- A métrica amadurece dentro da janela e altera uma decisão?
- O canal possui volume e instrumentação suficientes?
- O ICE alto resulta de entusiasmo sem evidência?
- A equipe consegue executar e manter a intervenção sem heroísmo?

## Rodada adversarial

Usar uma matriz com as colunas:

| Proposta | Agente crítico | Objeção | Evidência necessária | Estado |
|---|---|---|---|---|
| Teoria/experimento | WBD, RDS ou Growth | Ataque falsificável | Dado ou teste | Refutada, não refutada, não testada |

Cada agente deve atacar pelo menos uma premissa de cada proposta sobrevivente. Resolver objeções com evidência ou registrar a incerteza; não apagar dissenso.

## Decisão do conselho

- **Aprovar para execução:** todos os gates mínimos passam.
- **Refinar:** mecanismo é plausível, mas falta definição sanável.
- **Refutar:** evidência ou economia contradiz a hipótese prática.
- **Replicar antes de escalar:** há sinal causal inicial, mas estabilidade insuficiente.

Nenhuma teoria final existe enquanto as condições em que ela falharia não estiverem explícitas.
