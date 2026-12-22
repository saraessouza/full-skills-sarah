# Preparação e conexão

O pacote de projeto contém a skill em `.claude/skills/instagram-download-e-metricas`, caminho reconhecido pelo Claude Code. Para uso pessoal em outros projetos, é possível copiar essa pasta inteira para `~/.claude/skills/instagram-download-e-metricas`; o servidor deve continuar configurado no cliente que o utilizará.

## Windows

Na raiz do pacote:

```powershell
./PREPARAR.ps1 -Validar
```

A preparação verifica Node, uv, FFmpeg e FFprobe; executa `npm ci`; cria `mcp-server/.venv` com Python 3.11; instala `requirements-metrics.txt`; e gera `.mcp.json` e `configuracao/claude-desktop.fragment.json` com caminhos absolutos. Não altera `%APPDATA%/Claude/claude_desktop_config.json` nem a configuração global do Claude Code.

O iniciador `mcp-server/launch-portable.mjs` usa o yt-dlp da própria `.venv`, procura FFmpeg/FFprobe no PATH e no caminho padrão do WinGet e respeita os overrides `IG_DOWNLOADER_YTDLP`, `IG_DOWNLOADER_FFMPEG`, `IG_DOWNLOADER_FFPROBE` e `IG_METRICS_PYTHON`.

Depois de mover o pacote, regenerar os caminhos:

```powershell
./PREPARAR.ps1 -SomenteConfiguracao
```

Se já existir `.mcp.json` no projeto, as outras entradas são preservadas e é feito backup antes de atualizar apenas este servidor. O fragmento do Desktop deve ser incorporado manualmente ao objeto `mcpServers` existente, mantendo os outros servidores.

## Checar o funcionamento

```powershell
node .claude/skills/instagram-download-e-metricas/mcp-server/launch-portable.mjs --diagnose
./PREPARAR.ps1 -SomenteConfiguracao -Validar
```

A validação roda os testes Node/Python e conecta um cliente MCP novo ao iniciador. Não acessa contas nem realiza uploads. Testes `--live` do código original são opcionais e fazem leituras reais do Instagram.

O preparo automático foi escrito para Windows. Em macOS/Linux, instalar as dependências equivalentes, criar `.venv` no servidor e configurar o mesmo iniciador Node com caminho absoluto.

## Uso no Claude

No Claude Code, abrir o pacote como projeto e revisar a conexão MCP apresentada pelo cliente. A skill também pode ser invocada como `/instagram-download-e-metricas`.

No Claude Desktop, usar a configuração local disponível na versão instalada e reiniciar após incorporar o fragmento. Políticas da organização podem restringir servidores locais.

Um servidor stdio executa no computador do cliente. Para usar o mesmo código em ambiente web/remoto, seria necessário disponibilizar uma implantação MCP remota e seu acesso; esse serviço não acompanha o pacote.

Fontes oficiais, verificadas em 04/12/2026: [skills](https://code.claude.com/docs/en/skills), [MCP no Code](https://code.claude.com/docs/en/mcp), [MCP local no Desktop](https://modelcontextprotocol.io/docs/develop/connect-local-servers), [conectores locais e remotos](https://support.claude.com/en/articles/11725091-when-to-use-desktop-and-web-connectors).
