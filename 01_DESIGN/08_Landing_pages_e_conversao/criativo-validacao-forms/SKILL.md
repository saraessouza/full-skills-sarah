---
name: criativo-validacao-forms
description: Injeta validação de leads (email, telefone, CPF, CNPJ) em landing pages com formulário. Use SEMPRE que o usuário criar, montar, revisar ou colar uma LP em HTML que contenha formulário de captura de lead, ou pedir para "validar os campos", "validar email/telefone/CPF/CNPJ", "filtrar lead ruim", "bloquear gmail no form", "validação de form", "máscara de campo". Também acione automaticamente ao detectar uma tag <form> ou inputs de email/telefone/documento numa LP recém-criada. Classifica B2B vs B2C pela copy e aplica a matriz certa (B2B bloqueia webmail + valida CNPJ; B2C aceita gmail + valida CPF). Suporta saída inline ou embed externo via iframe para GreatPages.
area: criativo
author: oandrezinhu
version: 1.0.0
---

# Criativo · Validação de Forms

Esta skill pega uma landing page com formulário e injeta validação de leads pronta nos campos: **email, telefone, CPF e CNPJ**. O objetivo é filtrar lead ruim na origem (webmail pessoal em form B2B, telefone fake, CPF/CNPJ inválido, domínio de email inexistente) sem precisar de API paga.

A biblioteca de validação já existe pronta em `assets/validacao-forms.js`. Seu trabalho é: detectar o form, classificar B2B/B2C, confirmar com o usuário, marcar os campos e plugar a lib.

## Quando usar

- O usuário criou/colou uma LP em HTML que tem `<form>` ou inputs de lead (email, telefone, CPF/CNPJ).
- O usuário pede explicitamente validação, máscara ou filtro de campos.
- Logo após gerar uma LP de captação (a skill entra como passo de qualidade do form).

Se a LP **não tem formulário**, não faça nada — avise que não há campos pra validar.

## Matriz de validação (decisão central)

| Campo | B2B (revendedor, distribuidor, PJ) | B2C (influencer, consumidor, PF) |
|---|---|---|
| **Email** | corporativo: bloqueia webmail grátis (gmail, hotmail, uol…) + disposable + MX check | leve: só sintaxe + MX check (**aceita** gmail/hotmail) |
| **Telefone** | DDD válido + formato BR | DDD válido + formato BR |
| **CPF** | opcional (se o form pedir) | módulo 11 |
| **CNPJ** | módulo 11 | não pede |
| **Estado / Cidade** | cascata IBGE (cidade depende da UF) | cascata IBGE (cidade depende da UF) |

A diferença que mais importa: **em B2B o email bloqueia webmail pessoal; em B2C nunca bloqueia** (todo influencer/consumidor usa gmail). Errar isso mata conversão.

## Workflow

### Etapa 1 — Detectar o form e classificar (auto + confirma)

1. Leia o HTML da LP. Procure `<form>`, `<input>`, `<textarea>` ou campos de lead. Liste os campos encontrados (nome, email, telefone, documento…).
2. Classifique **B2B vs B2C** lendo a copy:
   - Sinais de **B2B**: "revendedor", "distribuidor", "lojista", "CNPJ", "sua empresa", "atacado", "seja um parceiro", "representante".
   - Sinais de **B2C**: "influencer", "creator", "você", "pessoal", "consumidor", "cadastre-se", "participe", linguagem direta ao indivíduo.
   - Na dúvida, assuma B2C (mais conservador — não bloqueia ninguém por engano).
3. **Mostre o diagnóstico e peça confirmação** antes de mexer no código. Formato:

```
Detectei na LP:
  • Formulário: sim (1 form, 4 campos)
  • Campos: nome, email, telefone (WhatsApp), CNPJ
  • Tipo inferido: B2B (copy fala "seja um revendedor" + pede CNPJ)

Vou aplicar:
  • email → corporativo (bloqueia gmail/hotmail) + MX
  • telefone → DDD + formato BR
  • CNPJ → módulo 11

Confirma? (ou me diz se é B2C / quais campos ajustar)
```

Só prossiga após o "ok". Se o usuário corrigir o tipo ou os campos, respeite.

### Etapa 2 — Marcar os campos

Em cada input relevante, adicione o atributo `data-validate` com o tipo certo:

- `data-validate="email"`
- `data-validate="telefone"`
- `data-validate="cpf"`
- `data-validate="cnpj"`
- `data-validate="documento"` → quando o mesmo campo aceita CPF **ou** CNPJ (alterna sozinho pelo nº de dígitos)
- `data-validate="estado"` → `<select>` de UF (gate do submit; use as 27 siglas como `<option>`)
- `data-validate="cidade"` + `data-uf="ID_DO_SELECT_ESTADO"` → `<select>` de cidade que se preenche sozinho com os municípios da UF escolhida (lista oficial do IBGE). Comece o select `disabled` com um placeholder; a lib libera ao escolher o estado. Se o IBGE cair, o campo vira texto livre (não trava o lead).

Exemplo da dupla estado/cidade:

```html
<select name="estado" id="uf" data-validate="estado" required>
  <option value="" disabled selected>UF</option>
  <option>AC</option><option>AL</option><!-- ...as 27... --><option>TO</option>
</select>

<select name="cidade" id="cidade" data-validate="cidade" data-uf="uf" required disabled>
  <option value="" disabled selected>Escolha o estado primeiro</option>
</select>
```

> A cascata estado→cidade usa internet (API gratuita do IBGE) — diferente de CPF/telefone, que são 100% locais. Para form totalmente offline, troque por um JSON de municípios embutido.

E defina o modo no `<form>` (ou no `<body>` se não houver form explícito):

- `<form data-mode="b2b">` → email bloqueia webmail
- `<form data-mode="b2c">` → email aceita gmail

A lib cuida do resto: máscara enquanto digita, validação no blur, mensagem inline abaixo do campo, e trava o botão de submit enquanto houver campo inválido.

### Etapa 3 — Plugar a biblioteca (escolher inline ou iframe)

Copie `assets/validacao-forms.js` **e** `assets/validacao-forms.css` desta skill pra junto da LP (ou cole inline: o CSS num `<style>` no `<head>`, o JS num `<script>` no fim do `<body>`).

**Decisão de hospedagem:**

- **LP em HTML normal / Vercel / WordPress (bloco de código):** inclua o script inline ou como arquivo. Funciona direto.
- **GreatPages:** o GP **strippa scripts inline e intercepta inputs**. Não dá pra validar campos nativos do GP. Nesse caso, monte o **formulário inteiro como página HTML standalone** (campos + lib + submit), hospede externo (Vercel) e **embede via iframe** no GreatPages. Veja o padrão de embed em iframe na skill `embed` e na referência de forms da V4. Avise o usuário que o form precisa ser externo.

> Contexto V4: forms complexos no GreatPages sempre quebram inline — por isso o caminho de iframe externo é o default quando o destino é GP.

### Etapa 3.5 — Estabilidade de layout (mobile-first)

Validação boa com layout ruim ainda perde lead: form que "pula" quando a mensagem aparece, ou cujo botão some embaixo da dobra no celular, mata conversão. Junto da validação, aplique o `assets/validacao-forms.css` e garanta **4 coisas** (especialmente no mobile, que é a maioria do tráfego):

1. **Altura travada, sem pular** — cada campo reserva o espaço da mensagem de erro antes de ela existir (a lib já cria o `.v4-msg` com `min-height` na carga). Quando a validação dispara, nada se desloca na tela.
2. **Rolagem dentro do form** — se o form é mais alto que a tela, ele ganha `max-height` + rolagem interna (`overflow-y:auto` + `overscroll-behavior:contain`), em vez de empurrar a página inteira. O contexto do lead (headline, prova social) continua no lugar.
3. **CTA sempre visível** — o botão de envio fica num rodapé fixo (`.v4-form-footer`, `position:sticky; bottom:0`), colado no fim do form. O lead nunca precisa rolar pra achar o botão.
4. **Mobile-first e responsivo** — largura fluida com teto (`width:100%; max-width:480px`), alturas em `svh` (conta a barra do navegador no celular), inputs com `min-height:44px` e `font-size:16px` (evita zoom automático do iOS).

Estrutura HTML que ativa o layout estável:

```html
<form class="v4-form" data-mode="b2b">
  <div class="v4-form-body">
    <!-- todos os campos aqui -->
  </div>
  <div class="v4-form-footer">
    <button type="submit">Enviar</button>
  </div>
</form>
```

Se a LP já tem CSS próprio do form, **preserve as classes `.v4-form` / `.v4-form-body` / `.v4-form-footer`** (são elas que dão a altura travada, a rolagem interna e o CTA fixo) e adapte só cores, fontes e espaçamento.

### Etapa 4 — Validar o resultado

Antes de entregar, confira:
- Cada campo de lead tem o `data-validate` certo.
- O `data-mode` bate com a classificação (b2b/b2c).
- O `<script>` da lib está incluído **depois** do form no DOM; o CSS no `<head>`.
- O botão de submit tem `type="submit"` ou é um `<button>` sem `type="button"` (a lib trava ele).
- **Layout:** o form usa `.v4-form` + `.v4-form-body` + `.v4-form-footer`; altura travada (não cresce indefinidamente), rolagem interna se passar da tela, CTA fixo no rodapé.
- **Mobile:** abra em viewport estreito (~390px). O form cabe, o botão fica visível, e validar um campo não faz a tela saltar.
- Teste mental rápido: gmail num form B2B deve bloquear; gmail num B2C deve passar.

## Exemplo completo

**Input:** LP de captação de revendedores com form de nome, email, WhatsApp e CNPJ.

**Diagnóstico (Etapa 1):** B2B (copy "seja um revendedor oficial" + pede CNPJ). Usuário confirma.

**Output (trecho marcado):**

```html
<link rel="stylesheet" href="validacao-forms.css">

<form class="v4-form" data-mode="b2b" id="lead">
  <div class="v4-form-body">
    <input name="nome" placeholder="Seu nome" required>
    <input name="email" data-validate="email" placeholder="email@suaempresa.com.br" required>
    <input name="whats" data-validate="telefone" placeholder="(11) 99999-9999" required>
    <input name="cnpj" data-validate="cnpj" placeholder="00.000.000/0000-00" required>
  </div>
  <div class="v4-form-footer">
    <button type="submit">Quero ser revendedor</button>
  </div>
</form>

<script src="validacao-forms.js"></script>
```

Resultado: `joao@gmail.com` → bloqueado ("use o email da sua empresa"); `joao@empresa.com.br` com domínio inexistente → bloqueado no MX; CNPJ com dígito errado → bloqueado; telefone sem DDD → bloqueado. Botão fica travado até tudo passar.

## Referência de implementação

A lógica de email (FREE_PROVIDERS, DISPOSABLE, MX check) tem um sandbox visual de teste em `v4/hub/projetos/teste-email-corporativo/index.html` — útil pra demonstrar a validação de email pro cliente ou debugar a blocklist. A lib desta skill é a versão consolidada e ampliada (email + telefone + CPF + CNPJ).

## Notas

- **Sem API paga.** Tudo roda local + 1 chamada grátis ao DNS do Google (MX). Se quiser SMTP ping ou "did you mean", aí entra Kickbox/ZeroBounce/Abstract — fora do escopo desta skill.
- **MX com fallback:** se o DNS falhar, o email não é travado (degrada gracioso — não trava lead por instabilidade de rede).
- **Role-based** (contato@, vendas@) não bloqueia por padrão; em B2B muitas vezes o lead manda o email comercial mesmo. Se o cliente quiser barrar, ajuste manualmente.
