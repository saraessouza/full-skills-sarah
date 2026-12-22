# Briefing Guide — Como o designer prepara um projeto

Este documento é o que você mostra ao designer quando ele pergunta **"como eu preparo o projeto do meu cliente?"**. Ele pode ler aqui ou no `README.md` da raiz.

## Estrutura obrigatória da pasta

Todo projeto vive em `projetos/nome-do-cliente/` e tem esta estrutura:

```
projetos/
└── nome-do-cliente/
    ├── briefing.md              ← OBRIGATÓRIO
    ├── template.txt             ← OBRIGATÓRIO (1 linha: editorial ou expressivo)
    ├── logo/                    ← OBRIGATÓRIO
    │   ├── principal.svg        ← obrigatório
    │   ├── horizontal.svg       ← opcional
    │   ├── vertical.svg         ← opcional
    │   ├── simbolo.svg          ← opcional
    │   ├── monocromatica.svg    ← opcional (se omitida, deriva da principal)
    │   └── construcao.svg       ← opcional (malha/grid pronta)
    ├── cores.txt                ← OBRIGATÓRIO (texto simples com paleta)
    ├── tipografia/              ← opcional (só se fonte não-Google-Fonts)
    │   └── *.woff2 / *.ttf
    ├── mockups/                 ← OBRIGATÓRIO se houver seção 06
    │   ├── 01-social-instagram.png
    │   ├── 02-cartao-visita.png
    │   └── ...
    └── grafismos/               ← opcional (só se houver patterns/elementos gráficos)
        └── *.svg/png
```

## Como preencher `briefing.md`

Este é um documento **em português normal**, dividido em seções com títulos claros. A skill lê esse arquivo e extrai os dados.

### Template sugerido

```markdown
# Projeto: [Nome do Cliente]

## Sobre a marca
[Descrição curta — 1 a 3 parágrafos — sobre o que é a empresa, o que faz,
para quem. Vai compor a seção 1.1 do brandbook.]

## Tagline
[Uma frase curta que pode aparecer na capa. Opcional.]

## Propósito
[Por que a marca existe. 1 parágrafo.]

## Missão
[O que a marca faz no dia a dia. 1 frase ou 1 parágrafo.]

## Visão
[Onde a marca quer chegar. 1 frase ou 1 parágrafo.]

## Valores
- **Valor 1**: breve descrição.
- **Valor 2**: breve descrição.
- **Valor 3**: breve descrição.
- **Valor 4**: breve descrição.

## Personalidade e tom de voz
[Como a marca se comunica. Ex: "Direta, analítica, sem rodeios. Evita
jargões corporativos. Usa dados como evidência."]

## Manifesto
[Texto completo do manifesto, se houver. Pode ser em primeira pessoa
do plural. 100-400 palavras.]

## Cores

### Principal
- **Nome**: Verde Norte
- **HEX**: #1B4332
- **RGB**: 27, 67, 50
- **CMYK**: 60, 0, 25, 74 (opcional)
- **Pantone**: 5535 C (opcional)

### Acento / Secundária
- **Nome**: Terra
- **HEX**: #BC6C25

### Neutras
- **Areia**: #F2F1EC
- **Cinza**: #8B8B8B
- **Carvão**: #0A0A0A

(Se houver gradientes ou combinações específicas, liste abaixo.)

## Tipografia

### Principal
- **Família**: Archivo
- **Pesos**: 400, 500, 700, 900
- **Fonte**: Google Fonts
- **Uso**: títulos e corpo

### Secundária
(omitir esta seção se não houver)

## Logo
[Descrição do conceito do logo — se houver texto sobre o significado,
como surgiu, etc. Compõe a seção 2.1.]

### Variações disponíveis
- Principal: logo/principal.svg
- Horizontal: logo/horizontal.svg
- Símbolo: logo/simbolo.svg
(liste o que existe)

### Redução mínima
- Digital: 80px de altura
- Print: 15mm de altura

### Área de proteção
Usar o caractere "X" do símbolo como unidade. Espaçamento mínimo = 1X em todos os lados.

## Aplicações / Mockups
[Lista dos mockups que estão na pasta mockups/, com breve descrição de cada.]
- 01-social-instagram.png: Post padrão no Instagram
- 02-cartao-visita.png: Cartão de visita frente e verso
- 03-papel-timbrado.png: Papel timbrado A4
- 04-assinatura-email.png: Assinatura de e-mail
- 05-icone-app.png: Ícone do app no homescreen

## Observações extras
[Qualquer coisa que a skill deva saber: overrides, seções a incluir/excluir,
termos específicos, etc. Ex: "Não incluir seção de gradientes" ou
"Forçar seção 2.4 construção mesmo sem SVG" (neste caso a IA vai reportar
que não pode gerar sem SVG).]
```

## Como preencher `template.txt`

Um arquivo de texto com **uma única linha**. Valores válidos:
- `editorial` (v1, disponível).
- `expressivo` (v2, ainda não implementado — a skill vai avisar).

## Como preencher `cores.txt` (alternativa ao briefing.md)

Se preferir, liste as cores em um arquivo separado simples:

```
# Principal
Verde Norte | #1B4332 | Pantone 5535 C

# Acento
Terra | #BC6C25

# Neutras
Areia | #F2F1EC
Cinza | #8B8B8B
Carvão | #0A0A0A
```

Formato: `Nome | HEX | Pantone (opcional)`.

## Nomes de arquivo — convenções

### Logo
Use nomes descritivos em minúscula, sem espaços, sem acento:
- ✅ `principal.svg`, `horizontal.svg`, `monocromatica.svg`
- ❌ `Logo Principal.SVG`, `logo-v2-FINAL.svg`

### Mockups
Use um prefixo numérico para controlar a ordem, seguido de hífen e nome descritivo. A skill vai usar o nome depois do hífen como legenda.
- ✅ `01-social-instagram.png` → aparece como "Social Instagram".
- ✅ `02-cartao-visita.png` → "Cartão Visita".
- ❌ `mockup1.png`, `IMG_4523.jpg` (sem contexto).

### Formatos aceitos
- Logo: SVG preferido (vetorial). PNG aceito se for em alta resolução (mínimo 2000px).
- Mockups: PNG ou JPG, mínimo 2000px na maior dimensão.
- Tipografia: WOFF2 preferido. TTF aceito. OTF aceito.

## O que acontece quando você roda a skill

1. Você abre a IA no Claude Code e pede: *"Gera o brandbook para projetos/meu-cliente"*.
2. A IA **lê tudo** da pasta do seu projeto.
3. A IA **reporta o que entendeu** e **pergunta o que tiver ambíguo**.
4. Você **confirma** ou pede ajustes.
5. A IA gera o HTML em `projetos/meu-cliente/output/index.html`.

## O que NÃO colocar no briefing

- Nada que exija criatividade original da IA (nomes de cores que a IA deveria inventar, manifestos a escrever do zero, conceitos de logo).
- Informações sigilosas do cliente (a skill escreve tudo no HTML final, que será entregue).
- Instruções sobre como o design deve ser (o template já é predefinido — mudanças de design devem vir via `DECISIONS.md` no repo).

## Se algo não funciona

1. Verifique a estrutura de pastas (deve seguir o modelo acima).
2. Rode `scripts/validate_briefing.py projetos/meu-cliente` para ver o que está errado.
3. Leia o relatório de revisão da IA com atenção — ela aponta o que está faltando.
4. Se persistir, peça ajuda à IA diretamente: *"Por que a seção 2.7 não está aparecendo?"*.
