# Figma: construção nativa e contrato de edição

## O que significa editável nesta skill

| Elemento | Entrega | Limite a declarar |
|---|---|---|
| Headline, apoio, oferta, CTA | Nós TEXT, fontes disponíveis, conteúdo modificável | Efeito vetorial especial não tem a mesma edição de texto |
| Formas, linhas, fundos gráficos | Formas/vetores nativos e propriedades editáveis | Evitar rasterização para imitar efeito simples |
| Produto/personagem/objeto | Camada de imagem individual com recorte/máscara | Pixels e detalhes internos continuam raster |
| Fotografia/cenário | Imagem substituível, corte e posição ajustáveis | Não prometer edição interna por objeto |
| Logo | Ativo oficial separado, vetor se o original for vetor | Bitmap não vira vetor pela importação |
| Sombras e tratamentos | Efeitos nativos quando adequados; camada independente quando necessário | Reflexos complexos podem exigir ativo raster |

“Totalmente editável” exige verificar o contrato por elemento. A mera contagem de camadas não basta. Mantenha o arquivo limpo e semanticamente organizado, sem milhares de fragmentos de vetor gerados automaticamente.

## Árvore sugerida, adaptável ao conteúdo

```text
Marca / Oferta / 1080x1350 / v01 [FRAME]
  01 Fundo [FRAME ou RECTANGLE]
    Cor base
    Cenário [IMAGE fill]
  02 Cena [FRAME]
    Sombra do produto
    Produto original [IMAGE fill + máscara se necessária]
    Objeto de apoio [IMAGE fill ou VECTOR]
  03 Mensagem [AUTO LAYOUT]
    Headline [TEXT]
    Apoio [TEXT, se existir]
    Oferta [TEXT, se existir]
  04 Ação [AUTO LAYOUT, se existir]
    Fundo do CTA [forma]
    CTA [TEXT]
  05 Marca [FRAME]
    Logo oficial
  06 Acabamento [FRAME, se necessário]
    Textura ou overlay
```

A ordem é conceitual; confira visualmente o empilhamento no painel do Figma e a oclusão. Crie só camadas que a peça usa. Não force CTA, preço ou logo inventado se não fizerem parte do conteúdo. Guias, cópias de teste e referências ficam fora do frame exportado.

## Integração disponível nesta implementação

Capacidade consultada em 15/09/2026: `use_figma` do conector Figma aceita JavaScript para criar e ler nós nativos em arquivos Design. As instruções do conector podem mudar; descubra ferramentas e leia `figma-use` em cada ambiente antes de executar. Se existir criação de arquivo, siga sua orientação própria. Não use uma chave de arquivo de outro cliente como destino padrão.

- Inspecione páginas e destino; selecione a página via `await figma.setCurrentPageAsync(page)` nas chamadas necessárias.
- Faça descoberta de fontes, carregue cada família/peso antes de mutar texto e use largura/auto-resize que permitam quebra de linha.
- Faça montagem em pequenos lotes e retorne IDs de todos os nós criados/alterados. Guarde estado no projeto, não em APIs de plugin não suportadas.
- Importação de imagens depende da rota suportada pelo conector: siga sua documentação atual. Na versão consultada, `createImageAsync`, `loadAllPagesAsync` e `setPluginData` não são suportados por `use_figma`.
- Não use captura de webpage como substituto de uma peça publicitária nativa. Não assuma que SVG/PDF importado preservou textos: leia os tipos de nós após importar.
- Em caso de erro, examine mensagem e estado antes de ajustar. Não repita cegamente a mesma chamada ou crie sucessivas cópias do anúncio.

## Manifesto + snapshot para auditoria

Depois da construção, salve dois arquivos JSON no projeto. O manifesto descreve a intenção; o snapshot registra a árvore real lida do frame. Não produza o snapshot a partir do plano ou de valores fictícios.

Manifesto mínimo (valores abaixo são exemplos de esquema, não IDs reais):

```json
{
  "frameId": "ID_RETORNADO",
  "width": 1080,
  "height": 1350,
  "texts": [{"role":"headline","ids":["ID_TEXT"],"expected":"Copy aprovada"}],
  "separateElements": [
    {"role":"produto","id":"ID_PRODUTO","allowedTypes":["RECTANGLE","FRAME"]},
    {"role":"cenario","id":"ID_CENARIO","allowedTypes":["RECTANGLE"]}
  ]
}
```

Inclua em `texts` todos os blocos da copy final, inclusive CTA/oferta quando presentes. `ids` suporta uma headline dividida em poucos nós; a ordem da lista deve ser a ordem de leitura. Texto em rótulo original raster é um limite declarado do produto, não uma headline editável.

Em `separateElements`, inclua todos os elementos que devem mover/trocar independentemente. Não use o mesmo nó ou um ancestral do outro para fingir duas camadas separadas.

Snapshot normalizado:

```json
{
  "source": "figma-live",
  "fileKey": "CHAVE_REAL",
  "capturedAt": "DATA_ISO_DA_LEITURA",
  "root": {
    "id":"ID_RETORNADO", "type":"FRAME", "name":"Marca / Oferta",
    "width":1080, "height":1350, "visible":true, "opacity":1, "locked":false,
    "children":[
      {"id":"ID_TEXT","type":"TEXT","name":"Headline","characters":"Copy aprovada",
       "width":900,"height":140,"visible":true,"opacity":1,"locked":false,
       "hasMissingFont":false,"children":[]}
    ]
  }
}
```

Para coletar, traverse somente o frame de IDs verificados via Plugin API e projete propriedades serializáveis: id, type, name, width, height, visible, opacity, locked, children; para TEXT, characters e hasMissingFont. Respeite as instruções de leitura/carregamento do conector. Inclua image fills e dados de fontes em um relatório adicional se necessário, mas não exponha credenciais ou bytes enormes.

Execute:

```text
python scripts/audit_layers.py snapshot.json manifesto.json --out auditoria.json
```

O comando retorna código 1 quando falha e 0 quando os critérios estruturais verificados passam. `source=figma-live` é apenas um rótulo de proveniência; o script não autentica a origem. Só atribua verificação real quando a leitura de ferramenta aconteceu e há registro dela. O auditor não detecta oclusão por outra camada, clipping de máscara, contraste, raster com texto embutido, fonte substituída por aproximação ou legibilidade. Todos dependem da inspeção visual e do teste de edição.

## Teste real de edição

Na cópia temporária, carregue as fontes e altere a headline; mova a camada do produto se existir; altere uma cor nativa; oculte o elemento de cena escolhido. Capture a cópia, confirme mudanças independentes e remova somente a cópia criada para teste. Mantenha o anúncio final intacto. Sem imagem/produto numa peça tipográfica, registre esse teste como não aplicável, não como sucesso inventado.

Sem acesso ao Figma, entregue ativos e instruções como preparação. Um JSON, script, HTML, SVG ou ZIP não equivale a um arquivo Figma entregue e validado.
