# Especificação visual do Universal Light Gradient Presentation System

## Direção de marca

O sistema combina **clareza editorial** com **energia de performance**. O fundo claro cria espaço e confiança; o vinho cria profundidade; vermelho e âmbar criam ação. A composição deve parecer estratégica, direta e contemporânea, sem virar um painel saturado ou uma interface de aplicativo.

## Composição base

Use 1280×720 px, proporção 16:9, margem externa de 72 px e espaçamentos em múltiplos de 4 px. Reserve uma faixa de cabeçalho para kicker, título e subtítulo; use a área central para uma única ideia; mantenha um rodapé discreto com linha/acento e identificação do projeto. Alinhe cards e textos pela mesma coluna vertical.

A capa pode quebrar a regra de fundo claro e usar o gradiente radial hero. Slides de conteúdo devem retornar ao branco/off-white. Slides de processo, tese ou fechamento podem usar um painel vinho/vermelho/laranja, mas o painel deve ser uma exceção de contraste, não o fundo de tudo.

## Mapeamento de componentes

| Componente | Construção editável | Uso |
|---|---|---|
| Kicker | Caixa de texto pequena, caixa alta, letter spacing ampliado | Identificar seção ou contexto |
| Título | Caixa de texto pesada, curta e assertiva | Insight principal |
| Número de destaque | Caixa de texto display, vermelho vinho, grande | Etapas, pilares, KPIs |
| Card claro | Retângulo `#FAFAFA`, borda `#E5E5E5`, raio 8 px, barra superior | Comparações e pilares |
| Barra de síntese | Retângulo com gradiente, raio 8–16 px, texto branco | Conclusão/CTA do slide |
| Regra de acento | Linha de 2–3 px vermelha ou âmbar | Separar seções e orientar leitura |
| Pill/tag | Retângulo com raio 16 px, texto curto | Categoria, status, canal |
| Painel de impacto | Retângulo com gradiente diagonal, raio 16 px | Mensagem final e checklist |
| Orb decorativo | Círculo ou elipse com degradê e baixa opacidade | Capa/abertura; nunca substituir conteúdo |
| Tabela | Texto e linhas nativos, cabeçalho escuro ou vermelho | Benchmark e planejamento |

## Arquétipos e distribuição de conteúdo

### Capa
Use kicker pequeno, título dominante, subtítulo de uma linha e assinatura. Posicione o orb ou a linha diagonal como elemento de movimento. Não inclua dados, listas ou explicações na capa.

### Tese
Use uma frase grande à esquerda, com uma palavra em vermelho, e uma prova/fluxo à direita. O leitor deve entender a tese sem ler um parágrafo.

### Conteúdo em 3 colunas
Use uma coluna por função, canal ou estágio. Mantenha títulos com até duas linhas e limite o corpo a duas ou três frases. A barra superior de cada card deve ter função semântica: vermelho para prioridade, âmbar para oportunidade e vinho para profundidade/posicionamento.

### Cinco pilares
Use cinco cards somente quando os nomes forem curtos. Reduza o corpo e use uma barra de síntese para explicar a relação entre eles. Se os textos ficarem pequenos, divida o conteúdo em duas páginas em vez de reduzir a fonte.

### Plano/timeline
Use quatro colunas por semana ou por fase. Cada item deve ter um rótulo curto e, no máximo, uma linha de explicação. A leitura deve seguir horizontalmente.

### Checklist
Use números 01–05 grandes em vermelho no lado claro, uma frase de ação e uma descrição curta. No painel lateral, exiba uma única mensagem de consequência ou decisão.

## Regras de editabilidade por formato

### PPTX, Google Slides, Figma e Canva
Mantenha cada texto em sua própria caixa, cada card como forma separada e cada linha como objeto independente. Nomeie camadas/componentes por função, por exemplo `slide-04-card-02-title` e `slide-04-card-02-body`. Crie estilos globais de cor e texto antes de duplicar componentes. Não use screenshot como plano de fundo, exceto quando o usuário fornecer uma imagem que precise permanecer não editável.

### HTML/CSS
Defina tokens em `:root` como variáveis CSS. Use grid horizontal, dimensões limitadas e texto em HTML. Preserve a proporção 16:9 e mantenha os elementos selecionáveis no DOM. Use SVG/PNG apenas para imagens e ornamentos que não precisem de edição textual.

### PDF editável
Exporte de um arquivo-fonte com vetores e texto real. Incorpore as fontes ou registre a substituição utilizada. Faça OCR apenas quando o PDF original for escaneado; para esta identidade, prefira reconstrução vetorial. Valide se o texto pode ser pesquisado, selecionado e copiado.

## Critérios de fidelidade

A recriação é aceitável somente quando mantém simultaneamente: fundo claro predominante; vermelho/laranja usados como acento; gradientes com as mesmas relações de cor; títulos pesados e números display; margens e alinhamentos; cards com borda clara e raio discreto; uma conclusão visual por slide; e objetos independentes editáveis.

Não adicionar sombras fortes, excesso de ícones, ilustrações genéricas, gradientes em cada card, texto centralizado em todos os slides, bordas laterais decorativas ou layouts de dashboard. A identidade é executiva e editorial, não uma UI fragmentada.
