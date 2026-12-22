# Funcionalidades da cópia atual

## Ferramentas MCP

| Ferramenta | Parâmetros | Resultado e limite |
|---|---|---|
| `download` | `url`, `path` absoluto | Vídeos de links individuais; verifica tamanho, duração, dimensões e áudio. Não substitui arquivos anteriores. |
| `get_profile_metrics` | `profile`, `sample_size` 0–25, `export_path` opcional | Seguidores, seguindo, quantidade de posts se disponível e amostra de interações. |
| `get_post_metrics` | `urls` 1–10, `followers` opcional, `export_path` opcional | Curtidas, comentários, contadores disponíveis de vídeo e engajamento por seguidores. Funciona também para métricas de fotos e carrosséis. |
| `get_reel_views` | `profile`, `sample_size` 1–12, `export_path` opcional | Views, curtidas e comentários da grade pública inicial. Inclui coautorias presentes nessa grade. Não cobre um período inteiro. |

O download usa yt-dlp e valida com FFprobe. O padrão do downloader tem timeout de 150 segundos; se houver falha, o MCP retorna erro. Caminhos longos/sincronizados podem exigir baixar primeiro em um diretório local simples e depois copiar, conferindo a cópia.

Os parâmetros completos também estão no catálogo do servidor e no `README.md` original em `mcp-server/`. Esse README é preservado como parte do snapshot; suas URLs são exemplos públicos de teste.

## Coleta por período e coautorias

Estes são scripts auxiliares; precisam de terminal/execução local além do MCP. Partindo de `mcp-server/`, no Windows:

```powershell
./.venv/Scripts/python.exe scripts/audit-public-reels.py USUARIO DIRETORIO_ABSOLUTO --end-date AAAA-MM-DD --days 90
./.venv/Scripts/python.exe scripts/rank-public-reels.py DIRETORIO_ABSOLUTO --display-name "Nome do perfil"
```

Substituir os argumentos de exemplo pelos valores do pedido. A data final é obrigatória. A janela inclui esse dia, em America/Sao_Paulo, até o horário observado da coleta. O parâmetro `--days` aceita 1–366.

A auditoria percorre a grade pública por cursor, coleta datas e contadores, inclui vídeos em coautoria mesmo que tenham outro publicador original, grava checkpoints JSONL e encerra após atravessar a data inicial ou esgotar a fonte. A retomada reaproveita metadados e recalcula a pertinência à janela. Há um limite de 250 páginas; erro de acesso ou limite do Instagram não significa cobertura completa.

Antes de usar o ranking, verificar em `dados_publicos.json`:

- `pagination_complete_for_period` verdadeiro;
- `undated` e eventuais falhas identificados;
- quantidade de vídeos únicos e de coautorias;
- início e fim da janela corretos.

## Ranking e exportações

O critério atual combina **70% do percentil de views + 30% do percentil de comentários/views**. É um critério desta análise, não uma métrica oficial ou previsão de viralização. Curtidas entram na taxa pública adicional quando estão disponíveis, mas não alteram a base comum do score.

Fórmulas adicionais:

- Interações públicas: `curtidas + comentários`.
- Engajamento por seguidores: `interações / seguidores informados ou coletados × 100`.
- Engajamento público por views: `interações / views × 100`.
- Comentários por mil views: `comentários / views × 1000`.
- Desvio de views: `views do vídeo / mediana de views do período`.

Saídas: `ranking_completo.csv`, `top10_sinais_virais.csv`, `top10_sinais_virais.json`, `metodologia_e_cobertura.json`, `metricas_N_reels.json` e `TOP10_NOME.md`. A coluna de coautoria fica preservada. O ranking exige pelo menos dez vídeos comparáveis; não inventar itens para preencher dez.

Para títulos descritivos, criar um JSON de `shortcode` para título e passar `--titles-json CAMINHO_JSON` ao ranking. Não transformar as alegações das legendas em fatos verificados. Os CSVs usam UTF-8 com BOM.

## Limites de interpretação

Contadores ausentes ou ocultos são `null`, não zero. Likes e visibilidade de views são checados separadamente. O contador da grade é `play_count`, mantido com origem explícita. Não somar o mesmo valor apresentado em `views` e `plays`.

Os dados não incluem alcance, pessoas únicas, salvamentos, compartilhamentos, retenção, tempo assistido, seguidores históricos ou separação entre tráfego orgânico e pago. Vídeos antigos tiveram mais tempo de exposição. A amostra inicial de 12 e os contadores acumulados não medem interações recebidas durante um mês.

O pacote não baixa fotos ou todos os itens de qualquer carrossel. Stories podem falhar conforme o acesso da fonte. Bloqueios, remoções e mudanças do Instagram podem interromper extração. Sessões opcionais só devem vir do próprio usuário autorizado; não acompanham este pacote.
