# Instagram Downloader & Metrics MCP 2.0.0

Servidor local JavaScript/FastMCP via **stdio**. Mantém o download de vídeos e adiciona contadores públicos de perfis e publicações, com cálculo de engajamento e exportação CSV/JSON.

## Ferramentas

| Ferramenta | Entrada | Resultado |
|---|---|---|
| `download` | `url`, `path` absoluto | Vídeos verificados com tamanho, dimensões e duração. |
| `get_profile_metrics` | `profile`: usuário ou URL; `sample_size`: 0–25, padrão 0; `export_path` opcional | Seguidores, seguindo, quantidade de posts quando disponível e amostra de interações. |
| `get_post_metrics` | `urls`: 1–10 links; `followers` opcional; `export_path` opcional | Curtidas, comentários, soma pública e taxa por publicação; cobertura e falhas individuais. Inclui fotos, Reels e carrosséis. |
| `get_reel_views` | `profile`: usuário ou URL pública; `sample_size`: 1–12; `export_path` opcional | Views, curtidas disponíveis e comentários da grade pública inicial de Reels. Sem Insights, token Graph ou propriedade da conta. |

Exemplo de extração do perfil:

```json
{"profile":"https://www.instagram.com/holanda_paes/","sample_size":12}
```

Exemplo de publicação específica:

```json
{"urls":["https://www.instagram.com/p/DgKx8EsiHTE/"],"followers":2625}
```

O valor de seguidores do exemplo é ilustrativo: consulte o perfil para obter o denominador atual. Todas as saídas incluem data de coleta. Exportações exigem diretório absoluto e preservam relatórios anteriores. CSV usa UTF-8 com BOM; células vazias representam dados indisponíveis. O JSON preserva `null`, fórmulas e limitações.

## Cálculo e interpretação

- **Interações públicas:** curtidas + comentários do post pai. Um carrossel conta como uma publicação.
- **Taxa por post:** `(curtidas + comentários) / seguidores na coleta × 100`.
- **Taxa média por post da amostra:** `soma das interações completas / (posts com contadores completos × seguidores na coleta) × 100`.
- Contadores ocultos, ausentes ou com erro ficam `null`; nunca viram zero. Posts incompletos ficam fora da soma e da média, com quantidade excluída explícita.
- Seguidores não informados ou indisponíveis impedem a taxa; os contadores continuam disponíveis.
- A amostra segue a ordem retornada pelo Instagram; posts fixados podem aparecer antes dos recentes. Não representa todo o histórico, um período completo nem uma amostra aleatória.
- São contagens acumuladas observadas na coleta. Filtrar pela data de publicação não mede interações recebidas naquele mês. O denominador não representa os seguidores históricos na publicação.
- A taxa mede ações por seguidores, e não pessoas únicas; pode ultrapassar 100%.

**Views públicas de Reels:** `get_reel_views` lê o HTML público de `instagram.com/USUARIO/reels/` sem autenticação e extrai apenas `polaris_clips_connection` do perfil solicitado. O contador `play_count` dessa grade é devolvido como `views`, com `views_field: play_count`, `views_scope: public_reels_grid` e a origem explícita. Ele também fica em `plays`; não se soma um campo ao outro. `get_post_metrics` usa automaticamente essa grade como fallback quando a resposta individual do Reel omite views.

A leitura padrão é uma amostra de até 12 Reels da primeira página; Reels fixados podem alterar a ordem. Um link antigo fora dessa grade pode ficar sem views no fallback. O contador numérico vem do JSON público, sem converter textos abreviados como “1,2 mil” em números supostamente exatos. A interface com login e o HTML público podem retornar valores diferentes; a origem e o horário são preservados.

Contagens ocultas/ausentes ficam `null`; zero real é preservado. Ocultar curtidas não implica ocultar as views da grade: a visibilidade de views é verificada separadamente. Fotos e carrosséis ficam com status `not_applicable` para views. CSV/JSON incluem origem e disponibilidade. **Salvamentos, compartilhamentos e alcance continuam fora desta implementação.** O contador público não prova distribuição orgânica nem representa pessoas únicas.

Na versão 2.0, `get_reel_views` passa a aceitar perfil público em vez de IDs Graph. A integração de Insights foi removida; não é preciso configurar token Meta nem vincular as contas analisadas.

## Instalação

```powershell
npm install
uv venv .venv --python 3.11
uv pip install --python .venv\Scripts\python.exe -r requirements-metrics.txt
npm start
```

Para métricas, o servidor procura `.venv/Scripts/python.exe` no Windows ou `.venv/bin/python` em Unix. `IG_METRICS_PYTHON` permite caminho alternativo. As dependências Python estão fixadas nas versões testadas.

Para downloads, instale `yt-dlp`, `ffmpeg` e `ffprobe`. Caminhos podem ser configurados com `IG_DOWNLOADER_YTDLP`, `IG_DOWNLOADER_FFMPEG` e `IG_DOWNLOADER_FFPROBE`.

## Autenticação opcional

O Instagram pode restringir leitura anônima, limitar chamadas ou ocultar contagens. O servidor retorna erro ou dados ausentes sem inferir números. Configure no ambiente do processo MCP:

| Variável | Uso |
|---|---|
| `IG_METRICS_SESSION_FILE` | Sessão para perfil/amostra. Usar somente arquivo confiável criado localmente pelo próprio Instaloader. |
| `IG_METRICS_SESSION_USERNAME` | Usuário autenticado da sessão; obrigatório com o arquivo de sessão. |
| `IG_METRICS_COOKIE_FILE` | Cookies Netscape de sessão autorizada, alternativo ao arquivo de sessão. Serve para perfil e URLs de posts. Não é sobrescrito. |

O servidor não extrai cookies dos navegadores nem pede senha em argumentos das ferramentas. Mantenha sessões e cookies fora do repositório e nunca inclua seu conteúdo em mensagens ou relatórios. A sessão do Instaloader não é repassada ao yt-dlp; para URLs que exijam login, use cookies autorizados.

Chamadas são limitadas a 150 segundos, com lotes pequenos e falhas por item nas URLs. O FastMCP instalado não expõe sinal de cancelamento do cliente ao handler; o timeout local encerra o subprocesso. Stdout é reservado ao protocolo MCP. Diagnósticos potencialmente autenticados não são enviados ao cliente.

## Validação

```powershell
npm test
.\.venv\Scripts\python.exe -m unittest discover -s test -p '*_test.py'
node scripts/verify-metrics.mjs
node scripts/verify-metrics.mjs --live
```

A validação de protocolo inicia uma instância nova via stdio e verifica catálogo, erros e, com `--live`, perfil e três formatos da Holanda. `--export "C:\caminho\absoluto"` salva uma amostra. O resultado fica em `metrics-verification-report.json`.

Após modificar o código, **reconecte o MCP no cliente** para carregar as ferramentas novas. Uma conexão aberta mantém o processo/catálogo anterior.

Referências: [Instaloader como módulo](https://instaloader.github.io/as-module.html) e [extrator Instagram do yt-dlp](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/extractor/instagram.py).
