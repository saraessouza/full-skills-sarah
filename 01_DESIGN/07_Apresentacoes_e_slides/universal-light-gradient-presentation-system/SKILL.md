---
name: universal-light-gradient-presentation-system
description: Design System universal para criar apresentações, PDFs editáveis, PPTX, HTML/CSS, Google Slides, Figma ou Canva com identidade clara, executiva e contrastada, baseada em vinho, vermelho, laranja e degradês. Use para qualquer cliente, setor, tema ou tipo de apresentação quando for necessário manter fidelidade visual, consistência entre slides e editabilidade dos elementos.
---

# Universal Light Gradient Presentation System

Use esta skill para criar uma identidade visual consistente para **qualquer cliente e qualquer tipo de apresentação**: estratégia, proposta comercial, relatório, pesquisa, educação, pitch, planejamento, diagnóstico, treinamento, benchmark, roadmap ou apresentação institucional.

A direção é clara e executiva: fundo branco/off-white, texto escuro, números e regras em vermelho/vinho, laranja como energia e degradês como momentos de impacto. O sistema deve ser adaptado ao conteúdo e ao cliente sem perder os tokens, a hierarquia e a editabilidade.

## Fluxo obrigatório

1. **Identificar o objetivo e o público.** Defina se a apresentação precisa convencer, explicar, diagnosticar, ensinar, comparar ou decidir. Ajuste densidade e tom, mas não altere a base visual sem justificativa.
2. **Identificar o formato de saída.** Determine se o destino é PPTX, Google Slides, Figma, Canva, HTML/CSS ou PDF editável. Se não for especificado, prefira PPTX ou HTML/CSS com elementos separados.
3. **Carregar os tokens.** Leia `references/design-tokens.json` e aplique cores, tipografia, raios, espaçamentos e sombras antes de criar layouts.
4. **Escolher um arquétipo de página.** Use capa/abertura, tese em duas colunas, conteúdo em cartões, benchmark/tabela, pilares, timeline/plano, KPIs/funil, processo/checklist, estudo de caso ou encerramento. Não invente uma nova linguagem visual quando um arquétipo atende ao conteúdo.
5. **Construir o grid.** Trabalhe em canvas 16:9, preferencialmente 1280×720 px ou equivalente. Use margens externas de 72 px, espaçamento em múltiplos de 4 px e alinhamento consistente entre cabeçalho, conteúdo e rodapé.
6. **Aplicar hierarquia.** Use kicker em caixa alta, título curto e assertivo, subtítulo breve, corpo em blocos compactos e uma única conclusão ou CTA principal por slide.
7. **Aplicar o contraste.** Mantenha o conteúdo predominantemente claro. Reserve vinho, vermelho e degradês para capa, números, barras de impacto, dados prioritários, CTA e painéis de contraste.
8. **Preservar a editabilidade.** Para PPTX/Figma/Canva/Slides, crie caixas de texto e formas nativas. Para HTML, mantenha texto no DOM. Para PDF, exporte a partir de objetos vetoriais e fontes incorporadas; não achate páginas.
9. **Verificar fidelidade.** Confira contraste, legibilidade, ordem de leitura, alinhamento, overflow, fontes substitutas, gradientes e se textos, formas, tabelas e gráficos permanecem editáveis.

## Regras visuais não negociáveis

- **Base:** branco ou off-white; cinza muito claro pode ser usado como variação de fundo.
- **Contraste:** texto principal em `#1A1A1A` ou `#333333`; nunca use vermelho vivo como corpo longo sobre branco.
- **Acento:** vermelho/laranja deve guiar o olhar, não pintar todos os elementos.
- **Tipografia:** display condensado em caixa alta para números e chamadas; títulos pesados; corpo regular e legível. Se as fontes preferenciais não estiverem disponíveis, use Montserrat/Arial como fallback e preserve peso, caixa e proporção.
- **Degradê:** use os gradientes definidos nos tokens. Aplique radial vermelho→laranja→vinho em capas, vinho→vermelho em painéis densos, vermelho→laranja em CTAs e barras de conclusão.
- **Formas:** use raios de 4, 8 ou 16 px; bordas cinza claras; sombras discretas; linhas horizontais finas; números grandes em vermelho.
- **Cards:** use cards claros com borda e barra superior colorida. Evite excesso de cards; em slides de dados, prefira uma composição unificada.
- **Rodapé:** mantenha linha ou assinatura discreta, com acento vermelho/laranja. O rodapé não deve competir com o título.
- **Conteúdo:** máximo de 3–4 ideias principais por slide. Prefira frases de conclusão a parágrafos explicativos.
- **Consistência:** altere o conteúdo, não o sistema. O cliente pode variar; os tokens e a lógica de composição permanecem.

## Arquétipos editáveis

### Capa ou abertura
Use kicker pequeno, título dominante, subtítulo de uma linha, identificação do cliente/projeto e assinatura. Posicione um halo radial, orb ou linha diagonal como elemento de movimento. Não inclua listas ou explicações na capa.

### Divisória de seção
Use uma frase curta, número de seção ou palavra-chave sobre fundo vinho/vermelho ou um grande bloco de gradiente. A divisória deve criar ritmo e não carregar informação detalhada.

### Tese em duas colunas
Coloque uma afirmação estratégica grande na esquerda e uma prova, citação, número ou pequeno fluxo na direita. Use palavras-chave em vermelho. O leitor deve compreender a tese sem ler um parágrafo.

### Conteúdo em 3 ou 4 colunas
Use uma coluna por função, canal, estágio ou critério. Mantenha títulos com até duas linhas e corpo com duas ou três frases. A barra superior de cada card pode ser vermelha para prioridade, âmbar para oportunidade e vinho para profundidade.

### Benchmark ou tabela
Use fundo cinza muito claro, cabeçalho escuro ou vermelho, colunas separadas por linhas finas e uma conclusão em barra de gradiente no rodapé. Destaque apenas os critérios que sustentam a decisão.

### Pilares ou matriz
Repita cards claros com números grandes, títulos curtos e descrições compactas. Use uma barra de síntese para explicar como os pilares se relacionam com a tese, objetivo ou posicionamento.

### Timeline, roadmap ou plano
Distribua o conteúdo horizontalmente por semanas, fases, marcos ou frentes. Use números, pequenas linhas de progresso e cards compactos. Evite empilhar texto verticalmente; preserve a leitura da esquerda para a direita.

### KPIs ou funil
Mostre o caminho entre exposição, consideração, ação e resultado. Diferencie métricas de volume, qualidade e conversão. Reserve o gradiente para a meta ou conclusão principal, não para todos os blocos.

### Processo ou checklist
Use lista numerada na área clara, com números grandes vermelhos e separadores finos. Reserve uma coluna lateral para a mensagem de impacto em painel vinho/vermelho/laranja.

### Estudo de caso
Use contexto, problema, intervenção e resultado em quatro blocos horizontais. Dê destaque visual ao antes/depois ou ao indicador principal, sempre informando a fonte dos números.

### Encerramento
Retome a tese ou a decisão solicitada. Use fundo claro com uma faixa de gradiente ou painel de contraste. Inclua próximos passos, responsável e CTA; não encerre com uma página vazia sem ação.

## Adaptação por IDE/ferramenta

| Destino | Implementação recomendada | Preservar obrigatoriamente |
|---|---|---|
| PPTX/PowerPoint | Texto, formas, linhas, tabelas e gráficos nativos; fontes incorporadas quando permitido | Ordem de camadas, margens, tokens e editabilidade de cada objeto |
| Google Slides | Recriar formas e caixas de texto; usar fontes equivalentes disponíveis | Grid, tamanhos relativos, contraste e espaçamento |
| Figma | Componentes, Auto Layout e estilos nomeados; separar tokens de componentes | Variáveis de cor, tipografia, raios e spacing |
| Canva | Criar elementos separadamente e salvar cores/fontes da marca | Hierarquia, degradês e proporções; evitar uma única imagem de fundo |
| HTML/CSS | CSS variables, grid/flex, texto em HTML e SVG/PNG apenas para assets | Canvas 16:9, `min-height`, responsividade e seleção do texto |
| PDF editável | Exportar de objetos vetoriais e fontes incorporadas | Texto pesquisável/selecionável, formas independentes e qualidade vetorial |

## Controle de qualidade

Faça a verificação em três níveis. Primeiro, verifique **fidelidade**: cores, gradientes, tipografia, raios, espaçamentos e arquétipo devem corresponder aos tokens. Segundo, verifique **legibilidade**: título compreensível, contraste suficiente, corpo sem fonte pequena e nenhum texto sobre área de baixo contraste. Terceiro, verifique **editabilidade**: selecione cada texto, forma e gráfico; confirme que não estão achatados em uma imagem e que a exportação mantém fontes, alinhamentos e links.

Quando houver conflito entre estética e legibilidade, preserve a legibilidade. Quando houver conflito entre uma referência visual e a editabilidade, reconstrua a aparência com objetos nativos em vez de inserir uma captura de tela.

## Referências internas

- Para valores exatos de cor, tipografia, gradientes, raios e espaçamentos, leia `references/design-tokens.json`.
- Para regras de composição, arquétipos e mapeamento entre ferramentas, leia `references/visual-spec.md`.
