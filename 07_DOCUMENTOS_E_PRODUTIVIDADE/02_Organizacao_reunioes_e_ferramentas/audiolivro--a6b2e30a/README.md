# /audiolivro: livros em audiolivro com o Claude Code

Transforma um PDF ou EPUB em audiolivro `.m4b` narrado em português do Brasil. O arquivo sai com capítulos e capa, e figuras e tabelas vão para um guia visual em PDF. Livros em outras línguas são traduzidos automaticamente.

## Como instalar

1. Descompacte o zip.
2. Abra o Claude Code e cole:

> Instale a skill de audiolivros que está em "<CAMINHO DA PASTA DESCOMPACTADA>\audiolivro", seguindo o INSTALAR.md dessa pasta.

## Como usar

No Claude Code: `/audiolivro "C:\Livros\meu-livro.pdf"`. A geração roda em segundo plano, e o Windows avisa quando terminar. Para ver o andamento: `/audiolivro status`.

A ferramenta aprende com o uso. Pronúncias corrigidas e seções puladas (índice, bibliografia) valem para os próximos livros.

## Requisitos e limites

- Windows 10/11, Python 3.11+, ffmpeg e Claude Code. A instalação cuida disso.
- Não funciona com PDFs escaneados (imagem sem texto).
- A voz usa o serviço de leitura em voz alta da Microsoft Edge (pacote `edge-tts`), e a tradução usa o Google Tradutor gratuito. Os dois são gratuitos e não oficiais, então podem mudar ou parar de funcionar sem aviso, e o texto do livro é enviado a eles durante a conversão.
- Use somente com livros que você tem direito de usar, para uso pessoal.
