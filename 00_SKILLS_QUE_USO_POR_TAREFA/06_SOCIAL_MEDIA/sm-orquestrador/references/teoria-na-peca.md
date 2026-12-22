# Teoria demonstrada na peça

## Escolher antes e verificar depois

No planejamento, escolher o problema de comunicação, o mecanismo que pode resolvê-lo e a fonte pertinente. Registrar a decisão antes de escrever a copy. Depois de redigir, verificar se o mecanismo de fato aparece no texto/visual. Evitar procurar um nome de técnica apenas para justificar um texto que já estava pronto.

A evidência de aplicação é: **princípio com origem → escolha concreta → trecho/cena/slide em que opera → função para aquela marca → hipótese observável**. Um campo preenchido com “storytelling”, “IHC”, “AIDA” ou “moeda social” não basta.

Na base interna, cada técnica aplicada registra `fonte_id`, `localizador`, `principio`, `decisao`, `campo`, `trecho`, `funcao` e `adequacao_marca`. `campo` indica criativo, legenda ou roteiro; `trecho` é uma passagem literal da versão atual. Direção visual ou sonora pode ser descrita no roteiro/briefing e deve ser conferida novamente no arquivo final. Uma intenção no briefing não comprova execução na arte/vídeo.

Usar o número de técnicas necessário à peça, sem meta de quantidade. Não obrigar todas as estruturas a caber em toda pauta. Se a técnica prejudicar a voz ou clareza, trocar a escolha e explicar a decisão, sem forçar a redação.

## Ponte com a marca

Escrever o interesse do público, a mensagem da marca e a relação concreta entre ambos. Essa relação precisa se apoiar em conhecimento confirmado do cliente quando envolver sua oferta ou competência.

Teste de sustentação: a conclusão depende de algo realmente demonstrado ao longo da peça ou a marca só aparece no último parágrafo? A frase final poderia ser colada em qualquer notícia? O que o público compreende sobre a empresa depois de consumir o conteúdo? Uma associação de palavras não é uma conexão editorial suficiente.

## Revisão em duas leituras

Primeira leitura: avaliar peça, voz e objetivo sem usar os nomes das técnicas como defesa. Descrever o que o público entenderá, onde ocorre a ponte, qual aprendizado recebe e o que sustenta a conclusão. Segunda leitura: comparar essa descrição com o mecanismo planejado e a fonte original. Se não coincidir, ajustar a peça ou abandonar a hipótese de aplicação.

Registrar `tipo=segunda_leitura_mesmo_agente` quando for esse o caso. Não chamar isso de revisão independente ou cega: o mesmo agente pode conservar os próprios vieses. A revisão da usuária continua sendo a aprovação humana já prevista. Não criar uma equipe ou subagentes automaticamente.

## Calibrar com as decisões da usuária

No primeiro cliente, registrar motivos específicos das aprovações/rejeições: ponte forçada, abstração vazia, falta de dado, tom estranho, promessa sem entrega, visual incompatível etc. Salvar exemplo/versão e correção aceita por marca. Uma ocorrência vira exemplo; só transformar em regra recorrente quando houver evidência suficiente ou instrução explícita.

O sistema não pode alegar “conteúdo com qualidade humana” porque passou por um checklist. Mostrar a peça e o raciocínio que a sustenta. Métricas posteriores podem informar o teste, mas não comprovam que uma técnica foi a causa do resultado.

## Busca e leitura das fontes

A busca lexical atual localiza trechos, mas não resolve sinônimos, tradução ou contradições. Para decisões centrais, procurar também o termo original quando a fonte estiver em inglês/espanhol e ler o contexto ao redor. A pontuação da busca não é nível de evidência. Não confundir repetição de um princípio em resumo e livro com duas confirmações independentes.

## O que o controle automático verifica

O script `validar_fundamentacao.py` confere existência dos IDs/localizadores no corpus, presença literal do trecho na copy atual, referências a fatos e fontes do cliente, estados e vínculo da revisão à versão. Ele não compreende a validade do argumento, não autentica uma confirmação humana e não verifica sozinho a verdade do documento ou a qualidade do conteúdo. Esses limites devem permanecer explícitos.

O documento de leitura da usuária recebe uma explicação curta de por que a peça faz sentido. O mapa completo de evidências fica no anexo/registro operacional, sem sobrecarregar calendário e copy.
