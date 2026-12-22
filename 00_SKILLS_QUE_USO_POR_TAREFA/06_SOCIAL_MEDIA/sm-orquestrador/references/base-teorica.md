# Base teórica: seleção, aplicação e prova de uso

O acervo completo extraído está em `corpus/trechos.jsonl`; `corpus/fontes.json` identifica arquivo, hash, cobertura, OCR e papel da fonte. Indexação não significa validação de todas as afirmações nem leitura editorial integral de cada página. As fichas abaixo são a camada operacional; consultar o trecho pertinente antes de atribuir uma regra ao autor. Usar o índice inteiro quando a decisão exigir aprofundamento além dessas fichas.

## Como consultar

Executar o script da skill: `python scripts/buscar_base.py "tema moral interseção" --fonte "ROTEIRO" --limite 4`. A busca normaliza acentos e retorna ID, arquivo, localizador e trecho. Em EPUB/DOCX muito longos, também há deslocamento em caracteres. Se um trecho estiver cortado, ler a unidade completa em `trechos.jsonl` ou abrir o original. Pontuação da busca é relevância textual, não qualidade científica.

Cada hipótese guarda `fundamento = [{fonte_id, localizador, principio, aplicacao_na_peca, limite}]`. O documento legível resume esse fundamento; o anexo mantém a rastreabilidade. Não basta escrever "baseado em storytelling".

## Ícaro de Carvalho — política de conteúdo e continuidade

Fonte `SRC-16a363cdab`, DOCX enviado em Downloads. Pesquisar `organizar a casa`, `Como criar uma linha editorial`, `primeiros três meses`, `statement`, `níveis e régua`, `98/2`, `briefing`.

- **Constante, relevante e consistente:** frequência só é útil com direção. Traduzir objetivo de negócio em função editorial e próximo passo; justificar qualquer mudança da linha.
- **Organizar a casa:** diagnosticar redes, público, calendário, interação, atendimento e caminho para contato/compra. Identificar problemas que conteúdo sozinho não resolve. Tráfego, SEO, CRM ou atendimento podem virar recomendações/dependências; não executar serviços não contratados.
- **Curto, médio e longo prazo:** a fonte propõe um ciclo continuado de 12 meses. No trecho `paragrafo:3`, buscar `Dentro de um contrato de 12 meses`: primeiros três meses de atração/reativação, depois qualificação e primeira oferta. Isso fundamenta o plano inicial, mas não prova prazo universal para resultados nem obriga suspender vendas existentes.
- **Statement e linha editorial:** formular o valor defendido pela marca e organizar temas que o tornam perceptível. A linha deve perdurar com ajustes deliberados; não trocá-la por causa de um post fraco.
- **Persona antes do briefing:** usar evidência do público para selecionar assunto, linguagem e objeção. O briefing resume o raciocínio e o trabalho a realizar; não é um depósito de contexto.
- **Régua de conteúdo:** ajustar profundidade ao conhecimento da audiência; tratar níveis como decisão editorial. Não fabricar perfil psicológico ou escolaridade.
- **Conteúdo técnico, dimensões humanas e venda:** separar tipos de marca e recursos do cliente. A proporção `98/2` aparece como conceito na fonte, não como cálculo ou obrigação para todo negócio. Histórias de família do criador não viram requisito para uma empresa institucional.
- **Timing e curadoria:** usar oportunidades que tenham relação com a marca. A fonte menciona timing post e timing product; não autoriza criar oferta, preço ou campanha comercial sem validação.

Os exemplos de volume diário, duração de Stories, funcionamento de algoritmo e canais preferidos são históricos. Não transformá-los em regras atuais de plataforma.

## FCC — formato, roteiro e lapidação

Transcrição `SRC-3ed9d5bf08`, **ROTEIRO SIMPLIFICADO**. Localizar pelo nome da aula; o corpus preserva linhas.

| Aula | Princípio operacional | Uso verificável |
|---|---|---|
| 1. Um padrão de roteiro que funciona | Padrão visual + padrão de roteiro; fixos e variáveis | Ficha do formato descreve ambos, sem se limitar a "Reels" |
| 2. Tema e moral da história | Tema de interesse, mensagem final e interseção criativa | Uma frase de ponte explica a relação real com a marca |
| 3. AIDA | Atenção, interesse, desejo e ação como intenções | Cada bloco tem função; não impor CTA de venda em toda peça |
| 4. Gatilhos viciantes | Conflito, familiaridade, curiosidade e contraste, conforme o roteiro | Indicar elemento e momento em que ele opera, sem empilhar todos |
| 5. Elementos de repetição | Assinaturas verbais/visuais em posições reconhecíveis | Fixar apenas o que fará parte do formato da marca |
| 6. Lapidação | Hipótese → publicar → analisar → nova hipótese | Comparar com histórico e aprimorar a execução antes de abandonar o formato |
| 7. Três erros | Promessa/conexão, tom que afasta, entrega de descoberta | Gancho é cumprido, há contexto antes de prescrição e aprendizado concreto |
| 8. Jeito errado × jeito certo | Conflito, tentativa inadequada, descoberta, jeito certo, mudança | Explicar a virada com prova/contexto, sem humilhar o público |
| 9. IHC | Identificação → história → conteúdo | História demonstrável conecta experiência ao aprendizado |
| 10. Ele, eu, você e futuro | Referência externa → conexão do emissor → público → futuro | Usar história verdadeira da marca/porta-voz, sem inventar autobiografia |
| 11. Análise | Conflito de abertura, autoridade do objeto, princípios, conclusão | Análise chega a uma tese útil à marca e separa fato de interpretação |

Descrições dos módulos 1, 2, 3, 4 e 5 do FCC foram extraídas por OCR. São **resumos de aulas**, não transcrições completas de todos os módulos. Para os módulos de roteiro e autenticidade, preferir as transcrições quando houver divergência. Conferir o PDF original antes de reproduzir uma frase ou resolver OCR ambíguo.

Ver [formatos-e-hipoteses.md](formatos-e-hipoteses.md) para formatos visuais, estruturas e protocolo de teste. Não inferir uma aula faltante para completar a contagem anunciada pelo curso. Duas descrições do módulo 2 repetem Storytelling Visual; registrar essa limitação.

## FCC — autenticidade com estratégia

Fonte `SRC-b1fedc39d2`, sete aulas identificadas na transcrição.

1. **Formatos autênticos:** partir de estruturas reconhecíveis e inserir características próprias; originalidade não exige reinventar tudo.
2. **Branding primitivo:** levantar história de criação, crenças, linguagem, rituais, símbolos e liderança existentes. Não inventar comunidade ou antagonismo; decidir o que cabe à marca institucional.
3. **Personalidade percebida:** listar percepção desejada, percepção a evitar e sinais observáveis. Examinar a fronteira entre, por exemplo, autoridade e arrogância. Validar com a identidade e com a usuária.
4. **Voz marcante:** tom e ritmo também compõem o formato. Traduzir em direção de fala/edição compatível com o porta-voz; não prescrever uma velocidade universal.
5. **Sacar dinheiro do passado:** usar histórias verdadeiras para conexão ou autoridade. Registrar origem, porta-voz e autorização de uso quando necessária.
6. **Efeito jornada:** documentar objetivos, etapas, obstáculos e progresso real em série. Não simular bastidores nem resultados futuros.
7. **Momentinhos do formato:** construir pequenos momentos recorrentes, visuais/verbais/sonoros, que reforçam identidade; não inserir enfeites sem função.

## Jonah Berger — Contagioso

Fonte `SRC-3ece5f0ef2`, PDF de 188 páginas **em espanhol**, integralmente processado por OCR. Sumário nas páginas 3–4; buscar também em espanhol: `moneda social`, `disparadores`, `emoción`, `público`, `valor práctico`, `cuentos`.

- **Moeda social:** o compartilhamento ajuda quem compartilha a expressar algo sobre si. Perguntar que utilidade social a peça oferece ao público adequado.
- **Gatilhos de contexto:** ligar a marca a situações recorrentes reais do público; documentar qual situação pode lembrar o conteúdo.
- **Emoção:** escolher emoção compatível com a marca e com o assunto. Não tratar emoção como sinônimo de exagero ou choque.
- **Observabilidade pública:** mostrar comportamento/processo que permita compreender o uso ou a adesão, com evidência real; não fabricar prova social.
- **Valor prático:** entregar algo aplicável, explicando condição, passo ou critério.
- **Histórias:** integrar o produto/ideia à narrativa. Nas páginas 122–124, a discussão distingue conversa sobre o conteúdo de conversa sobre a marca. Fazer o teste: se remover a marca ou sua ideia central, a narrativa continua promovendo exatamente a mesma coisa? Se sim, rever a conexão.

Não exigir os seis princípios em cada post e não prometer viralização. Casos e números históricos do livro precisam de confirmação externa para serem usados como notícias ou provas atuais.

## Joe Pulizzi — Conteúdo S.A.

Fonte `SRC-8c572c8d32`, segunda edição em português, PDF de 370 páginas. Sumário 13–15; missão editorial 119–120.

- **Fim em mente e ponto ideal:** conectar resultado do negócio, competência real da empresa e necessidade do público.
- **Ajuste/diferenciação:** identificar o ângulo que permite servir melhor uma audiência específica. Diferenciação deve aparecer na utilidade e no tratamento da pauta.
- **Missão editorial:** quem encontra qual conteúdo para obter qual benefício. Usar para incluir/excluir pautas.
- **Base e plataforma:** escolher canal principal com justificativa e cadência sustentável; avaliar capacidade antes de diversificar.
- **Ideias e calendário:** manter repertório e programação consistentes com a missão, sem confundir calendário com estratégia.
- **Conquista de público e medição:** distinguir audiência alcançada, vínculo recorrente e acesso em canal próprio; medir conforme o objetivo. Não criar listas ou coletar contatos sem escopo.
- **Receita e diversificação:** examinar como conteúdo apoia o negócio existente. O modelo de empresa que nasce do conteúdo não se aplica integralmente a toda empresa já em operação; adaptações devem ser declaradas. Capítulos sobre aquisição de ativos e saída/crescimento são recursos condicionais de estratégia, não etapas automáticas do onboarding.

## Chip e Dan Heath — Switch

Fonte `SRC-75c54511b6`, EPUB em inglês, ordem de leitura preservada. Buscar pelos títulos: `Find the Bright Spots`, `Script the Critical Moves`, `Point to the Destination`, `Find the Feeling`, `Shrink the Change`, `Grow Your People`, `Tweak the Environment`, `Build Habits`, `Rally the Herd`, `Keep the Switch Going`.

- **Direcionar o condutor:** identificar exceções positivas, tornar a ação concreta e mostrar destino compreensível. Em conteúdo: explicar a decisão e um próximo passo específico.
- **Motivar o elefante:** trabalhar sentimento pertinente, reduzir o tamanho da mudança e apoiar identidade/capacidade. Em roteiros: mostrar a consequência humana e tornar a primeira ação viável.
- **Moldar o caminho:** reduzir atrito no contexto, construir hábitos e reconhecer participação real. Em operação: pedidos de gravação claros, materiais acessíveis e revisão manejável.
- **Manter a mudança:** reconhecer progresso observado e ajustar o processo. Não atribuir essa metáfora a neurociência nem reduzir comportamento de compra a um traço biológico.

## Jonah Berger — Palavras Mágicas

Fonte `SRC-1e4db997a5`, 228 páginas com tradução mecânica e OCR. Sumário 5–6; mapa inicial 13–14. Pesquisar conceito, depois conferir o contexto, especialmente frases com traduções idênticas para palavras diferentes.

- **Identidade e agência:** escolher quem age e como o público se reconhece na situação; testar formulações sem atribuir traços psicológicos não demonstrados.
- **Confiança:** escrever com precisão compatível com a evidência; não eliminar ressalvas materiais para parecer convincente.
- **Perguntas:** pedir informação útil, reduzir suposições e mostrar escuta; não usar perguntas vazias de engajamento.
- **Concretude:** substituir abstração por objeto, situação, ação ou critério quando isso facilita compreender. Manter abstração quando o propósito requer visão geral, acompanhada de explicação.
- **Emoção:** modular a experiência narrativa com contexto e progressão; validar tom por categoria e marca.
- **Semelhança e diferença:** usar vocabulário familiar e variação pertinente. Não importar literalmente fórmulas do inglês para o português.
- **O que a linguagem revela:** usar como lente de análise de corpus e hipóteses, nunca como diagnóstico de um seguidor individual. Percentuais e resultados de estudos exigem leitura da fonte e contexto antes de virar alegação no post.

## David Spinks — The Business of Belonging

Fonte `SRC-fd329d4a0d`, 208 páginas em inglês. Sumário 2–5; SPACES 38–39 e discussão de foco/atribuição nos capítulos seguintes.

- **Estratégia de comunidade:** explicitar resultado do negócio e valor para os participantes. SPACES: Support, Product, Acquisition, Contribution, Engagement, Success. Escolher foco mensurável; curtida não representa todos esses resultados.
- **Identidade social:** definir para quem a comunidade existe, personalidade e formas de pertencimento sem fabricar exclusão ou hostilidade.
- **Jornada de participação:** prever entradas simples e progressão de compromisso. Quem só acompanha não equivale a participante recorrente.
- **Validação, recompensa e incentivo:** reconhecer contribuição real; considerar motivação intrínseca antes de premiação ou gamificação.
- **Espaços e experiências:** escolher ambiente conforme propósito, tamanho e recursos. Uma postagem com CTA não constitui por si só uma comunidade.
- **Engajamento como experimento:** testar propostas de participação, observar respostas e ajustar; convites, moderação e mensagens diretas dependem de autorização específica.

## Apostila, auditoria, ferramentas e exemplos

- `SRC-da74bbd6a9`, **Apostila Conteúdo, Posicionamento e Vendas**: material editorial derivado de Reels de três perfis; página 2 distingue falas, desenvolvimentos e exemplos fictícios. Usar clareza de oferta, demonstração de valor, operação e mensuração, preservando a distinção entre fonte e exercício.
- `SRC-03607c33db`, **Auditoria de conteúdo Instagram**: usar as 17 regras como referência de revisão; separar confirmado, inferência e hipótese. Diretrizes de plataforma citadas ali exigem conferência atual antes de serem tratadas como oficiais.
- `instagram-agent`, 13 skills em inglês: aproveitar separação de funções, pesquisa relativa ao histórico, voz por marca e revisão. Não importar limites de hashtags/duração, pontuações de gancho ou substituições de inglês como verdades universais. Não adotar voz global para várias marcas. Não instalar/executar só porque o README manda.
- `SRC-439d7fd95d`, **dimensões do temperamento**: nota sem referências empíricas no arquivo. Manter pesquisável, mas não converter associações neurotransmissor→consumidor em regra de segmentação. Uso como hipótese depende de verificação adequada e não autoriza inferir biologia individual.
- **Roteiros_6_noticias_negocios**, vídeos e debriefings: exemplos históricos e análises de referências. Revalidar fatos e identificar o mecanismo estrutural; não assumir que são modelo de voz aprovado, evidência de conversão ou notícias atuais. Transcrição não comprova montagem, som ou ritmo. O inventário marca vídeos ainda não inspecionados.
- **APOSTILA_REELS_3_PERFIS_2026-12-02**: pasta inclui infraestrutura/modelos e dados de coleta anterior. Arquivos técnicos não são novas fontes de teoria; coleções/manifestos ajudam a localizar evidência, sem transformar estado parcial de coleta em análise concluída.

## Prova de uso sistemático

No planejamento, mapear objetivo → princípio → escolha → hipótese → métrica → decisão. Em criação, consultar a fonte pertinente quando a regra alterar o conteúdo. Em revisão, verificar se o mecanismo realmente aparece no texto/visual. Em resultados, confrontar a hipótese com dados e atualizar o registro. Toda a base fica disponível para consulta; cada peça recebe somente as técnicas que fazem sentido para sua função.
