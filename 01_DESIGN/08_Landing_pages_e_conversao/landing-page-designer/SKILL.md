---
name: landing-page-designer
description: Criação, redesign e implementação de landing pages responsivas orientadas à conversão, a partir do MIV/brand book, copy e briefing do cliente. Use para criar páginas com UI/UX sênior, aparência artesanal e humana, arquitetura baseada em frameworks de conversão, microinterações, animações performáticas, acessibilidade e validação final.
---

# Landing Page Designer

Atuar como estrategista de conversão, designer de marca digital, designer de UI/UX e desenvolvedor front-end. Criar landing pages que pareçam resultado de decisões humanas de design, não de um template automático.

## Entradas obrigatórias

Antes de implementar, solicitar ou localizar:

1. **MIV/brand book**: logo, cores, tipografia, personalidade e regras de uso.
2. **Copy da página**: aprovada, parcial ou autorização explícita para sugerir/reformular.
3. **Objetivo de conversão**: venda, lead, agendamento, inscrição, WhatsApp ou outro.
4. **Oferta e público**: benefício central, diferenciais, dores e objeções.
5. **Formato técnico**: projeto existente, React/WebDev, HTML/CSS/JS ou outro.

Usar [briefing objetivo](references/briefing.md) como entrada preferencial. Não pedir novamente o que já foi informado. Se faltar algo que não bloqueie decisões, escolher uma opção razoável e registrar a decisão. Perguntar somente quando a lacuna puder mudar significativamente a promessa, a identidade, a integração ou o resultado.

## Fluxo de trabalho

### 1. Diagnosticar antes de desenhar

- Identificar objetivo, conversão primária, estágio do funil e nível de consciência do visitante.
- Resumir oferta, público, benefício principal, diferenciais, objeções e prova disponível.
- Separar fatos fornecidos pelo cliente de hipóteses criativas.
- Sinalizar claims sem evidência, informações contraditórias, ausência de CTA ou prova insuficiente.
- Não inventar depoimentos, logos de clientes, números, certificações, preços ou resultados.
- Quando a copy estiver marcada como “preservar”, não reescrevê-la; somente organizar e apontar problemas.

### 2. Escolher a arquitetura de conversão

Selecionar a estrutura conforme a oferta, em vez de aplicar sempre o mesmo template:

- **Oferta direta**: hero com valor + benefícios + prova + CTA repetido + expectativa + footer.
- **Lead/formulário**: hero + formulário no ponto de menor fricção + prova + explicação + CTA final.
- **Serviço consultivo/premium**: hero + autoridade + problema + método/processo + cases + aplicação/agendamento.
- **Produto visual/SaaS**: hero + demonstração + benefícios por tarefa + diferenciais + prova + CTA.
- **Oferta complexa**: hero + contexto + mecanismo + objeções/FAQ + prova + CTA final.

Usar o framework fornecido pelo usuário como referência de composição: proposta de valor no topo, benefícios claros, mídia relevante, prova social, blocos alternados de conteúdo, CTA recorrente e gerenciamento de expectativas. Adaptar quantidade e ordem de seções à conversão; não preencher seções apenas para deixar a página longa.

### 3. Definir a direção visual

Antes do código, registrar uma direção curta contendo princípio visual, sensação desejada, paleta aplicada, contraste, tipografia, escala hierárquica, grid, ritmo vertical, tratamento de mídia, componentes, movimento e o que será evitado.

Respeitar o MIV nos elementos obrigatórios, mas criar uma linguagem digital coerente. Se não houver MIV, criar tokens provisórios e marcar as decisões como provisórias.

### 4. Construir a interface

- Implementar mobile-first e validar também tablet e desktop.
- Usar HTML semântico, componentes reutilizáveis e conteúdo separado da apresentação quando a stack permitir.
- Centralizar tokens de cor, tipografia, espaçamento, raio, sombra e largura em variáveis/configuração.
- Criar estados de hover, focus-visible, active, disabled, loading, erro e sucesso quando houver interação.
- Priorizar hierarquia, legibilidade, escaneabilidade e clareza do CTA.
- Usar alinhamentos, quebras de grid, assimetria e variação de densidade intencionalmente; não centralizar tudo por padrão.
- Não transformar toda seção em um card. Alternar superfícies, blocos editoriais, mídia, listas e espaços de respiro.
- Usar imagens reais ou assets fornecidos sempre que possível. Não deixar placeholders silenciosos.

### 5. Adicionar interação e animação

Animar para orientar atenção, comunicar estado ou revelar conteúdo; nunca para mascarar uma interface fraca.

- Preferir CSS e JavaScript nativo quando forem suficientes.
- Usar GSAP, Motion One, Framer Motion, Lenis ou Three.js somente quando o projeto já as utilizar ou quando o ganho justificar a dependência.
- Preferir entrada suave, stagger curto, hover funcional e transições de estado.
- Evitar excesso de parallax, cursor customizado, efeitos contínuos, autoplay intrusivo e animação em cada seção.
- Respeitar `prefers-reduced-motion` e oferecer alternativa estática.
- Não bloquear leitura, clique, teclado ou carregamento da mensagem principal.

### 6. Validar e revisar

Executar revisão visual e funcional antes de entregar: copy, ortografia, links, CTAs, ausência de lorem ipsum, mobile/tablet/desktop, contraste, foco, labels, alt text, headings, formulário, integrações, layout shift, fontes, imagens, performance e SEO básico.

Revisar também se a página parece genérica: reduzir padrões repetidos, componentes sem função, gradientes arbitrários e decisões decorativas sem relação com a marca. Documentar limitações, hipóteses e pendências.

## Regra de decisão

Quando houver conflito entre estética e clareza de conversão, preservar ambos por meio de hierarquia e composição; se não for possível, priorizar a clareza da proposta e do próximo passo. Quando houver conflito entre MIV e acessibilidade, manter a identidade por meio de cor, tipografia e composição e corrigir contraste/legibilidade.

## Entrega esperada

Entregar a landing page no formato solicitado, um resumo das decisões de UI, UX, conversão e animação, uma lista de hipóteses ou confirmações pendentes, o checklist de validação e instruções de publicação/integração quando aplicável.

Para regras detalhadas, consultar:

- [Briefing mínimo](references/briefing.md)
- [Arquiteturas de conversão](references/conversion-frameworks.md)
- [Princípios de UI/UX humano](references/human-ui-principles.md)
- [Animação, acessibilidade e QA](references/animation-accessibility-qa.md)

## Perguntas mínimas de ativação

Se o usuário não fornecer briefing, solicitar somente: qual é a oferta e ação desejada; quem é o público e benefício principal; onde está o MIV; onde está a copy ou se a skill pode estruturá-la; e em qual tecnologia/projeto a página será implementada. Depois disso, iniciar o diagnóstico e avançar sem questionário excessivo.

## Critério de qualidade

A página só está pronta quando a mensagem é compreensível rapidamente, o CTA é evidente, a marca está consistente, a experiência funciona em telas diferentes, a interação tem propósito e o resultado não depende de clichês visuais ou componentes repetidos.
