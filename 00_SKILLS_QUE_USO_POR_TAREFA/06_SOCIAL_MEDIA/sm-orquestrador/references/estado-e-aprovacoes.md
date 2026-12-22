# Estado, continuidade e integridade

## Fonte de verdade

Reutilizar a organização existente no Drive. Se faltar estrutura, criar dentro da raiz confirmada: `00 Contexto`, `01 Estratégia`, `02 Conteúdo/AAAA-MM`, `03 Resultados`. A pasta do mês contém documento editorial e subpastas de peças com fontes editáveis e exportações finais. O registro operacional pode ficar em `00 Contexto/estado-social-media.json` com versão legível resumida no documento de acompanhamento.

Nunca guardar os dados de todos os clientes em uma voz global compartilhada. Cada marca tem cadastro, fontes, estilo, formatos, hipóteses e aprovações próprios. Cache local é permitido para produção, mas deve apontar a raiz/IDs e ser reconciliado antes de continuar em outro chat.

## Registro do cliente

Manter: `cliente_id`, nome público, raiz e IDs do Drive, links dos documentos, redes/canais contratados, perfil mLabs resolvido, fuso, volume contratado, capacidade de produção, porta-vozes, datas importantes, etapa, pendências críticas, decisão atual, próxima ação e data da última leitura.

Cada fato da marca tem origem (documento/página, URL, trecho de briefing ou confirmação da usuária), status e validade quando aplicável. Os dados pessoais que a marca não autorizou usar em público ficam fora dos criativos.

No schema 2, manter `conhecimento_cliente` e `fundamentacao` conforme [conhecimento-do-cliente.md](conhecimento-do-cliente.md) e [teoria-na-peca.md](teoria-na-peca.md). A assinatura da copy também inclui as evidências e a aplicação declarada; mudar essas informações exige conferir a versão. O campo `fundamentacao.revisao` fica fora da própria assinatura para evitar dependência circular e aponta para o hash calculado depois da revisão. Não migrar registros antigos preenchendo confirmações ou fontes presumidas.

## Registro da peça

Usar IDs estáveis, por exemplo `CLIENTE-2027-01-P01`. Campos do esquema em `assets/peca.modelo.json`:

- `plano`: objetivo, pilar, público, mensagem, próxima ação e contexto aprovado.
- `formato`: suporte de publicação, visual, estrutura narrativa, fixos/variáveis, referência com URL e inspeção, adaptação à marca.
- `hipotese`: pergunta, mecanismo, fundamento com origem, alternativa preterida, métrica principal, comparação, janela, limites e decisão prevista.
- `copy`: texto integral por slide ou bloco, legenda e roteiro quando aplicável.
- `alegacoes`: texto factual, origem, localizador, estado de confirmação e validação do especialista quando necessária.
- `timing`: evento, data do evento, consulta, validade, ponte com a marca e fonte.
- `criativos`: arquivos na ordem, hashes, links no Drive e referências da exportação inspecionada.
- revisões e aprovações por versão; agendamento com perfil, canais, data/hora/fuso, IDs, estado lido e URLs retornadas.

## Estados e gates

`diagnostico` → `plano_em_revisao` → `plano_aprovado` → `copy_em_revisao` → `copy_aprovada` → `aguardando_insumos` ou `producao` → `criativo_em_revisao` → `criativo_aprovado` → `agendamento_pendente_cliente` → `cliente_aprovou` → `publicado` → `mensurado`.

Registrar apenas os estados observados; nunca preencher os últimos por expectativa. Uma peça pode voltar à revisão sem apagar o histórico.

`controle_editorial.py` calcula hashes encadeados: plano inclui formato e hipótese; copy inclui hash do plano; criativo inclui arquivos na ordem e hash da copy. Assim, mudança de plano invalida as aprovações posteriores. A revisão visual deve apontar os mesmos bytes que a usuária aprovou. Mudança de capa, texto, mídia ou ordem exige nova avaliação da parte afetada. Mudança apenas de data/hora deve ser confrontada com a autorização de calendário e a validade do timing.

Para registrar aprovação, usar `registrar-aprovacao arquivo.json copy --por "usuária" --evidencia "mensagem ou referência da conversa que aprovou a versão"`. O agente só executa após aprovação humana real. O comando registra evidência declarada; não autentica a identidade de quem aprovou e não deve ser apresentado como sistema antifraude.

## Concorrência, falha e retomada

Ler a revisão atual do arquivo antes de sobrescrever no Drive. Se outro agente/pessoa mudou o documento, reconciliar as diferenças; não apagar aprovações ou alterações alheias. Não manter dois processos de agendamento para a mesma peça. Após timeout de uma criação no mLabs, consultar o período/perfil e identificar a peça antes de tentar novamente.

Salvar uma nota de retomada curta: última etapa concluída, links/versões, o que está aprovado, bloqueios e próxima ação autorizada. Não é preciso reler o chat inteiro se o estado confiável estiver disponível. Nunca armazenar senhas ou tokens nesses registros.
