# Instalação (instruções para o Claude Code)

Objetivo: deixar esta pasta em `~/.claude/skills/audiolivro` funcionando. Requer Windows 10/11.

1. Confirme que esta pasta (a que contém este arquivo e o `SKILL.md`) está em `%USERPROFILE%\.claude\skills\audiolivro`. Se não estiver, copie-a para lá, sem a pasta `.venv`, se houver.
2. Python 3.11 ou mais novo: verifique com `py --version` ou `python --version`. Se não houver, instale com `winget install Python.Python.3.13` e peça para o usuário abrir um terminal novo, se necessário.
3. ffmpeg: verifique com `ffmpeg -version`. Se não houver, instale com `winget install Gyan.FFmpeg`. O código também encontra o ffmpeg do winget sem precisar reiniciar o terminal.
4. Dentro da pasta da skill:
   - `python -m venv .venv`
   - `.venv\Scripts\python.exe -m pip install -r requirements.txt`
5. Pergunte ao usuário em qual pasta os audiolivros devem ser salvos (sugira `~/Audiolivros`, ou uma pasta do Google Drive/OneDrive para ouvir no celular) e grave em `pasta_saida` no `config.json`. Use barras normais ou `\\` no JSON.
6. Teste: `.venv\Scripts\python.exe scripts\run.py setup`. Deve terminar com `SETUP OK`.
7. Diga ao usuário que está pronto e que basta digitar `/audiolivro "C:\caminho\do\livro.pdf"` (talvez seja preciso reiniciar o Claude Code para a skill aparecer).

Observações:
- O comando `/audiolivro` usa a ferramenta Bash do Claude Code (Git Bash, que vem com o Git para Windows). Se ela não estiver disponível, instale o Git: `winget install Git.Git`.
- Durante a geração, o PC fica sem suspender enquanto estiver na tomada. A configuração de energia original é restaurada ao final.
