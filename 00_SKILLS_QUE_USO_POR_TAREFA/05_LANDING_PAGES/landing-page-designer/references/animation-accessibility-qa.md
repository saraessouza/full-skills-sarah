# Animação, acessibilidade e QA

## Movimento

Usar movimento com uma função clara: orientar foco, indicar causalidade, revelar conteúdo ou confirmar uma ação. Definir duração e easing consistentes; manter entradas curtas e evitar atrasar o conteúdo principal. Respeitar `prefers-reduced-motion: reduce`, removendo parallax, loop e transformações não essenciais.

## Acessibilidade mínima

- HTML semântico e uma hierarquia de headings coerente.
- Labels visíveis ou associados a todos os campos.
- Foco perceptível e navegação completa por teclado.
- Contraste adequado em texto, controles e estados.
- `alt` descritivo para imagens informativas e alt vazio para imagens decorativas.
- Não comunicar estado apenas por cor.
- Alvos de toque confortáveis em mobile.
- Mensagens de erro específicas e próximas do campo.
- Respeitar zoom e reflow sem esconder conteúdo.

## QA visual

Verificar hero, CTA, prova social, imagens, espaçamento, overflow horizontal, cabeçalho, seções alternadas, rodapé e estados de interação em mobile, tablet e desktop. Conferir carregamento sem fontes/imagens quebradas e sem layout shift perceptível.

## QA de conversão

Verificar que o primeiro viewport apresenta oferta, público/benefício e próximo passo; que a prova sustenta a afirmação próxima; que há caminho claro para conversão; e que o formulário solicita apenas dados justificáveis. Registrar eventos de CTA, início de formulário, envio, WhatsApp, checkout ou agendamento quando forem parte do escopo.

## QA de conteúdo

Eliminar lorem ipsum, placeholders silenciosos, claims sem origem, links falsos e texto duplicado. Confirmar que a copy aprovada não foi alterada sem autorização e que disclaimers obrigatórios aparecem no contexto correto.
