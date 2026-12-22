# Page Catalog — 14 tipos de página

Este é o catálogo dos blocos construtivos do brandbook. Cada tipo de página tem um template HTML correspondente em `assets/templates/editorial/pages/<slug>.html`.

## Índice

1. [Capa do brandbook](#1-capa-do-brandbook)
2. [Sumário](#2-sumario)
3. [Divisor de seção](#3-divisor-de-secao)
4. [Página de texto](#4-pagina-de-texto)
5. [Logo — apresentação](#5-logo-apresentacao)
6. [Logo — variações](#6-logo-variacoes)
7. [Logo — área de proteção](#7-logo-area-de-protecao)
8. [Logo — redução mínima](#8-logo-reducao-minima)
9. [Logo — monocromático](#9-logo-monocromatico)
10. [Logo — usos sobre fundos](#10-logo-usos-sobre-fundos)
11. [Logo — usos incorretos](#11-logo-usos-incorretos)
12. [Cores](#12-cores)
13. [Tipografia](#13-tipografia)
14. [Aplicações](#14-aplicacoes)

---

## 1. Capa do brandbook
**Template:** `cover.html`
**Dados necessários:**
- `brand_name` (obrigatório) — nome da marca em caps.
- `brand_logo_white` (obrigatório) — URL/path do logo em versão clara para fundo escuro.
- `tagline` (opcional) — descrição curta.
- `year` (obrigatório) — ano do brandbook.
- `version` (opcional, default "v1.0").

**Layout:** fundo cor-principal da marca, logo pequeno no canto superior, nome gigante em baixo-esquerda, círculo decorativo em cor de acento à direita.

---

## 2. Sumário
**Template:** `toc.html`
**Dados necessários:**
- `sections` (array) — cada item com `number`, `title`, `page`, e opcionalmente `subsections`.

**Layout:** fundo neutro claro, grid 2 colunas (ou 4 colunas para sumários extensos). Título "Sumário" em H1 à esquerda, lista hierárquica com números, títulos e números de página.

---

## 3. Divisor de seção
**Template:** `section-divider.html`
**Dados necessários:**
- `section_number` (ex: "02") — obrigatório.
- `section_title` (ex: "LOGOTIPO") — obrigatório.
- `section_description` (1-2 frases) — obrigatório.
- `section_range` (ex: "2.1 → 2.10 · 11 páginas") — obrigatório.

**Layout:** fundo cor-principal, número gigante semi-transparente bleeding no canto inferior esquerdo, título "LOGOTIPO" em caps 6.5cqi no canto inferior direito, descrição logo abaixo. Header com nome do brandbook no topo.

---

## 4. Página de texto
**Template:** `content-text.html`
**Usado para:** manifesto, valores, sobre a marca, tom de voz.
**Dados necessários:**
- `section_num` (ex: "1.5") — obrigatório.
- `title` — obrigatório.
- `description` (opcional) — subtítulo curto.
- `body` (texto markdown) — obrigatório.
- `body_layout` — "prose" (parágrafo único) ou "list" (lista de valores com nome + descrição).

**Layout:** grid 5/7, título à esquerda, corpo à direita. Se `body_layout = "list"`, cada item tem um contador e quebra de linha editorial.

---

## 5. Logo — apresentação
**Template:** `logo-presentation.html`
**Dados necessários:**
- `logo_path` — logo principal.
- `description` — texto descritivo (ex: "Nosso logo é composto por [...]").

**Layout:** logo grande ao centro da área de conteúdo, descrição editorial à esquerda em 4/12.

---

## 6. Logo — variações
**Template:** `logo-variations.html`
**Dados necessários:**
- `variations` (array) — cada item com `label`, `logo_path`, `background` (claro/escuro).

**Layout:** grid 2x2 (para 2-4 variações), 3x2 (para 5-6), ou 4x2 (para 7-8). Cada célula com logo centralizada, label uppercase abaixo, borda sutil.

---

## 7. Logo — área de proteção
**Template:** `logo-clearspace.html`
**Dados necessários:**
- `logo_path` — logo principal.
- `clearspace_unit` — "X", "altura do símbolo", etc. (ex: "X/2").
- `reference_glyph` — opcional, caractere usado como unidade.

**Layout:** logo ao centro da área útil, linhas guia em volta mostrando o espaçamento mínimo. Labels em pequenas legendas. Texto explicativo à esquerda em 4/12.

---

## 8. Logo — redução mínima
**Template:** `logo-min-size.html`
**Dados necessários:**
- `logo_path`.
- `min_size_print_mm` (ex: 15) — obrigatório para print.
- `min_size_digital_px` (ex: 80) — obrigatório para digital.

**Layout:** logo em 3-4 tamanhos decrescentes em linha, tamanho mínimo destacado. Legendas com as medidas.

---

## 9. Logo — monocromático
**Template:** `logo-monochrome.html`
**Dados necessários:**
- `logo_path`.
- Variantes a mostrar: preto sobre branco, branco sobre preto, positivo, negativo (sobre cor da marca).

**Layout:** grid 2x2. Cada célula com fundo diferente e logo aplicada.

---

## 10. Logo — usos sobre fundos
**Template:** `logo-backgrounds.html`
**Dados necessários:**
- `backgrounds` (array) — cada item com `type` (claro/escuro/colorido/foto) e amostra de fundo.

**Layout:** grid 2x2 ou 3x2 mostrando a logo em diferentes contextos de fundo.

---

## 11. Logo — usos incorretos
**Template:** `logo-misuse.html`
**Dados necessários:**
- `logo_path`.
- Opcionalmente: `misuse_categories` (array de strings), para customizar quais erros mostrar.

**Categorias de erro padrão** (a skill escolhe 6-8):
- Distorção horizontal (`transform: scaleX(1.4)`)
- Distorção vertical (`transform: scaleY(0.6)`)
- Rotação (`transform: rotate(15deg)`)
- Cor errada (`filter: hue-rotate(180deg)`)
- Outline (`-webkit-text-stroke`)
- Sombra pesada (`filter: drop-shadow(...)`)
- Baixo contraste (fundo quase igual)
- Transparência excessiva (`opacity: 0.3`)
- Fundo conflitante (foto caótica)
- Preenchimento com padrão

**Layout:** grid 3x2 ou 4x2. Cada célula tem a logo aplicada com o erro + linha diagonal vermelha (`::before` com `transform: rotate(-15deg)` + border) + legenda em vermelho explicando o erro (ex: "Não distorcer proporções").

---

## 12. Cores
**Template:** `color-palette.html` (único, dois modos de layout)
**Dados necessários:**
- `colors` (array) — cada item com: `name`, `role` (principal/acento/neutro), `hex`, `rgb`, `cmyk` (opcional), `pantone` (opcional).

**Dois modos automáticos:**
- **Hero (1 cor destaque):** bloco dominante com metadados completos. Usado em 3.1 quando há apenas 1 cor principal.
- **Grid (múltiplas cores):** blocos lado a lado em tamanhos proporcionais à hierarquia. Metadados sobrepostos com contraste automático.

**Layout:** grid 5/7, texto descritivo + legenda à esquerda, blocos de cor à direita.

---

## 13. Tipografia
**Template:** `typography-primary.html`
**Dados necessários:**
- `font_family` — nome (ex: "Archivo").
- `weights` — array (ex: [400, 500, 700, 900]).
- `license` (opcional).
- `source_url` (opcional, ex: "fonts.google.com").
- `hierarchy` — array de 4 níveis: display, título, subtítulo, corpo, cada um com `sample`, `weight`, `size`, `line_height`, `tracking`.

**Layout:** grid 5/7. À esquerda: título, descrição, metadados tabulares. À direita: "Aa" gigante (com contraste de cor primária/acento) + hierarquia em sub-grid.

---

## 14. Aplicações
**Template:** `applications-grid.html`
**Dados necessários:**
- `applications` (array) — cada item com `image_path`, `name`, `description` (opcional).

**Layout:** grid irregular.
- 4 aplicações → 2+2 (um grande, três menores).
- 6 aplicações → 3+3.
- 9+ → múltiplas páginas.
Variação controlada de tamanhos (1 mockup destacado por página) evita monotonia.

---

## Regras gerais de template HTML

- Todos os templates recebem as variáveis globais `{{BRAND_NAME}}`, `{{PAGE_NUMBER}}`, `{{SECTION_TITLE}}`, `{{SUBSECTION_TITLE}}` para o chrome (header/footer).
- Todos os templates assumem que o CSS global (`styles.css`) já foi carregado e que os tokens de marca (`--brand-primary`, `--brand-accent`, etc.) estão definidos.
- Templates NÃO carregam fontes — isso é feito no shell (`base.html`) que agrega tudo.
- Templates NÃO incluem `<html>` ou `<body>` — são fragmentos de corpo de página.

## Contrato de placeholders

Usar `{{UPPER_SNAKE_CASE}}` para substituição. Exemplos:
- `{{BRAND_NAME}}` — nome da marca.
- `{{BRAND_PRIMARY_HEX}}` — hex da cor principal.
- `{{FONT_FAMILY}}` — nome da fonte.
- `{{PAGE_NUMBER}}` — número da página (formatado com zero-padding 3 dígitos).
- `{{SECTION_NUMBER}}` — número da seção (ex: "02").

Se um placeholder aparece no HTML mas não é populado, deve ser substituído por string vazia (fail safe).
