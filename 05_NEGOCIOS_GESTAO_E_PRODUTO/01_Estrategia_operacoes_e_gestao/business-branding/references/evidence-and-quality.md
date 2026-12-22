# Evidências, qualidade e contrato de entrega

Usar esta referência em qualquer diagnóstico, workshop, plataforma ou revisão de marca.

## Sumário

1. Autoridades e classificação
2. Registro de evidências
3. Estado de decisão
4. Contrato de entrega
5. Testes por componente
6. Teste de coerência
7. Tratamento de lacunas
8. Revisão final

## 1. Autoridades e classificação

Aplicar esta ordem de autoridade:

1. instrução atual e explícita do usuário;
2. decisão aprovada e versionada pelo responsável;
3. fonte primária atual do cliente;
4. output anterior validado;
5. pesquisa secundária atual e citada;
6. hipótese de stakeholder;
7. inferência do agente;
8. exemplo ou heurística do curso.

Não permitir que exemplo do curso substitua dado real do cliente.

### Classes

| Classe | Definição | Forma de apresentar |
| --- | --- | --- |
| Fato | dado observável sustentado por fonte | declarar fonte e data |
| Premissa | condição aceita provisoriamente | nomear validador e efeito se falsa |
| Inferência | conclusão derivada de fatos ou premissas | mostrar encadeamento e grau qualitativo de confiança |
| Incerteza | informação desconhecida ou ambígua | informar risco e ação de redução |
| Recomendação | escolha proposta | ligar a evidência, alternativa e trade-off |
| Decisão | escolha feita por autoridade identificada | registrar responsável, data, estado e versão |

Usar confiança `alta`, `média` ou `baixa` apenas quando os critérios forem explicitados. Não calcular porcentagem subjetiva.

## 2. Registro de evidências

Manter:

| ID | Afirmação | Classe | Fonte/data | Confiança | Implicação | Validar com |
| --- | --- | --- | --- | --- | --- | --- |

### Regras

- Fazer uma afirmação por linha.
- Usar URL, arquivo, entrevista, sistema ou pessoa identificável como fonte.
- Registrar data de coleta e recorte quando material.
- Diferenciar declaração do cliente de comportamento observado.
- Tratar opinião de workshop sobre o público como premissa até confirmação externa.
- Não inventar número ausente nem usar faixa arbitrária para parecer preciso.
- Marcar material desatualizado e não reaproveitar claims de concorrentes sem verificação.
- Pedir prints ou exports quando performance depender de mídia, CRM ou vendas não acessíveis.

### Pesquisa e atualidade

Verificar informação atual para:

- concorrentes, ofertas, preços e claims;
- tendências e contexto regulatório;
- disponibilidade de nome, domínio ou perfil;
- exemplos contemporâneos usados como prova;
- métricas e benchmarks.

Usar fontes primárias e oficiais quando disponíveis. Não converter ausência em confirmação.

## 3. Estado de decisão

Usar:

```text
capturado → hipótese → validado → aprovado → revisado
```

Definir:

- `capturado`: resposta bruta ainda não interpretada;
- `hipótese`: formulação proposta sem evidência suficiente;
- `validado`: sustentado por evidência ou teste definido;
- `aprovado`: confirmado pelo aprovador autorizado;
- `revisado`: nova versão que preserva histórico e justificativa.

Não usar “validado” como sinônimo de “discutido em workshop”. Não usar “aprovado” sem responsável identificado.

### Registro de decisão

```yaml
id:
decisao:
estado:
responsavel:
aprovador:
data:
evidencias: []
alternativas_consideradas: []
tradeoffs: []
impactos: []
condicoes_de_revisao: []
```

## 4. Contrato de entrega

Entregar nesta ordem quando o usuário não definir formato:

1. **Resumo executivo:** escolha central, estado e principal tensão.
2. **Escopo e contexto:** marca, objetivo, tipo de projeto, fontes, decisor e versão.
3. **Evidências:** fatos, premissas, inferências e incertezas.
4. **Plataforma:** somente componentes solicitados ou sustentados.
5. **Coerência:** conflitos, dependências e rastreabilidade.
6. **Alternativas e decisões:** opções, trade-offs, rejeições e aprovadores.
7. **Riscos e lacunas:** impacto, owner e plano de validação.
8. **Próximo gate:** artefato, critério, responsável e prazo quando fornecido.
9. **Agentes acionados:** incluir quando exigido por `AGENTS.md`.

Copiar `assets/brand-platform-template.md` quando for necessário consolidar a plataforma completa.

### Status de campo

Usar uma destas formas:

```text
[APROVADO] conteúdo
[VALIDADO] conteúdo
[HIPÓTESE] conteúdo
[TBD — motivo; responsável]
```

Não usar string vazia ou frase genérica para mascarar ausência.

## 5. Testes por componente

### Propósito

- Está além da transação sem negar o negócio?
- Existe vínculo evidente com história, capacidade e público?
- Há ação material, owner e prova?
- A marca continuaria cumprindo isso sem campanha?
- Evita causa oportunista e claim de impacto não comprovado?

### Visão

- Descreve futuro, não atividade presente?
- É ousada e possível?
- Tem foco, horizonte e sinal de sucesso quando apropriado?
- É apoiada pela liderança?
- Não usa precisão arbitrária?

### Missão

- Usa compromisso presente e verbo de ação?
- Explica o que, para quem e por quê?
- É cumprível no cotidiano?
- Aproxima a visão?
- Não repete propósito nem lista serviços?

### Valores

- Cada valor está em frase própria, preferencialmente com verbo?
- Define comportamento e contracomportamento?
- Ajuda a decidir sob tensão?
- Possui prova atual ou é marcado como compromisso futuro?
- Evita palavras genéricas sem interpretação?

### Público

- É específico ao contexto de compra/uso?
- Metas, problemas, impacto e desejos têm fonte?
- Distingue persona de cliente da personalidade da marca?
- Inclui linguagem e comportamento observados?
- Não reduz o público a dados demográficos decorativos?

### Posicionamento

- Nomeia público, problema, categoria/alternativa, benefício e diferencial?
- O diferencial importa ao público?
- Existe razão para acreditar?
- A alternativa representa escolha real?
- A declaração exclui alguma posição para ser memorável?

### Personalidade e voz

- Derivam de núcleo e posicionamento?
- Têm fronteiras “somos, mas não”?
- Funcionam em venda, suporte, crise e celebração?
- Evitam arquétipo caricato?
- Incluem exemplos corretos e incorretos?

### Slogan

- Condensa uma ideia específica da marca?
- É claro, pronunciável e memorável?
- Evita clichê e claim sem prova?
- Sobrevive ao teste de concorrência?
- Possui plano de teste linguístico, cultural e jurídico?

### Identidade visual e experiência

- Cada escolha possui razão estratégica?
- Sistema funciona em canais e escalas necessários?
- Acessibilidade, legibilidade, reprodução e licença foram tratadas?
- Padrões de experiência têm owner operacional?
- A promessa é compatível com o serviço real?

### Gestão

- Cada KPI tem definição, fórmula, baseline, fonte, cadência e owner?
- Existe decisão ligada à mudança do indicador?
- Métrica diferencia marca, aquisição, experiência e receita?
- Hipótese de awareness não está sendo tratada como retorno projetado?

## 6. Teste de coerência

Executar perguntas cruzadas:

1. O propósito explica contribuição sem duplicar a missão?
2. A visão projeta futuro que a missão pode aproximar?
3. Os valores sustentam os comportamentos exigidos pela missão?
4. O posicionamento é compatível com capacidade, cultura e promessa?
5. O diferencial é relevante ao público e visível na experiência?
6. A personalidade torna a posição mais reconhecível sem contradizê-la?
7. Voz, slogan, narrativa e direção visual expressam a mesma escolha central?
8. Marketing e conteúdo ativam a estratégia sem redefini-la?
9. A operação consegue cumprir o que a marca promete?
10. Métricas observam as decisões que realmente podem mudar?

Registrar cada conflito com severidade qualitativa:

- `crítico`: torna promessa falsa, público errado ou direção incompatível;
- `material`: reduz diferenciação, clareza ou execução;
- `editorial`: afeta forma sem alterar decisão.

Não somar severidades em um “score de marca” arbitrário.

## 7. Tratamento de lacunas

Para cada lacuna, registrar:

```yaml
lacuna:
impacto:
decisao_bloqueada:
proximo_passo:
responsavel:
fonte_necessaria:
prazo: null
```

Bloquear quando faltar:

- autoridade para decidir propósito, visão, valores ou mudança de posicionamento;
- dado que altere materialmente público ou alternativa competitiva;
- prova necessária para claim de benefício ou impacto;
- verificação jurídica exigida para nome ou slogan em lançamento;
- capacidade operacional para sustentar promessa crítica.

Permitir avanço exploratório quando o output estiver claramente marcado como hipótese e o usuário tiver pedido exploração.

## 8. Revisão final

Verificar antes de entregar:

- [ ] fontes e datas registradas;
- [ ] fatos, premissas, inferências e incertezas separados;
- [ ] nenhum dado, feedback ou performance inventado;
- [ ] status e aprovador claros;
- [ ] teste de substituição aprovado;
- [ ] propósito, visão, missão e valores semanticamente distintos;
- [ ] posicionamento com razão para acreditar;
- [ ] valores operacionais;
- [ ] voz testada em contextos contrastantes;
- [ ] slogan sem claim desamparado;
- [ ] conflitos e lacunas explícitos;
- [ ] cálculos determinísticos rotulados;
- [ ] RDS acionado quando houver projeção ou decisão quantitativa;
- [ ] conselho e `Agentes acionados` incluídos quando `AGENTS.md` exigir;
- [ ] próximo gate e responsáveis indicados;
- [ ] exemplos do curso não tratados como fatos atuais.
