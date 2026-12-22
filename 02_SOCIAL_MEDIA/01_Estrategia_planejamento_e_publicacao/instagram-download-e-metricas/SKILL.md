---
name: instagram-download-e-metricas
description: Baixar vídeos do Instagram para arquivos locais, coletar métricas públicas de perfis e Reels e selecionar referências por sinais de desempenho. Usar para downloads, análises por período e rankings públicos; integra envio ao Drive somente quando solicitado e houver conector com escrita.
metadata:
  mcp-version: "2.0.0"
  snapshot-date: "2026-12-04"
---

# Instagram: download e métricas

Esta skill acompanha o MCP e os scripts usados no fluxo. O código está em `mcp-server/`, relativo a esta skill. Para instalação no Claude, leia [instalação](references/instalacao.md). Para parâmetros e limites, leia [funcionalidades](references/funcionalidades.md).

## Escolher o modo

- **Links de vídeos:** usar `download` do servidor `ig-download-mcp-server`, com `url` HTTPS do post/Reel e `path` absoluto. Não passar URL de perfil. Preservar arquivos existentes e entregar os caminhos retornados após conferir sua existência. Trabalhar com lotes pequenos; dois downloads independentes por vez é uma opção adequada.
- **Perfil ou posts específicos:** usar `get_profile_metrics` e `get_post_metrics`. Informar a fórmula e a origem do denominador quando calcular engajamento.
- **Views públicas:** usar `get_reel_views`. Essa ferramenta lê somente a grade inicial, até 12 Reels. Não usar essa amostra para afirmar quais são os melhores vídeos de um período completo.
- **Período e ranking:** executar os scripts de auditoria e ranking descritos na referência de funcionalidades. Fixar a data final conforme o contexto do usuário, validar a cobertura, incluir coautorias que aparecem no perfil e preservar a distinção entre contadores ausentes e zero. O critério comparável padrão é 70% do percentil de views e 30% do percentil de comentários por view; adaptar se o usuário escolher outro critério, documentando a mudança.
- **Drive:** quando solicitado, seguir [envio ao Drive](references/drive.md). Essa integração depende de ferramenta externa e não faz parte das quatro ferramentas deste MCP.

## Interpretar e entregar

Views públicas são o contador `play_count` da grade, com origem explícita; não representam alcance, pessoas únicas ou comprovação de distribuição orgânica. Curtidas ocultas ficam ausentes. Não somar views e plays quando são duas representações do mesmo contador.

A auditoria seleciona publicações pela data, mas seus contadores são acumulados até a coleta, não interações recebidas naquele mês. Uma coleta interrompida ou com datas ausentes precisa ser identificada como parcial.

Os títulos dos relatórios são descrições das legendas, não uma análise quadro a quadro nem verificação das alegações dos vídeos. Ao entregar, distinguir fatos medidos, interpretações e dados indisponíveis. Para referência criativa aprofundada, assistir aos vídeos antes de afirmar qual gancho, montagem ou fala causou o resultado.

O MCP não oferece download de fotos/carrosséis de imagem nem coleta de Insights privados. Registrar bloqueios e limites do Instagram sem contornar permissões. Não pedir senha nem expor arquivos de sessão. Para preparar esta cópia, executar o script de preparação e os testes documentados.
