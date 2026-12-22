---
name: audiolivro
description: Converte um livro PDF ou EPUB (em qualquer língua; traduz para pt-BR) em audiolivro .m4b narrado com voz neural grátis, capítulos e capa, salvo na pasta_saida do config.json (padrão ~/Audiolivros). Use quando o usuário pedir para transformar um livro/PDF/EPUB em audiolivro, perguntar como está a geração, ou digitar /audiolivro <caminho>.
argument-hint: <caminho do .pdf ou .epub> | status
allowed-tools: Bash
---

Python: `"$HOME/.claude/skills/audiolivro/.venv/Scripts/python.exe"` · Script: `"$HOME/.claude/skills/audiolivro/scripts/run.py"` (sempre entre aspas duplas, para o `$HOME` expandir).
Argumentos: `$ARGUMENTS`. Sem arquivo, pergunte qual. Se for `status` (ou o usuário perguntar do andamento): rode `run.py status` e repita a linha.
Se o Python acima não existir, a instalação não foi feita: siga o INSTALAR.md desta pasta.

**Economia:** exatamente 2 comandos. Não leia arquivos, não verifique nada, não acompanhe o progresso. Respostas de 1 a 2 linhas.

**1.** `"<python>" "<script>" auto "<arquivo>"` → imprime um resumo. Se começar com `ESCANEADO`, avise e pare. Erro de dependência: rode `... setup`. Se o resumo trouxer `SEM PENDÊNCIAS` e `INICIADO`, a geração já começou: pule o passo 2 e responda.

**2.** Decida pelo resumo e rode (o JSON vai pelo stdin; omita campos sem nada):
```
"<python>" "<script>" gerar <SLUG> --stdin <<'EOF'
{"pular":["009"],"blocos":{"T003":"Na tabela, ..."},"pronuncias":{"Netflix":"Nétflix"}}
EOF
```
- `pular`: seções sem valor em áudio que ainda não estão em JA_PULADAS (índice, bibliografia, notas só com listas, apêndices de critérios/listas). Mantenha prefácio, introdução, epílogo. `manter`: tirar algo de JA_PULADAS que seja conteúdo real.
- Figuras, gráficos, tabelas, código e fórmulas vão sozinhos para um guia visual em PDF, com sinal sonoro na narração. Tabelas pequenas são lidas automaticamente. `blocos`: opcional, 1 frase com a conclusão de uma tabela de TABELAS ("Mostra que ..."), só se ajudar quem está ouvindo. Na dúvida, omita.
- `pronuncias`: só NOMES estrangeiros ou marcas que a voz pt-BR leria errado, escritos foneticamente. Siglas (inclusive com dígitos, como MP3 ou B2B) já são soletradas automaticamente. Se houver TEXTO_RESIDUAL, corrija só o que a voz leria errado.
- Aprendizado: o que você decide aqui vale para os próximos livros. As pronúncias vão para o dicionário global e os títulos pulados viram JA_PULADAS. Não repita o que já está lá. Se um item de JA_PULADAS for conteúdo real, use `manter`, que também desfaz a regra.
- Raros: `titulos` {"id":"Título"} só se o título da seção não fizer sentido; `cortar` {"id":[["A","B"]]} remove de um subtítulo A até antes de B.
- Livro em outra língua: a tradução é automática; escreva os campos em português.

Responda: "Gerando em segundo plano (~X h); o Windows avisa quando terminar. O arquivo sai em <pasta_saida>." Se o resumo tiver VISUAIS, acrescente: "O guia visual (PDF) fica ao lado do áudio. Ao ouvir o sinal, passe para a próxima página."

Ajustes (só se pedir): pasta de saída e voz em `$HOME/.claude/skills/audiolivro/config.json` (`pasta_saida`, `voz`, `tom`, `pausa_max_fala`); outra voz pontual: `gerar <SLUG> --voz pt-BR-FranciscaNeural`. Refazer após correção: `gerar <SLUG>` (só o que mudou é regenerado). Para ouvir no celular, aponte `pasta_saida` para uma pasta sincronizada (Google Drive, OneDrive) e abra o .m4b num player de audiolivro (BookPlayer no iPhone, Smart AudioBook Player no Android).

Correção após ouvir: se o usuário der só o minuto ("1h23 falou estranho", ou "12:40 do capítulo 3"), rode `run.py trecho 1:23:00` ou `run.py trecho 12:40 3`. Ele imprime o SLUG e as frases daquele ponto, com `>` na atual. Ache a palavra problemática ali sem ler arquivos. Se não estiver claro qual é, pergunte ao usuário com no máximo 2 opções. Depois, ou se o usuário já disse o problema ("falou X errado", "pule o apêndice"): 1 comando `gerar <SLUG> --stdin` só com o que mudou. Ele é somado às decisões anteriores, aprendido para os próximos livros, e só os trechos afetados são regenerados. Não pergunte o slug se o livro está em `run.py status`.
Melhorar a skill (só se pedir): `run.py melhorias` lista os problemas que se repetem entre livros. Proponha a regra ao usuário antes de mudar o código.
