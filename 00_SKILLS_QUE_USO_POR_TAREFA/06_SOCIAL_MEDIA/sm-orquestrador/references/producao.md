# Produção reproduzível

## HTML estático

`sm-arte-html/scripts/renderizar_html.py` requer Python, Playwright e Chrome/Chromium. Usa uma sessão separada de renderização local, sem perfil do usuário. Aceita uma prancheta `[data-artboard]` por arquivo, aguarda fontes/imagens e verifica dimensões, ativos e transbordamentos marcados.

Exemplo, executado na pasta da skill de arte:

```powershell
python scripts/renderizar_html.py peca.html --saida peca.png --largura 1080 --altura 1350
```

Essas dimensões são exemplo técnico, não regra universal. Escolher proporção conforme peça/canal e validar a especificação atual. O HTML deve apontar para ativos/fontes disponíveis; não presumir que a renderização baixou a fonte correta. Marcar blocos de texto com `data-check-overflow`. Imagens decorativas cortadas intencionalmente devem ser avaliadas visualmente; não marcar crop intencional como texto truncado.

O modelo em `sm-arte-html/assets/peca.html` contém identificação explícita de demonstração. Não é template final para todos os clientes. Produzir layout a partir da referência e identidade reais. O script verifica condições técnicas; a inspeção do PNG é indispensável.

## Motion HTML

`sm-motion/scripts/renderizar_motion.py` requer Python, Playwright, Chrome/Chromium e FFmpeg no PATH. Renderiza uma prancheta local com `window.renderFrame(t)` em segundos. Renderização precisa ser determinística, inclusive no primeiro/último frame. Não depender de animações CSS que avancem por relógio real.

```powershell
python scripts/renderizar_motion.py motion.html --saida motion.mp4 --largura 1080 --altura 1350 --fps 24 --duracao 3
```

Exporta MP4 H.264 sem áudio, sem alpha. A integração com voz/trilha acontece na edição de vídeo e exige verificação de sincronia. Não afirmar que o helper entrega projeto de After Effects, áudio final ou transparência. Para outra implementação, salvar o editável realmente produzido e documentar dependências.

## Vídeo

Verificar ferramentas disponíveis antes de prometer execução. FFmpeg/FFprobe podem verificar codecs, dimensões, fps, duração, streams e gerar exports; não substituem a inspeção do vídeo e da referência. Preservar original, montagem e velocidade solicitadas. Guardar comandos/projeto, ativos e exportações; ouvir a versão final após qualquer tratamento de voz ou substituição de trilha.

## Nomes e versões

Usar `ID-da-peca-v01.html`, `ID-da-peca-v01.png` e `ID-da-peca-v01.mp4` ou convenção existente do cliente. Não sobrescrever o arquivo aprovado com outro conteúdo. Ao revisar, gerar nova versão e manter vínculo com a copy e o plano que a originaram. Arquivos de teste não devem entrar na pasta de finais.
