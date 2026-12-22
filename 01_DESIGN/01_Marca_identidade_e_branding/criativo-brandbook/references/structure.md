# Structure — Sumário-mestre do brandbook

Estrutura padrão do documento. Numeração hierárquica (1.1, 1.2, 2.1...). Seções marcadas **[opcional]** são incluídas automaticamente quando há assets correspondentes; podem ser forçadas ou excluídas via `briefing.md`.

## Ordem completa

```
00  CAPA
00  SUMÁRIO

01  A MARCA
    1.1  Sobre a marca / quem somos
    1.2  Propósito, missão, visão                [opcional — pode fundir em 1 página]
    1.3  Valores
    1.4  Personalidade e tom de voz              [opcional]
    1.5  Manifesto                               [opcional]

02  LOGOTIPO
    2.1  Conceito do logo                        [opcional]
    2.2  Versão principal
    2.3  Variações (horizontal, vertical, símbolo, monograma)
    2.4  Construção / grade                      [opcional — exige SVG de malha]
    2.5  Área de proteção / margem de segurança
    2.6  Redução mínima
    2.7  Versões monocromáticas (positivo, negativo, preto e branco)
    2.8  Uso sobre fundos (claros, escuros, cromados, foto)
    2.9  Co-branding / lockups                   [opcional]
    2.10 Usos incorretos

03  CORES
    3.1  Paleta principal
    3.2  Paleta secundária                       [opcional]
    3.3  Cores neutras
    3.4  Gradientes                              [opcional]
    3.5  Combinações e proporções de uso         [opcional]

04  TIPOGRAFIA
    4.1  Tipografia principal
    4.2  Tipografia secundária                   [opcional]
    4.3  Hierarquia (H1, H2, H3, corpo, legenda)
    4.4  Boas práticas / usos                    [opcional]

05  ELEMENTOS GRÁFICOS                            [macro-seção opcional inteira]
    5.1  Grafismos / patterns
    5.2  Iconografia
    5.3  Direção de fotografia / ilustração
    5.4  Fine lines, formas, texturas

06  APLICAÇÕES
    6.1  Digital (social media, site, e-mail)
    6.2  Papelaria (cartão, carta, envelope)
    6.3  Sinalização / ambiental                 [opcional]
    6.4  Merchandising / vestuário               [opcional]
    6.5  Outros                                  [slots livres]

07  ENCERRAMENTO
    7.1  Contato / créditos
    7.2  Obrigado / thank you
```

## Regras de composição de páginas

Uma sub-seção do sumário **pode gerar 1 ou mais páginas** dependendo do conteúdo:
- **2.3 Variações** com 2 versões → 1 página com grid 2-col. Com 6 versões → 1 página com grid 3x2. Com 8+ → 2 páginas.
- **3.1 Paleta principal** com 1 cor → 1 página "hero" de cor grande. Com 2-4 cores → 1 página em grid. Com 5+ → 2 páginas.
- **6 Aplicações** com 4 mockups → 1 página em grid. Com 8 → 2 páginas. Com 16 → 4 páginas.

O script compositor decide a quantidade de páginas com base na regra em `page-catalog.md`.

## Capas de seção (divisores)

Antes de cada macro-seção (01, 02, 03...), é inserido um **divisor de seção** de página cheia com o número grande em outline, título da seção, descrição curta do que vem a seguir. Isso dá ritmo ao documento longo.

**Exceção:** não há divisor antes de `00 Capa` (ela é o próprio divisor) nem antes de `00 Sumário` (vem logo depois da capa).

## Paginação

Número de página é incrementado sequencialmente começando em 1 na capa. Reportado no rodapé (canto direito inferior). Sumário referencia esses números.

## Estimativa de tamanho

Com todas seções opcionais nos defaults: **~28-35 páginas** para uma marca corporativa de médio porte. Pode variar entre 20 (enxuta) e 50+ (completa).
