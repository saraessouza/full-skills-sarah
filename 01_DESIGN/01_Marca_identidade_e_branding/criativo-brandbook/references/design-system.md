# Design System — Template Editorial

Especificação completa do template editorial. Serve como fonte da verdade para quem está construindo ou evoluindo templates de páginas.

## Filosofia

Aesthetic de referência: **Swiss/editorial/Studio Novo**. Tom neutro, muito respirado, serviu na direção de "documento corporativo premium". A personalidade da marca entra através de suas cores e tipografia próprias, não de decorações do template.

Referências-âncora:
- **Studio Novo** (PDF analisado) — padrão de numeração 1.1, 1.2, 1.3.
- **Revvo, Purposium** (Behance) — layout título/demonstração 5/7.
- **Mizi** — uso da cor da marca em divisores.

## Tokens — CSS variables

O template usa 2 arquivos CSS:
1. `styles.css` — todo o layout e componentes. **Não muda entre projetos.**
2. `tokens.css` — gerado por projeto, define `:root { ... }` com os valores da marca do cliente.

### Tokens de marca (variam por cliente)
```css
:root {
  /* Cores — obrigatórias */
  --brand-primary: #1B4332;        /* cor principal da marca */
  --brand-primary-ink: #FAF9F6;    /* cor do texto sobre fundo primary (branco ou preto, decidido por contraste) */
  --brand-accent: #BC6C25;         /* cor secundária / acento */

  /* Fontes — obrigatórias */
  --font-display: 'Archivo', sans-serif;     /* display/títulos — fonte principal da marca */
  --font-body: 'Archivo', sans-serif;        /* corpo — geralmente a mesma, variando peso */
  --font-narrow: 'Archivo Narrow', sans-serif; /* labels e legendas em uppercase */
}
```

### Tokens fixos do template (NÃO variam)
```css
:root {
  /* Neutros */
  --neutral-900: #0A0A0A;
  --neutral-700: #3A3A3A;
  --neutral-500: #8B8B8B;
  --neutral-300: #D4D4D4;
  --neutral-100: #F2F1EC;
  --neutral-50:  #FAF9F6;

  /* Grid */
  --margin-x: 96px;
  --margin-y: 80px;
  --gutter: 24px;

  /* Layout de página */
  --page-max-width: 1600px;
  --page-aspect: 16 / 9;
}
```

### Quando a cor da marca é extremamente clara ou escura

Se o `--brand-primary` for muito claro (ex: amarelo puro `#FFEB3B`) ou muito escuro (ex: preto `#000000`), a skill precisa calcular:
- `--brand-primary-ink`: **branco** se a luminância do primary for < 0.5, **preto** caso contrário.
- Evitar usar `--brand-primary` como fundo de páginas de conteúdo (apenas em capas e divisores).

## Grid e métrica

- **Formato**: `aspect-ratio: 16 / 9`, `max-width: 1600px`.
- **Margens laterais**: 96px.
- **Margens verticais**: 80px.
- **Grid interno**: 12 colunas, gutter 24px.
- **Layouts principais**:
  - **5/7** (texto/demonstração): título + descrição à esquerda em 5 colunas, conteúdo à direita em 7 colunas.
  - **4/8** (título curto / conteúdo denso): para páginas com muito conteúdo à direita.
  - **6/6** (dois blocos iguais): usado raramente, para comparações.

## Chrome — header e footer

### Header (12px, narrow, uppercase)
- **Esquerda**: nome da marca em `--neutral-700` bold.
- **Direita**: crumb em formato `"02 SEÇÃO / 2.3 SUBSEÇÃO"` em `--neutral-500`.
- Usa `--font-narrow` e letter-spacing 0.12em.
- **Exceções**: capa e divisores têm header diferenciado.

### Footer (11px)
- **Esquerda**: `"Brandbook [Marca] · v1.0"` em `--neutral-500`.
- **Direita**: número da página em 14px `--font-display` weight 500, `--neutral-700`. Formato `"027"` com zero-padding 3 dígitos.

## Tipografia hierárquica

Usando a fonte da marca do cliente (`--font-display`):

| Nível | Peso | Tamanho | Tracking | Line-height |
|---|---|---|---|---|
| Display (nome da marca na capa) | 900 | 13cqi (~12-16% da largura) | -0.035em | 0.92 |
| Hero (número de seção gigante) | 900 | 62cqi | -0.06em | 0.78 |
| H1 (título de página) | 900 | 3cqi | -0.025em | 1 |
| H2 (subtítulo) | 700 | 1.8cqi | -0.02em | 1 |
| H3 (label dentro de componente) | 500 | 1.3cqi | -0.01em | 1 |
| Corpo | 400 | 1cqi | 0 | 1.6 |
| Legenda (narrow uppercase) | 400 | 0.72cqi (min 11px) | 0.1em | 1.4 |

**Unidade `cqi`**: container query inline — escala com a largura do `.page`. Isso permite que o layout funcione idêntico em diferentes tamanhos de viewport.

## Uso de cor no template

Regra de ouro: **90% branco, 10% marca**.

- **Fundos de páginas de conteúdo**: sempre `--neutral-50` (off-white) ou `--neutral-100`.
- **Fundos de capas/divisores**: `--brand-primary`.
- **Textos**: `--neutral-900` para títulos, `--neutral-700` para corpo, `--neutral-500` para legendas.
- **Acentos (`--brand-accent`)**: aparece em:
  - Números de seção (ex: "4.1" em `--brand-accent`) no topo das páginas.
  - Uma letra destacada no "Aa" da página de tipografia.
  - Círculos/formas geométricas na capa.
  - Linhas de separação raras (quando não for a cor neutra).

**Proibido**:
- Não usar cor da marca como cor de texto em páginas de conteúdo (exceto acentos pontuais).
- Não usar gradientes a menos que a marca do cliente defina gradiente.
- Não usar sombras ou efeitos decorativos — o design é flat.

## Comportamento de responsividade

O template renderiza bem entre 1280px e 1920px de largura de viewport. O `aspect-ratio: 16/9` + unidades `cqi` garantem isso. Abaixo de 1280px, aparência é mantida mas fica menor (para previews em celular).

## Impressão e export

- Cada `.page` deve ser exportável individualmente como PNG (usado pelo `render_screenshots.py`).
- O HTML deve ser auto-contido: fontes via `@font-face` ou Google Fonts com `<link>`, sem imports de JS externos.
- Mockups e logos devem estar em `output/assets/` com paths relativos.

## Adições futuras (v2 — expressivo)

O template `expressivo` vai espelhar a estrutura mas com:
- Margens menores (48px).
- Tipografia dos títulos 2x maior.
- 60% das páginas com fundo cor-da-marca (não 10%).
- Capas de seção com número "bleeding" fora da tela.
- Micro-animações nas transições.

Ver `templates/expressivo/README.md` quando chegar a hora.
