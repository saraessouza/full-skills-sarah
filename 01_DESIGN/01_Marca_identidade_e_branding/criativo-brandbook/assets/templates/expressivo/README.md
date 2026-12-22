# Template Expressivo — TODO (v2)

Este template ainda **não está implementado**. Backlog para v2.

## Conceito

Variante mais ousada do template editorial. Inspiração: Meraki, Purposium, Behance-y maximalista.

## Diferenças do editorial (spec inicial)

- **Tipografia dos títulos 2x maior**. H1 em 96-120px, tracking ultra-apertado, quebra em 2 linhas mesmo quando cabe em 1.
- **Uso de cor invertido**: ~60% das páginas com fundo colorido (principal/secundária/preto). Páginas de demonstração visual (cor, tipografia) frequentemente em fundo cor-da-marca com conteúdo em branco.
- **Capas de seção agressivas**: número gigante que sangra fora da tela. Efeito "cortado pela margem".
- **Hero pages tipográficas**: algumas páginas tratam a tipografia como ilustração — letra gigante ocupa metade da tela, usada como elemento visual.
- **Grids assimétricos**: blocos de cor em tamanhos desiguais, mockups em escala variada (um ocupando metade da página, outros pequenos).
- **Micro-animações** (se exportado como site): transições entre páginas com parallax suave, reveals on-scroll.
- **Margens menores**: 48px laterais em vez de 96px. O conteúdo "empurra" os limites.

## Como implementar

1. Criar `assets/templates/expressivo/styles.css` (não reescrever do zero — começar copiando do editorial e divergindo).
2. Criar `assets/templates/expressivo/pages/*.html` com estrutura igual ao editorial, mas classes CSS divergentes.
3. Atualizar `SKILL.md` para incluir expressivo como opção válida.
4. Atualizar `references/design-system.md` adicionando seção do expressivo.
5. Testar com um projeto real e validar com o head.

## Referências

Ver em `references/design-system.md` a seção "Adições futuras (v2 — expressivo)".
