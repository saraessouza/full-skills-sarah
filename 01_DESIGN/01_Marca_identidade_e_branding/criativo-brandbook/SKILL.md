---
name: criativo-brandbook
description: Gera brandbooks profissionais em HTML/CSS a partir de um briefing em linguagem natural e ativos de marca (logo, cores, tipografia, mockups). Use esta skill SEMPRE que o usuário pedir para criar, gerar, diagramar, compor, montar ou produzir um brandbook, manual de identidade visual, guia de marca, brand guidelines, brand book, manual de marca, identidade visual em documento, apresentação de marca ou similar. Também use quando o usuário referenciar uma pasta em `projetos/` e pedir para gerar o documento, ou quando mencionar que tem logo, cores e mockups e quer apresentar como brandbook. Suporta clientes multi-marca (1 brandbook por marca + capa-índice unificada). Formato de saída: site HTML/CSS responsivo 16:9 paisagem, exportável para Figma/PDF/slides.
---

# Criativo · Brandbook

Skill para diagramar brandbooks profissionais (manuais de identidade visual) a partir de ativos de marca já definidos pelo designer/cliente.

## Pipeline integrado (rodar em ordem quando aplicável)

Esta skill é o **centro** do fluxo de identidade no hub. Encadear quando o caso pedir:

```
1. identidade           → extrai DNA visual + CSS vars + prompt prefix (1x por marca)
                          preenche briefing.md + organiza pastas logo/, cores/, tipografia/
2. criativo-brandbook   → diagrama o HTML 16:9 (esta skill)
3. frontend-design      → polimento visual anti-genérico (opcional)
4. design-system-pro    → exporta tokens pro Figma (opcional, 1 lib por marca)
```

**Cliente multi-marca:** rode 1→4 uma vez para CADA marca, em `projetos/<cliente>/<marca-N>/`. No fim, gerar `projetos/<cliente>/index.html` como capa-índice unificada do grupo linkando os 4 brandbooks.

**Quando pular etapas:**
- Designer já tem todos os ativos prontos e organizados → pula `identidade`.
- HTML gerado já está visualmente forte → pula `frontend-design`.
- Cliente não pediu Figma → pula `design-system-pro`.

## Princípio fundamental

**Esta skill NÃO cria identidade visual.** Ela apenas **diagrama** o brandbook a partir de:
- Logo (vem pronto do designer)
- Cores (vem prontas)
- Tipografia (vem pronta)
- Mockups (vêm prontos)
- Conteúdo conceitual (manifesto, valores, tom de voz — vem do designer/cliente)

A skill pode **redigir textos auxiliares curtos** (descrições de cores, legendas de páginas, introduções de seção), mas nunca toma decisões estratégicas de identidade visual.

## Fluxo de execução (CRÍTICO — siga nesta ordem)

### 1. Identificar o projeto do cliente
O usuário deve referenciar uma pasta em `projetos/nome-do-cliente/`. Se não referenciou, pergunte qual projeto ele quer gerar. Se a pasta não existe, ofereça ajuda para criar (copiando a estrutura de `exemplos/norte-consultoria/`).

### 2. Escolha do template
Leia `projetos/nome-do-cliente/template.txt`. Ele contém UMA linha:
- `editorial` → template v1 disponível.
- `expressivo` → **ainda não implementado**. Informe o usuário e ofereça `editorial` como alternativa.

Se o arquivo não existe, pergunte ao usuário qual template usar.

### 3. Revisão de briefing — ETAPA OBRIGATÓRIA
**Nunca pule esta etapa.** Leia `references/briefing-review-flow.md` para a especificação completa do fluxo. O resumo:

1. Parse o `briefing.md` do projeto.
2. Inspecione arquivos nas pastas (`logo/`, `mockups/`, etc.).
3. Gere um relatório estruturado que contenha:
   - ✅ O que foi identificado e será usado.
   - ⚠️ Ambiguidades ou campos mencionados no briefing mas com dados faltando.
   - ✗ Seções opcionais que serão omitidas (e por quê).
   - 📐 Estimativa de páginas.
4. **Aguarde a confirmação explícita do usuário** antes de gerar.
5. Se o usuário pedir ajustes, re-revise.

### 4. Composição do brandbook
Após confirmação:

1. Leia `references/structure.md` para a ordem do sumário.
2. Leia `references/page-catalog.md` para saber qual template HTML usar para cada tipo de página.
3. Para cada seção/página:
   - Carregue o template correspondente em `assets/templates/editorial/pages/`.
   - Substitua os placeholders (`{{BRAND_NAME}}`, `{{TITLE}}`, etc.) com os dados do projeto.
   - Concatene no documento final.
4. Injete os tokens da marca no CSS (cores do cliente, fontes do cliente).
5. Copie os mockups e outros assets para `projetos/nome-do-cliente/output/assets/`.
6. Escreva o HTML final em `projetos/nome-do-cliente/output/index.html`.

### 5. Entrega
Reporte ao usuário:
- Onde o arquivo foi salvo.
- Quantas páginas foram geradas.
- Avisos relevantes (ex: "A seção de gradientes foi omitida porque você não forneceu especificação").
- Sugestão de próximo passo (abrir no navegador, exportar pro Figma, etc.).

## Detalhes importantes por tópico

### Quando o projeto pede coisas que a skill não faz
- **"Crie um logo para mim"** → recuse educadamente. A skill só diagrama logos existentes.
- **"Escolha as cores"** → recuse. O designer deve fornecer.
- **"Invente os mockups"** → recuse. Mockups vêm prontos na pasta `mockups/`.
- **"Escreva nosso manifesto"** → recuse decisões estratégicas, mas ofereça ajudar a REESCREVER um manifesto que o cliente já tem (diferente de criar do zero).

### Quando a construção do logo (2.4) deve aparecer
**Apenas se** existir `projetos/nome-do-cliente/logo/construcao.svg`. Caso contrário, omita a seção silenciosamente (mas mencione no relatório de revisão).

### Tratamento de cores
Aceite HEX em vários formatos: `#1B4332`, `1B4332`, `#1b4332`. Converta para maiúsculas e adicione `#`.
Derive RGB a partir do HEX. Para CMYK e Pantone, **se o briefing fornecer, use**. Se não fornecer, deixe em branco — **NÃO invente valores Pantone**.

### Tratamento de tipografia
Se o usuário mencionar uma fonte que está no Google Fonts, use o link do Google Fonts no HTML gerado.
Se mencionar uma fonte custom, procure por arquivos de fonte em `projetos/nome-do-cliente/tipografia/` e use `@font-face`.
Se não encontrar, pergunte ao usuário na etapa de revisão.

### Usos incorretos do logo (2.10)
Gerados via CSS, aplicando transformações à logo principal:
- Distorção: `transform: scaleX(1.4)` ou `scaleY(0.6)`
- Rotação: `transform: rotate(15deg)`
- Cor errada: `filter: hue-rotate(180deg)` ou cor explícita
- Baixo contraste: fundo de cor próxima à cor do logo
- Transparência: `opacity: 0.3`
- Fundo conflitante: foto com pouco contraste
Cada demo tem uma linha diagonal vermelha atravessando + legenda explicando o erro.

## Arquivos de referência (leia conforme necessidade)

- `references/structure.md` — o sumário-mestre, ordem das seções, numeração hierárquica.
- `references/page-catalog.md` — os 14 tipos de página, qual template usar para cada, quais dados cada um precisa.
- `references/design-system.md` — grid, tipografia, cores do template, espaçamentos, comportamento do chrome.
- `references/briefing-guide.md` — como o designer preenche o briefing. Consulte se ele perguntar.
- `references/briefing-review-flow.md` — especificação detalhada da etapa de revisão.
- `references/sections/*.md` — detalhe por macro-seção do brandbook.

## Scripts (use quando disponível)

- `scripts/validate_briefing.py` — executa validação automatizada de uma pasta de projeto.
- `scripts/build_brandbook.py` — gera o HTML final após confirmação.

Se os scripts não estiverem implementados ainda (v0.1.0), execute as etapas manualmente lendo os arquivos e escrevendo o HTML diretamente.

## Ao terminar de trabalhar

Sempre pergunte ao usuário:
1. Se quer atualizar `STATUS.md` com o progresso.
2. Se quer fazer um commit.
3. Se alguma decisão relevante merece um novo ADR em `DECISIONS.md`.
