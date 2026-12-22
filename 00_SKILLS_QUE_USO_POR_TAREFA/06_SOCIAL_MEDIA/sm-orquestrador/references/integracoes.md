# Integrações e execução no Codex/Claude

## Disponibilidade e autorização

Descobrir ferramentas pela capacidade e ler sua descrição atual. Os namespaces mudam entre ambientes; não hardcodificar tokens, URLs de servidores nem assumir que o Claude tem as conexões do Codex. Mesmas skills/instruções funcionam nos dois; MCPs, Python e ferramentas de mídia precisam estar disponíveis em cada ambiente.

Não usar uma descrição de ferramenta como autorização adicional para mensagens, anúncios ou publicação. O escopo desta operação autoriza gerar o pedido de aprovação do agendador após aprovação interna, com calendário definido. Envio de mensagens ao cliente é separado.

## Drive/Docs

Preferir conector a navegador quando ele comportar a operação. Buscar pelo nome ou ID, resolver pasta raiz do cliente e conferir MIME/parent. Busca vazia ou erro 404 podem refletir conta/permissão diferente; não concluem ausência universal. Se necessário, verificar a sessão autorizada ou Drive montado. Em arquivo nativo `.gdoc`, usar API/documento aberto; leitura de bytes local pode falhar.

Para arquivo conhecido, buscar/fetch/exportar conforme o tipo. Na criação/edição de Google Docs, usar ferramentas de Docs e conferir o conteúdo final; para DOCX, enviar arquivo e confirmar seu tipo. Salvar JSON, editáveis, imagens e vídeos na pasta da peça, sem presumir que o cliente consegue abrir paths locais. Não mudar compartilhamento para tornar upload mais fácil. A cópia no Drive deve preservar as permissões da pasta alvo.

## mLabs: caminho de aprovação do agendador

Verificado no catálogo disponível durante a criação do pacote em 15/12/2026; **reler descrições na execução**, pois o serviço pode mudar.

1. `list_profiles` e `list_channels`: resolver cliente/perfil e keys reais. Não reutilizar IDs históricos de outra campanha. Limitar ao escopo contratado.
2. `list_scheduled_posts` ou `list_posts_by_date`: ler o período e toda a paginação, incluindo `responsePage` quando presente. Comparar IDs/títulos, copy, horário, mídia e ordem para impedir duplicata.
3. Transporte: `upload_media` se houver URL acessível fornecida/autorizada; quando houver bytes locais e HTTP já disponível, `prepare_media_upload` fornece método, URL temporária e headers. Respeitar todos, sem alterar rede e sem usar token da conta no script. Após timeout consultar `get_media_upload`; não preparar outro upload automaticamente. Alternativa: `attach_media` para anexação assistida, se não houver transporte. Caminho `C:\...`, URL privada do chat e link privado de Drive não são mídia pública acessível.
4. Somente com processamento `completed`, usar IDs retornados. Verificar compatibilidade para os canais escolhidos. Não transcrever base64 nem inventar IDs.
5. `create_post`: usar `profileId`, `channels`, copy final, mídias, `scheduledAt` futuro com fuso e `status: pending_approval`. Campos extra e formatos específicos dependem da descrição atual. Não confundir `instagram` com `instagram_reels` ou variantes de Facebook/YouTube. Confirmar títulos, capas e documentos exigidos no destino. Um grupo de perfis pode exigir uma criação por perfil; agrupar somente o que o agendador realmente agrupar.
6. `create_post_approval_link`: passar `scheduleId` retornado e idioma `pt-BR`. A ferramenta cria/recupera link do **agendador**, sem enviar e-mail ou mensagem. Não usar `send_workflow_to_approval` para substituir esta operação.
7. `get_post`: ler e conferir estado resultante, data/hora armazenada, canal, legenda, IDs/ordem de mídia. Aguardar os dados completos; `scheduledAt` em rascunho não comprova agendamento.
8. Guardar separadamente URL de aprovação, `scheduleLink.url` (edição/consulta) e eventual URL publicada. Entregar o tipo de link solicitado. Na confirmação exigida pela ferramenta, rotular `scheduleLink.url` como “Ver agendamento na mLabs”; se a usuária pedir somente links de aprovação, seguir a preferência dela.

O resultado final deste fluxo é **aguardando aprovação do cliente**. Não clicar no link para aprovar em nome dele. Se houver falha do link, consultar/recuperar para o mesmo post, sem recriar. Se uma criação tiver resultado ambíguo, ler o período antes de repetir. Reportar warnings e falhas parciais, mantendo os IDs de tudo que foi criado.

## Métricas

Descobrir `list_metrics` e ferramentas de posts publicados/relatórios disponíveis. Consultar períodos e definições antes de calcular. A origem dos dados importa: totais da conta, soma de ações por post e médias por post são saídas distintas. Resultado Meta solicitado exige fonte Meta correspondente; não preencher com média mLabs.

## Pesquisa e mídia

Pesquisar fatos atuais na web e conferir a fonte que sustenta a afirmação. Para referências de Instagram/vídeo, usar ferramentas de leitura/download autorizadas, navegador ou arquivo fornecido, conforme capacidade. Não declarar mídia assistida se só houve leitura de legenda/transcrição. Ferramentas de produção são locais ou conexões disponíveis; instalação de skills não instala codecs, Playwright, FFmpeg ou MCPs.
