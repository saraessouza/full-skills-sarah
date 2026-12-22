# Briefing Review Flow — Etapa de revisão obrigatória

Esta é a especificação da etapa de revisão do briefing — **fase obrigatória** antes de gerar qualquer brandbook. É o "filtro de qualidade" que garante que erros de input sejam pegos antes de gastar esforço gerando o HTML.

## Objetivos da etapa

1. **Validar completude**: o briefing tem tudo que é obrigatório?
2. **Detectar ambiguidades**: há coisas mencionadas mas não especificadas?
3. **Definir escopo**: quais seções opcionais entram, quais não?
4. **Dar ciência**: o designer sabe o que vai ser gerado.
5. **Pegar erros de input**: arquivos em formato errado, nomes inconsistentes, etc.

## Regra de ouro

**Nunca gere o brandbook sem confirmação explícita do usuário nesta etapa.** Mesmo que o briefing pareça perfeito. Mesmo que o usuário peça "gera logo". A revisão é sempre mostrada.

Se o usuário insistir em pular a revisão, explique por que ela existe e peça só 30 segundos para passar pelo relatório. Ele pode confirmar rápido se tudo estiver OK.

## Estrutura do relatório

### Cabeçalho
```
📋 RELATÓRIO DE BRIEFING — [Nome do Cliente]

Projeto: projetos/[slug-do-cliente]/
Template selecionado: [editorial | expressivo]
```

Se `template.txt` apontar `expressivo`, já avise que não está implementado e ofereça `editorial`.

### Seções do relatório (em ordem)

#### 1. Conteúdo conceitual
Marca com ✓ o que foi encontrado no briefing, com ⚠ o que foi mencionado mas está incompleto, com ✗ o que é esperado mas está faltando.

```
Conteúdo conceitual (fornecido pelo designer):
  ✓ Nome da marca: NORTE
  ✓ Tagline: "Direção estratégica para quem não aceita a média"
  ✓ Sobre a marca: encontrado (182 palavras)
  ✓ Manifesto: encontrado (287 palavras)
  ✓ Valores: 4 valores identificados (Clareza, Rigor, Parceria, Coragem)
  ⚠ Tom de voz: mencionado como "direto" mas sem detalhamento
     → Uso um parágrafo padrão baseado nos valores? (s/n)
  ✗ Propósito: não encontrado
     → Omitir seção 1.2 OK?
```

#### 2. Logo
```
Logo:
  ✓ Principal (logo/principal.svg) — 2.4 KB
  ✓ Horizontal (logo/horizontal.svg)
  ✓ Símbolo (logo/simbolo.svg)
  ✓ Monocromática (logo/monocromatica.svg)
  ✗ Construção/grade: não fornecida
     → Seção 2.4 "Construção do logo" será OMITIDA. OK?

  Tamanhos especificados:
  ✓ Redução mínima digital: 80px
  ✓ Redução mínima print: 15mm
  ✓ Área de proteção: 1X (usando o caractere "X" do símbolo)
```

#### 3. Cores
```
Cores:
  ✓ Paleta principal: 1 cor (Verde Norte #1B4332)
  ✓ Acento: 1 cor (Terra #BC6C25)
  ✓ Neutras: 3 cores (Areia, Cinza, Carvão)
  ⚠ Briefing menciona "gradientes institucionais" em "Observações"
    mas não especifica quais. Incluir seção 3.4? (s/n)
  ✓ Valores Pantone fornecidos: 1 (apenas na primária)
```

#### 4. Tipografia
```
Tipografia:
  ✓ Principal: Archivo (via Google Fonts)
  ✓ Pesos: 400, 500, 700, 900
  ✗ Secundária: não mencionada
     → Seção 4.2 será OMITIDA. OK?
  ✓ Hierarquia: usar defaults do design system (você não sobrescreveu)
```

#### 5. Aplicações (mockups)
```
Aplicações:
  ✓ 5 mockups detectados na pasta mockups/
     1. Social Instagram (01-social-instagram.png)
     2. Cartão de Visita (02-cartao-visita.png)
     3. Papel Timbrado (03-papel-timbrado.png)
     4. Assinatura de E-mail (04-assinatura-email.png)
     5. Ícone de App (05-icone-app.png)

  Categorização automática:
     - Digital (6.1): 1, 4, 5
     - Papelaria (6.2): 2, 3
```

#### 6. Seções opcionais — resumo
```
Seções que entram no brandbook:
  ✓ 01 A Marca (1.1, 1.3, 1.5)   [1.2 Propósito omitido]
  ✓ 02 Logotipo (2.2, 2.3, 2.5, 2.6, 2.7, 2.8, 2.10)  [2.1, 2.4, 2.9 omitidos]
  ✓ 03 Cores (3.1, 3.2, 3.3)     [3.4, 3.5 omitidos]
  ✓ 04 Tipografia (4.1, 4.3)     [4.2, 4.4 omitidos]
  ✗ 05 Elementos Gráficos — OMITIDA INTEIRA (sem assets em grafismos/)
  ✓ 06 Aplicações (6.1, 6.2)     [6.3, 6.4 omitidos]
  ✓ 07 Encerramento (7.1, 7.2)
```

#### 7. Estimativa
```
📐 Brandbook estimado: 27 páginas (~9 minutos para ler).
   Tempo de geração estimado: 20-30 segundos.
```

#### 8. Call to action final
```
Confirma e prossigo com a geração?

Se quiser ajustar algo antes:
  → "Inclui seção X" ou "Exclui Y"
  → "Corrige [detalhe]"
  → "Não, preciso adicionar mais mockups primeiro"
```

## Regras para detecção de seções opcionais

### Seções incluídas automaticamente (sem opt-in)
Estas são sempre incluídas se os dados estão presentes:
- 00 Capa, 00 Sumário (sempre)
- 1.1 Sobre a marca (se houver texto em "Sobre a marca")
- 1.3 Valores (se houver ao menos 2 valores listados)
- 2.2, 2.3, 2.5, 2.6, 2.7, 2.8, 2.10 do Logotipo (desde que `principal.svg` exista)
- 3.1 Paleta principal (se houver ao menos 1 cor com role=principal)
- 3.3 Neutras (se houver ao menos 2 cores neutras)
- 4.1 Tipografia principal (se fonte foi especificada)
- 4.3 Hierarquia (sempre, usa defaults)
- 06 Aplicações (se houver mockups)
- 07 Encerramento (sempre)

### Seções condicionais (opt-in via dados)
- **1.2 Propósito/Missão/Visão**: só se briefing tem ao menos 1 dos 3.
- **1.4 Personalidade e tom de voz**: só se briefing tem conteúdo.
- **1.5 Manifesto**: só se briefing tem texto de manifesto (>50 palavras).
- **2.1 Conceito do logo**: só se briefing descreve o conceito.
- **2.4 Construção**: só se existe `logo/construcao.svg`.
- **2.9 Co-branding**: só se briefing menciona lockups.
- **3.2 Paleta secundária**: só se houver cores com role=secundária (além das neutras).
- **3.4 Gradientes**: só se briefing especifica gradientes COM parâmetros.
- **3.5 Combinações de uso**: só se briefing define proporções.
- **4.2 Tipografia secundária**: só se fonte secundária foi especificada.
- **4.4 Boas práticas tipo**: só se briefing dá regras específicas.
- **05 Elementos Gráficos inteiro**: só se há assets em `grafismos/`.

### Override manual (briefing pode forçar)
No bloco "Observações extras" do briefing, o designer pode escrever:
- `"Não incluir seção X"` → força omissão mesmo com dados.
- `"Incluir seção Y"` → tenta forçar; se não tiver dados, a skill reporta o erro e pergunta o que fazer.

## Como lidar com cada tipo de problema

### Campo obrigatório faltando
- Pare e pergunte. Não tente chutar um valor.
- Exemplo: `principal.svg` não existe.
- Mensagem: "O logo principal não foi encontrado em `logo/principal.svg`. Esse arquivo é obrigatório. Onde ele está ou o que você quer que eu faça?"

### Campo opcional faltando com menção no briefing
- Marque com ⚠ e pergunte.
- Exemplo: briefing diz "temos gradientes" mas não especifica.
- Mensagem: "Você mencionou gradientes no briefing mas não definiu quais. Quer pular essa seção por ora, ou me passa a especificação?"

### Campo opcional faltando sem menção
- Marque com ✗ e dê ciência que será omitida.
- Exemplo: briefing não menciona nada sobre tipografia secundária.
- Mensagem: "Seção 4.2 Tipografia secundária será omitida (não mencionada). OK?"

### Formato de arquivo errado
- Pare e explique.
- Exemplo: `logo/principal.png` em vez de `.svg` (e está em baixa resolução).
- Mensagem: "Encontrei logo/principal.png com 800x600 pixels — abaixo do mínimo. Tem um SVG ou uma versão em alta resolução?"

### Inconsistência entre briefing e arquivos
- Sinalize explicitamente.
- Exemplo: briefing menciona "10 mockups" mas só 5 estão na pasta.
- Mensagem: "Briefing menciona 10 mockups mas encontrei apenas 5 na pasta `mockups/`. Qual é a correta?"

### Cor com formato estranho
- Normalize e pergunte.
- Exemplo: briefing diz "cor principal: verde escuro".
- Mensagem: "Você mencionou 'verde escuro' como cor principal mas não passou o HEX. Preciso de um valor específico (ex: #1B4332). Qual é?"

## Tom da comunicação

- **Seja conciso.** O relatório deve caber em 1-2 telas.
- **Use emoji com moderação.** ✓ ⚠ ✗ são permitidos. Outros não.
- **Seja direto sobre o que falta.** Não enrole.
- **Peça ações específicas.** Não "me diz o que fazer", mas "confirma que OK omitir 4.2, ou me passa a fonte secundária".
- **Não dê conselhos de design.** A skill diagrama, não opina.

## Fluxo quando o usuário pede ajustes

Se o usuário responder ao relatório com mudanças ("inclui 3.4", "corrige cor X"):
1. Releia o input que mudou.
2. Gere um **novo relatório** refletindo os ajustes (não só confirme em prosa).
3. Peça confirmação de novo.
4. Itere até o usuário dizer "aprovado" / "pode gerar" / equivalente.

## Saída da etapa

Quando o usuário confirmar, responda com uma mensagem curta:
```
✓ Briefing aprovado. Gerando brandbook em...
  → projetos/[slug]/output/index.html

Isso pode levar 20-30 segundos.
```

Então prossiga para a etapa de composição (ver SKILL.md).
