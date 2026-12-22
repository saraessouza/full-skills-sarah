---
name: image-prompt-generator
description: "Use this skill whenever the user wants to generate, edit, or batch-produce image prompts — whether for concept art, product shots, hero images, realistic photography-style renders, or any visual asset. Triggers include: \"gera um prompt de imagem\", \"quero criar uma imagem de\", \"prompt para foto de produto\", \"editar imagem\", \"inpainting\", \"preciso de prompts em lote\", \"gera um JSON de prompt\", or any request to produce structured image generation instructions. Always use this skill when the user wants prompts that will feed into tools like Midjourney, DALL-E, Firefly, Stable Diffusion, or any AI image generator — including single prompts, JSONL batches, and edit-mode prompts."
---

# Image Prompt Generator

Skill para gerar prompts de imagem com aprovação prévia em português, saída em texto ou JSONL.

---

## Fluxo Obrigatório

### 1. Decisão: generate / edit / batch

| Situação | Modo |
|---|---|
| Usuário fornece imagem de entrada ou usa palavras como "editar", "retocar", "trocar fundo", "remover objeto" | **edit** |
| Usuário precisa de muitos prompts/variantes diferentes | **batch** |
| Todos os outros casos | **generate** |

### 2. Coleta de inputs

Antes de qualquer prompt, colete:
- Conceito / descrição do que a imagem deve comunicar
- Produto, personagem ou cena principal
- Referências visuais (se houver)
- Texto exato que deve aparecer na imagem (verbatim)
- Lista de restrições / o que evitar
- Destino do prompt (Midjourney, DALL-E, Firefly, SD, etc.)
- Formato de saída: texto simples ou JSON/JSONL

### 3. Resumo em português — SEMPRE antes do prompt

Antes de gerar qualquer prompt, escreva um **resumo curto em português** do que será gerado. Estrutura:

```
📸 **Resumo da imagem**
[2–4 linhas descrevendo: o que é, o que está no centro, o clima/estilo, para que serve]

Aprovar para gerar o prompt? (s/n)
```

Aguarde aprovação explícita antes de continuar.

### 4. Geração do Prompt

#### Modo: texto simples (padrão)
Gere o prompt diretamente em inglês, seguindo a estrutura abaixo.

#### Modo: JSON/JSONL (quando o destino exigir ou o usuário pedir)
Use a estrutura JSONL de referência abaixo.

---

## Estrutura de Prompt Realista (Referência Canônica)

Para imagens com fotorrealismo alto (produto, editorial, commercial), decomponha SEMPRE nesta ordem:

```jsonl
{
  "scene": "Descrição da cena principal — o que está acontecendo, onde, com o quê",
  "hero": "Elemento central: produto, personagem, objeto — posição, estado, destaque",
  "lighting": "Fonte, temperatura de cor (K), direção, qualidade (difuso/duro), sem fill artificial",
  "camera": "Câmera + lente + abertura (ex: ARRI Alexa Mini LF, Zeiss 85mm T1.5)",
  "exposure": "Estilo de exposição: flat log, low contrast, no HDR, muted saturation",
  "grain": "ISO e tipo de grão (ex: organic grain ISO 4000)",
  "movement": "Câmera estática, handheld, gimbal, traveling",
  "mood": "Palavras-chave de emoção/confiança/atmosfera",
  "avoid": ["lista", "de", "elementos", "proibidos"]
}
```

**Exemplo canônico (baseado no prompt de referência do usuário):**

```jsonl
{
  "scene": "Interior de um contêiner de carga com dezenas de caixas de papelão empilhadas em fileiras organizadas do chão ao teto",
  "hero": "Caixa de iPhone Apple lacrada, nova, em pé no centro do frame, levemente à frente das outras, iluminada por uma fresta de luz fria vinda da porta do contêiner",
  "lighting": "Luz natural fria vinda da fresta da porta, 6000K, flat e direcional, sem luz artificial",
  "camera": "ARRI Alexa Mini LF com Zeiss 85mm T1.5",
  "exposure": "Flat log exposure, low contrast, no HDR, muted saturation",
  "grain": "Organic grain ISO 4000",
  "movement": "Handheld com leve oscilação",
  "mood": "Organizado, profissional, confiável",
  "avoid": ["luz artificial de preenchimento", "reflexos dramáticos", "caixas soltas", "HDR"]
}
```

---

## Modo Batch

Quando o usuário precisar de múltiplos prompts:

1. Liste todos os conceitos em português e peça aprovação do conjunto
2. Após aprovação, gere um arquivo `.jsonl` com um job por linha
3. Salve em `/tmp/batch_prompts.jsonl`
4. Retorne o arquivo para download

---

## Regras de Qualidade

- Nunca invente requisitos criativos que o usuário não pediu
- Texto verbatim na imagem deve aparecer entre aspas simples no campo `"text_in_image"`
- Para edições: listar explicitamente os **invariantes** (o que NÃO pode mudar)
- Prompts em inglês, resumos e aprovação em português
- Imagens para produto físico: sempre incluir estado do produto (novo, lacrado, usado, etc.)
- Para o contexto HGL (Juan): aplicar automaticamente o estilo de câmera padrão abaixo

---

## Estilo Padrão HGL (Juan / @brandbyjota)

## Estilo Padrão HGL (Juan / @brandbyjota)

Quando o usuário não especificar câmera/luz e o contexto for produto brasileiro:

Camera: ARRI Alexa Mini + Zeiss 85mm T1.5
Light: single large softbox camera-left, warm diffused 5500K
Exposure: flat log, no HDR, muted saturation
Grain: organic grain
Skin tones: Brazilian
Environment: common Brazilian environments
Product: always new/unused, centered in frame
Avoid: artificial rim light, HDR, soft focus background blur
Feel: small Brazilian production

### UGC / Influencer — Regras aprendidas em sessão

Aplicar quando o contexto for retrato de influencer ou UGC creator:

**Modelo (pessoa):**
- Brasileira, 23–26 anos, naturalmente bonita — não perfeição de IA
- Traços harmoniosos sem simetria artificial
- Pele com textura leve e visível — poros sutis, sem airbrushing, sem plastic smoothing
- Cabelo solto com volume natural, levemente bagunçado
- Olhando diretamente para a câmera — eye contact real, sem pose forçada
- Roupa: confirmar com usuário antes

**Classe social / ambiente:**
- Classe média alta → quarto arrumado e sofisticado
- Elementos: cabeceira estofada em linho ou veludo, roupa de cama premium (branca/off-white), iluminação ambiente quente, decor minimalista curado (vaso seco, livro de arte, objeto de design)
- Sem bagunça, sem itens genéricos de IKEA, sem visual de quarto universitário
- Referência visual: apartamento de Pinheiros/Itaim — clean, curado, aspiracional mas não ostensivo

**Realismo anti-IA:**
- Sempre incluir: `photojournalism skin quality, subtle pores, not retouched, candid beauty`
- Sempre evitar: `plastic skin, AI perfection, ring light reflections, studio feel, heavy makeup`

**Formato padrão UGC:** `portrait_9_16`
**Referência de plataforma:** estética TikTok/Reels brasileira 2024–2025

---

## Output Final

Após aprovação e geração, sempre entregue:

1. O prompt final (texto ou JSON)
2. As flags/parâmetros usados (versão do modelo, aspect ratio, etc.)
3. Observações de iteração (se houve mudança em relação ao rascunho)