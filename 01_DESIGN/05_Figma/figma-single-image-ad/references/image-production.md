# Produção de imagens por elementos

## Escolher a rota

1. **Imagem existente:** inspecione resolução, foco, corte, luz, direitos/origem disponíveis e fidelidade ao assunto. Faça tratamentos reversíveis quando possível, preservando o original.
2. **Produto real + cenário:** recorte o produto, preserve embalagem e inscrições, gere cenário sem produto e componha com sombra/luz coerentes. Não peça à IA para reinventar rótulo.
3. **Cena gerada:** escolha geração de fundo e elementos independentes conforme o contrato de edição. A autorização para gerar não dispensa fidelidade a ativos de marca reais.
4. **Escolha delegada:** selecione a rota de melhor relação entre qualidade, fidelidade e edição; explique brevemente o motivo.

## Planejar a decomposição

Crie uma lista pequena de ativos antes de gastar geração: fundo, assunto principal, objetos de primeiro plano, partículas/atmosfera, sombras específicas. Separe o que tem função e precisa de manipulação própria, não cada microtextura da imagem.

Se um elemento aparece atrás e à frente de outro, planeje máscara e ordem de empilhamento. Peça luz da mesma direção, perspectiva compatível, escala e distância de câmera consistentes. Geração separada aumenta controle, mas pode produzir inconsistências de iluminação e bordas; reserve uma revisão de integração.

Se a ferramenta não gerar transparência real, use remoção de fundo ou máscara. Um fundo quadriculado desenhado nos pixels não é canal alpha. Confira bordas em fundos claro e escuro e remova halos visíveis.

## Brief de geração

Use os campos que realmente importam à cena:

- Função na mensagem e elemento a produzir.
- Assunto/ação, ponto de vista e distância.
- Direção, dureza e temperatura da luz.
- Material, textura, paleta e realismo desejado.
- Perspectiva e relação de escala com os demais ativos.
- Área reservada para texto e recorte final previsto.
- Fundo/transparência desejados conforme capacidade da ferramenta.
- Ausência de headline, CTA, selos e logo na geração.
- Ativos originais que precisam permanecer inalterados.

Não use o gerador para diagramar a arte inteira. Em um produto fotografado, inscrições originais podem estar nos pixels do produto; preserve sua fidelidade e explicite que a tipografia do rótulo não virou texto Figma.

## Seleção e correção

Compare aderência ao conceito, qualidade dos detalhes relevantes, adequação ao corte, leitura pequena e espaço para a copy. Rejeite anatomia incoerente, embalagem adulterada, perspectiva incompatível e sombras que contradizem o cenário. Não aumente a resolução de um ativo fraco e chame isso de recuperação de detalhe original.

Use os geradores/editores disponíveis conforme suas instruções atuais. Se a ferramenta não puder produzir um ativo requerido, busque rota compatível e autorizada; não fabrique evidência de geração. Registre origem e limites dos ativos no manifesto.
