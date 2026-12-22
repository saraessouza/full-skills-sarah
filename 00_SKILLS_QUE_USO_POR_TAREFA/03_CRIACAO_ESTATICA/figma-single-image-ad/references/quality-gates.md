# Critérios de qualidade

## Aceite estrutural: verificável

- Comparar dimensões do frame com o pedido.
- Conferir cada texto esperado em nós TEXT visíveis e com fontes disponíveis.
- Conferir produto, logo e objetos que exigem edição independente em nós distintos, acessíveis no painel de camadas.
- Verificar correspondência do produto/logo com os originais.
- Verificar que elementos obrigatórios não estejam ocultos, bloqueados desnecessariamente, achatados ou fora da área exportada.
- Realizar teste de edição em cópia e registrar evidência.
- Comparar exportação com a vista do Figma e manter links/IDs reais.

## Revisão visual: julgamento orientado

Inspecione a imagem real. Use 0 = falha clara, 1 = precisa de ajuste, 2 = resolvido para cada dimensão abaixo, como auxílio à revisão, sem apresentar essa pontuação como medida científica:

1. **Ideia e oferta:** relação compreensível entre imagem, frase e ação.
2. **Marca:** voz, tipografia, fotografia e paleta coerentes com a identidade disponível.
3. **Fotografia:** seleção, luz, recorte, textura e fidelidade ao assunto.
4. **Composição:** ponto focal, equilíbrio, respiro e ordem de leitura.
5. **Tipografia:** hierarquia, quebras semânticas, espaçamento e leitura reduzida.
6. **Integração:** recortes limpos, luz/perspectiva compatíveis, sombra de contato e sobreposições convincentes.
7. **Ousadia:** intensidade escolhida, mecanismo com propósito e limites de marca respeitados.

Corrija primeiro qualquer zero; depois as dimensões com 1. Não imponha uma média que permita compensar um produto adulterado com uma composição bonita. Reavalie apenas pontos afetados após a correção. Se ficar sem capacidade de corrigir, declare a limitação e não repita “pronto”.

## Olhar em duas escalas

Em 100%, examine bordas, halos, textura, compressão, alinhamento óptico e detalhes do produto. Numa prévia de celular, examine mensagem principal e CTA quando houver. Uma prévia de aproximadamente 360 px de largura pode ajudar a inspeção, mas não é uma especificação obrigatória nem um teste de performance.

## Falhas que reprovam a entrega

Texto principal rasterizado; produto diferente do original; campo comercial inventado; camada independente prometida mas inseparável; fonte faltando; texto cortado/oculto; frame com dimensão errada; raster único representando a arte; link não verificado; screenshot apresentado como arquivo nativo.

## Registro final curto

Status: pronto / precisa de ajuste / pendente de acesso. Evidências: fileKey, frameId, captura, exportação, auditoria estrutural, teste de edição. Limites: quais camadas são raster e quais operações requerem regeneração. Calibração estética pelo usuário: feita/pendente. Resultados de mídia: fornecidos/ausentes. Não inferir conversão por estética, likes ou palavras presentes nas referências.
