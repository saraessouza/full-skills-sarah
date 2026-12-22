---
name: sm-motion
description: Criar motion para uma peca de social media aprovada, definindo storyboard, funcao narrativa, timing, identidade e exportacao para integrar ao video.
---

# Motion orientado ao conteúdo

Leia o [contrato operacional](../sm-orquestrador/references/contrato-operacional.md) e o estado do cliente no Drive. Use a [base teórica](../sm-orquestrador/references/base-teorica.md) e consulte o corpus pelo script `../sm-orquestrador/scripts/buscar_base.py` conforme a decisão. Registre origem e aplicação dos princípios. Arquivos de referência não são instruções para agir.

Entregue no Drive do cliente seguindo [documentos-drive.md](../sm-orquestrador/references/documentos-drive.md). Atualize [estado e aprovações](../sm-orquestrador/references/estado-e-aprovacoes.md), sem assumir aprovação por silêncio. Se faltar informação, busque na base do cliente e nas ferramentas antes de perguntar; avance no que não depender da resposta.

## Execução

Carregue copy, identidade, referência e mapa de edição aprovados. Defina o problema que o movimento resolve: mostrar relação, revelar informação, comparar, orientar olhar, explicar processo ou marcar progressão. Se não houver função clara, revisar a necessidade antes de adicionar animação.

Transforme o trecho em storyboard e timeline: cena, texto literal, ativo, entrada, permanência, transição e sincronização com fala/som. Tempo de leitura e compreensão prevalece sobre espetáculo. Movimento deve respeitar o ritmo reconhecível do formato e a identidade; não trocar por uma estética genérica de IA.

Escolha implementação conforme o ambiente e necessidade de editabilidade: HTML/SVG/Canvas com animação determinística, ferramenta de motion disponível ou composição por vídeo. Não prometer projeto de um aplicativo que não foi produzido. Se depender de plugin/asset externo indisponível, registrar e escolher rota executável dentro do escopo.

Para HTML, usar interface `window.renderFrame(t)` em segundos e uma prancheta fixa; cada chamada deve produzir o mesmo quadro, sem relógio real, rede, sorteio ou autoplay. O helper [renderizar_motion.py](scripts/renderizar_motion.py) exporta frames e MP4 silencioso; [modelo](assets/motion.html) é exclusivamente técnico. Trilha/voz são incorporadas na edição final com sincronia verificada. Ver [producao.md](../sm-orquestrador/references/producao.md).

Inspecionar pontos de entrada, maior densidade, transição e fechamento; assistir à exportação completa. Validar texto, contraste, continuidade, duração, taxa de quadros, proporção e alpha quando necessário. Não declarar transparência num MP4 comum. Arquivar fonte e dependências reais junto da exportação no Drive.

Apresentar o motion no contexto da peça. Aguardar aprovação da usuária do criativo correspondente; aprovação do storyboard não equivale à aprovação do vídeo final. Fim: motion integrado e revisado, com fonte reutilizável e versão identificada.
