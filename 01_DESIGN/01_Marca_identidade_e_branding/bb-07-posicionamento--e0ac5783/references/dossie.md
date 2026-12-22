# Dossiê da Marca: convenção compartilhada BB

Todas as skills BB leem e escrevem no mesmo lugar para que cada etapa construa sobre a anterior, em vez de recomeçar do zero e repetir clichês. Este arquivo define esse lugar e o formato.

## Onde fica

Uma pasta por marca: `marcas/<slug-da-marca>/` dentro da pasta de trabalho atual (ou onde a pessoa indicar). Se não houver sistema de arquivos disponível (ex.: chat sem ferramentas de arquivo), entregue o mesmo conteúdo na resposta, com os mesmos títulos, e peça para a pessoa guardar.

```
marcas/<slug>/
├── ficha.md              # estado atual da marca em 1 página (todas as skills atualizam)
├── 00-dossie.md          # matéria-prima: fatos, falas, histórias, provas, recusas, tensões
├── 02-proposito.md
├── 03-visao-missao.md
├── 04-valores.md
├── 05-persona.md
├── 06-diferencial.md
├── 07-posicionamento.md
├── 08-personalidade.md
├── 09-mensagem-central.md
├── 10-historia.md
├── 11-nome.md
├── 12-tagline.md
├── 13-identidade-visual.md
├── 14-presenca.md
├── 15-brand-book.md
└── auditorias/AAAA-MM-DD-<tema>.md
```

## Ao começar qualquer skill BB

1. Procure `marcas/*/ficha.md`. Se existir uma marca correspondente, leia `ficha.md` e `00-dossie.md` antes de qualquer coisa, e depois os arquivos das etapas das quais esta depende (ver `metodo.md`).
2. Se não existir, crie a pasta. Se a pessoa trouxe material (site, briefing, transcrição, avaliações, planilhas, documentos), extraia a matéria-prima para `00-dossie.md` antes de produzir declarações.
3. Nunca contradiga silenciosamente uma decisão marcada como **aprovada** na ficha. Se a etapa atual revelar um conflito, aponte-o e proponha o ajuste.

## Etiquetas de evidência

Toda afirmação relevante no dossiê e nas justificativas recebe uma etiqueta. Isso é o que permite separar marca verdadeira de marca inventada.

- **[FATO]**: verificável (dado, data, número, processo existente, contrato, prêmio).
- **[CLIENTE]**: fala ou comportamento real de cliente (avaliação, entrevista, depoimento, objeção ouvida pelo comercial). Preserve as palavras exatas entre aspas.
- **[FUNDADOR]**: crença, história ou intenção declarada por quem lidera.
- **[OBSERVADO]**: algo que você percebeu no material (padrão no site, contradição entre discurso e prática).
- **[HIPÓTESE]**: inferência sua que precisa de validação.
- **[ASPIRAÇÃO]**: o que a marca quer ser mas ainda não é.

## Formato do `00-dossie.md`

```markdown
# Dossiê — <Marca>
Atualizado em: AAAA-MM-DD | Fontes: <lista>

## Fatos do negócio
## Origem e momentos marcantes   (histórias específicas, com quem, quando, o que mudou)
## Crenças e inconformismos do fundador   (o que acha errado no setor; o que se recusa a fazer)
## Como a marca realmente trabalha   (rituais, etapas, mecanismos, detalhes que ninguém vê)
## Palavras do cliente   (citações literais: dores, elogios, comparações, objeções)
## Provas   (resultados, cases, números — com status: validado / precisa validar)
## Recusas e limites   (clientes, práticas, atalhos que a marca não aceita)
## Tensões e contradições   (onde discurso e prática divergem; dilemas)
## Concorrência e alternativas   (inclui "não fazer nada" e "fazer internamente")
## Lacunas   (o que ainda não sabemos e como descobrir)
```

## Formato da `ficha.md`

```markdown
# Ficha da marca — <Marca>
| Elemento | Declaração atual | Status | Arquivo |
|---|---|---|---|
| Propósito | ... | rascunho / provisório / aprovado | 02-proposito.md |
...
## Próximo passo recomendado
```

Status: **rascunho** (gerado, ainda não discutido), **provisório** (discutido, falta validar com evidência ou com a liderança), **aprovado** (a pessoa confirmou).

## Ao terminar qualquer skill BB

1. Grave o arquivo da etapa com: decisão recomendada, alternativas consideradas, espantalho genérico, tabela de testes, evidências usadas, perguntas em aberto.
2. Acrescente ao `00-dossie.md` qualquer matéria-prima nova que surgiu.
3. Atualize a linha correspondente da `ficha.md` e o "Próximo passo recomendado".
