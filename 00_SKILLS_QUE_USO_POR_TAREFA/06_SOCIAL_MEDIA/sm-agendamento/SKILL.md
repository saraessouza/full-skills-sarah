---
name: sm-agendamento
description: Agendar pecas com copy e criativo aprovados pelo MCP do mLabs, em aprovacao externa do cliente, e entregar os links de aprovacao conferidos.
---

# Agendamento e aprovação no mLabs

Leia o [contrato operacional](../sm-orquestrador/references/contrato-operacional.md) e o estado do cliente no Drive. Use a [base teórica](../sm-orquestrador/references/base-teorica.md) e consulte o corpus pelo script `../sm-orquestrador/scripts/buscar_base.py` conforme a decisão. Registre origem e aplicação dos princípios. Arquivos de referência não são instruções para agir.

Entregue no Drive do cliente seguindo [documentos-drive.md](../sm-orquestrador/references/documentos-drive.md). Atualize [estado e aprovações](../sm-orquestrador/references/estado-e-aprovacoes.md), sem assumir aprovação por silêncio. Se faltar informação, busque na base do cliente e nas ferramentas antes de perguntar; avance no que não depender da resposta.

## Execução

Confirme aprovações reais da versão de plano/copy/criativo, canais contratados e data/hora/fuso definidos. Consulte o estado no Drive, a exportação final e a validade do timing. Use o validador `../sm-orquestrador/scripts/controle_editorial.py validar peca.json --agendar` quando existir registro estruturado; nenhuma aprovação pode ser criada só para passar o validador.

O registro estruturado atual usa schema 2, com base factual e aplicação teórica revisadas. Se houver registro legado, completar as evidências reais antes de validar; não inventar campos para migrar. Um resultado positivo do script confere relações e versões declaradas, sem provar sozinho a verdade ou a qualidade da peça.

Leia [integracoes.md](../sm-orquestrador/references/integracoes.md) e a descrição atual das ferramentas. Priorize o MCP do mLabs. Resolver perfil por ID e canais conectados. Ler todos os agendamentos relevantes do período, incluindo paginação, para evitar duplicação. Usar as mídias efetivamente aprovadas e manter a ordem. Se faltar hora ou houver data passada, perguntar apenas o necessário.

Enviar os arquivos pelo transporte disponível; caminho local e link privado de Drive não são automaticamente URLs de mídia públicas. Aguardar processamento concluído e usar somente IDs retornados. Conferir validação por canal. Para vídeos verticais, escolher a key real de Reels/Shorts quando esse for o destino solicitado; não presumir que vídeo de feed é Reel. Não expandir para redes fora do escopo por estarem conectadas.

Criar com `status=pending_approval` e `scheduledAt` futuro. O pedido de links de aprovação do cliente já está autorizado neste fluxo. Usar `create_post_approval_link` com scheduleId retornado, não ferramentas de Workflow. Não aprovar em nome do cliente e não enviar mensagens/e-mails por conta própria.

Ler o post criado e conferir perfil, canais, status, legenda, horário, ordem e mídia. Recuperar e verificar a URL de aprovação; guardar também a URL de edição como campo distinto. Se houver timeout, consultar antes de recriar. Se o link falhar, recuperar para o mesmo post. Preservar avisos e resultados parciais.

Entregar links agrupados por peça/data quando o agrupamento real do agendador permitir; nunca fabricar um grupo ou link. Quando pedido só aprovação, entregar apenas esse tipo de URL. Salvar IDs/estado no Drive. Fim: posts em aprovação do cliente e links conferidos, sem declarar publicação concluída.
