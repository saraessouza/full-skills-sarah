# Conhecimento do cliente antes de formular promessas

## Resultado esperado

Manter no Drive uma base exclusiva da marca com o que ela faz, o que entrega, para quem, em quais condições e com quais limites. O agente pode pesquisar e organizar esse conhecimento; não deve apresentar a própria inferência como conhecimento especializado do cliente.

## Construir no onboarding e atualizar por mudança

Consultar briefing, catálogo, fichas técnicas, manual, condições comerciais, site oficial, perguntas frequentes, materiais de atendimento e histórico de validações. Identificar produto/modelo/serviço/unidade e versão dos documentos. Arquivo antigo no Drive não confirma estoque, preço ou condição atual.

Registrar os fatos que realmente sustentam as pautas, sem tentar catalogar cada detalhe da empresa antes de trabalhar. Para cada fato: ID, enunciado delimitado, cliente/produto a que se aplica, fonte, localizador, trecho original, data da consulta, estado e validade quando necessária. Usar o modelo `../assets/peca.modelo.json` como estrutura de apoio por peça; a base completa é compartilhada pelas peças daquele cliente no Drive.

Estados: `confirmado`, `nao_verificado`, `conflitante`, `vencido`. Registrar o responsável consultado quando a confirmação depender de pessoa do cliente. Uma confirmação da usuária pode resolver uma lacuna quando ela tiver autoridade/informação para isso; a aprovação estética da copy não deve ser interpretada como confirmação técnica implícita de tudo que ela contém.

## O que pode sustentar uma afirmação

- Documento atual e aplicável do cliente: escopo da oferta, operação, especificações próprias e condições informadas ali.
- Confirmação identificável do responsável da marca: questões sem documentação suficiente, conflitos e detalhes dependentes da operação real.
- Fonte primária externa: informação pública do nicho ou especificação do fabricante do produto/modelo correto. Isso não confirma que o cliente oferece aquela versão, condição ou serviço.
- Livros e aulas: técnicas editoriais. Não comprovam características do produto nem a situação comercial do cliente.
- Post de concorrente, copy anterior sem origem, resultado de busca, resumos de IA e interpretação do agente: pistas de pesquisa. Não encerram uma verificação factual.

Não ampliar o alcance da evidência: um produto ter uma função não prova benefício universal; depoimento individual não prova resultado típico; característica de uma linha não vale para todos os modelos. Preservar condições e limites que mudem a interpretação.

## Perguntar sem transformar o cliente em redator

Primeiro buscar nos materiais disponíveis. Depois reunir somente as lacunas relevantes: afirmação pretendida, informação encontrada, dúvida específica e quem pode resolver. Exemplo de pergunta operacional: “O material descreve instalação, mas não informa se ela está incluída na compra. Podemos afirmar que está incluída? Para quais produtos e regiões?”

Não exigir que o cliente formule estratégia, encontre pauta ou escreva roteiro. Perguntas técnicas são pontuais e reaproveitáveis. Não criar uma nova aprovação obrigatória para toda peça: confirmar no onboarding e consultar de novo quando mudar o produto/condição ou surgir uma lacuna real.

## Enquanto falta resposta

Uma lacuna bloqueia a afirmação ou a pauta que depende dela, não todo o calendário. É possível continuar uma peça sobre processo documentado, dúvida comum verificável ou outra oferta conhecida. Não substituir o dado ausente por uma promessa mais vaga que continue insinuando o mesmo resultado.

Antes de pedir aprovação da copy, a revisão identifica todas as afirmações verificáveis em criativo, legenda e roteiro, inclusive promessas implícitas. Cada uma aponta para fato e fonte. Marcar `alegacoes_revisadas=true` só após essa leitura; lista vazia só é aceitável com justificativa de que não há afirmação factual verificável na peça. A lista não é prova automática de que o agente conseguiu identificar todas as alegações.

Se a versão mudar, revisar a cobertura novamente. Conflitos, evidência vencida e generalização sem suporte voltam à pesquisa/validação, nunca são resolvidos pela força da redação.

## Campos do registro estruturado

`conhecimento_cliente.fontes[]`: `id`, `tipo` (`documento_cliente`, `confirmacao_responsavel` ou `fonte_primaria_externa`), `referencia` (URL ou documento identificado), `localizador`, `trecho_original`, `consultada_em`, `escopo`; quando aplicáveis, `responsavel` e `valido_ate` com fuso.

`conhecimento_cliente.fatos[]`: `id`, `cliente_id`, `enunciado`, `escopo` (produto/modelo/unidade/condição a que se limita), `estado`, `categoria` e `fonte_id`. Usar `categoria=condicao_comercial` para preço, estoque, disponibilidade, inclusão de serviço ou condição própria da oferta.

`alegacoes[]`: `texto`, `campo` (`criativo`, `legenda` ou `roteiro`), `trecho` literal da copy, `estado=confirmada` somente depois da checagem, `fato_id`, `fonte` e `localizador`. Os estados de fato usam `confirmado`; o campo legado da alegação usa `confirmada`. O validador verifica validade declarada também em relação à data pretendida de agendamento.
