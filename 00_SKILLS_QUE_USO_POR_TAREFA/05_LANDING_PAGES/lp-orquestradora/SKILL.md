---
name: lp-orquestradora
description: 'Orquestra a landing page do time de criação da V4 Alfradique pelo POP de landing page. Lê a tarefa do Ekyte, confere copy e briefing, pede ao humano só a página de referência, monta a LP em HTML, CSS e JS com movimento chamando as skills de base na ordem, confere em 375 e 1440 px, sobe como rascunho no V4 Pages e comenta a prévia na tarefa. Também faz ajuste em LP que já existe. Use quando o pedido for "faz a LP da tarefa 11071712", "/lp-orquestradora 11071712", "landing page da tarefa X", "ajusta a LP da tarefa X", ou quando a rotina diária de LP achar uma tarefa nova. Só V4 Pages. Nunca publica.'
effort: high
---

# Orquestradora de LP

Segue o POP "Criação de landing page" do time de criação (Google Doc `1BUErmGfDNt9lR4KacDst-0Of_dXOsjwOwf9AhC3qm6k`). Se este arquivo e o POP discordarem, vale o POP: siga o POP e avise.

Responda sempre em português, com frases curtas.

```
1 Ler a tarefa -> 2 Preparar a pasta -> PARADA: pedir a referência -> 3 Montar -> 4 Subir rascunho -> 5 Entregar
   (Ekyte)        (copy, marca, fotos)   (único pedido ao humano)      (skills)    (V4 Pages)          (comentário)
```

## Regras que não se quebram

1. **Copy intocável.** Use 100% do texto, na ordem. Não reescreva, não resuma, não invente título, parágrafo ou CTA. Só pode escrever microtexto funcional, como erro de formulário, e ele vai listado na entrega.
2. **Copy com trecho entre colchetes ou provisório volta ao PO.** Não complete nem "melhore".
3. **Só V4 Pages.** Página nova: `pages_import_html`. Ajuste: `pages_html_get` e `pages_html_sync`. Nunca chame `pages_publish`, `pages_unpublish`, `ab_tests_start` nem mude domínio. Quem publica é o time de tecnologia, depois da aprovação do cliente.
4. **No Ekyte, só ler e comentar.** Nunca mude fase, responsável, datas ou status, nem conclua a tarefa.
5. **Toda LP tem página de referência, escolhida pelo humano.** Sem ela, não monte a página. A referência guia layout, movimento e ritmo. Textos, cores, fotos e marca vêm sempre do cliente.
6. **Movimento desde a primeira versão:** rolagem suave, elementos que entram com a rolagem e destaque nos CTAs. O conteúdo nunca pode ficar invisível: com "reduzir movimento" ligado ou sem JavaScript, tudo aparece parado.
7. **Código em HTML, CSS e JavaScript, sem framework.** As skills de base sugerem React e Tailwind: ignore essa parte. Bibliotecas por CDN são permitidas, como GSAP com ScrollTrigger e Lenis.
8. **Imagens:** fotos reais do cliente são a base. Só gere ou corrija imagem com IA se a tarefa disser que o cliente permite, e o produto fica igual ao real. Liste o que é IA.
9. **Integração não trava:** domínio, destino do lead, pixel e WhatsApp podem faltar. Deixe o botão sem destino e liste na entrega.
10. **Sem segredos:** nenhuma senha ou token em arquivo, conversa ou comentário.

## Pastas e registros fixos

- **Onde a LP fica guardada:** no Drive do cliente, em `07 - Design / <nºtarefa>`, como manda o POP de governança. Nada fica só no computador.
- **Pasta de trabalho:** `C:/Users/DELL/Downloads/LPs/<nºtarefa>/`, com o mesmo nome da pasta do Drive. Dentro: `<nºtarefa>_LP/` (o `index.html` e o que ele usa), `<nºtarefa>_LP.zip`, `prints/`, `referencia/`, `copy/`, `marca/`, `fotos/` e `ficha.md`. Ela serve para montar e conferir a página; a cópia que vale é a do Drive.
- **Registro da rotina:** `C:/Users/DELL/Downloads/CREATIVE OPS/07_INI-07_LANDING-PAGES/PH-07-F1/registro-tarefas-lp.csv`. Separador `;`. Colunas: `tarefa;cliente;titulo;detectada_em;status;referencia;pagina_v4;previa;atualizado_em;observacao`. Status possíveis: `aguardando_referencia`, `devolvida_ao_po`, `em_producao`, `previa_pronta`, `excecao`. Atualize a linha da tarefa a cada mudança de status.
- **Projeto do V4 Pages:** hoje a conta só tem "Meu projeto" (`468173`). Confirme o projeto com o humano na parada da referência; nunca assuma sem perguntar.

## Etapa 1 — Ler a tarefa

1. Leia a tarefa com `ekyte_get_task` e a fase atual com `ekyte_list_task_flow_phases`.
2. Tire da descrição: objetivo, tipo de página, copy (texto ou link), campos do formulário, destino do lead, página de obrigado, domínio, marca, fotos, referências que o PO já tenha posto e se o cliente permite imagem de IA.
3. Copy em Google Doc: leia pelo conector do Google Drive (`read_file_content`, com o ID que vem depois de `/document/d/` no link). Salve o texto em `copy/copy.md`, sem mudar nada.
4. Confira os insumos com a lista de `referencias/checklist.md` (parte A).
5. **Faltou copy, briefing ou marca, ou a copy tem trecho entre colchetes:** não comente no Ekyte ainda. O conector do Ekyte não vê anexos nem comentários, então o insumo pode estar lá. Leve a lista do que falta para a PARADA. Só comente com o modelo A de `referencias/comentarios-ekyte.md` e marque `devolvida_ao_po` quando o humano disser para devolver ao PO.

## Etapa 2 — Preparar a pasta

1. Crie a pasta de trabalho e a `ficha.md`, com cliente, tarefa, objetivo, seções na ordem da copy, pendências e decisões.
2. **Ache a pasta do cliente no Drive** com `search_files`: primeiro a pasta do cliente pelo nome (o do workspace do Ekyte), depois a `07 - Design` dentro dela (`parentId = '<id>'`). Veja em `capabilities.canAddChildren` se dá para salvar nela. Anote na `ficha.md` o link e se dá para salvar. Se houver mais de uma pasta possível, leve as opções para a PARADA.
3. Marca: procure o MIV no Drive do cliente (pasta `01 - Sobre o cliente / MIV`) pelo conector do Drive. Sem MIV, abra o site e o logo oficiais e tire os hex deles. Nunca invente paleta nem redesenhe o logo.
4. Fotos: salve em `fotos/` as fotos reais citadas na tarefa, como o portfólio do site.
5. Marque `aguardando_referencia` no registro.

## PARADA — pedir a referência

É o único pedido ao humano antes da entrega. Mande uma mensagem curta, uma por tarefa:

> **Tarefa [nº] · [cliente] · [título]**
> Li a copy ([N] seções) e a marca. Falta só a página de referência:
> - o link da página;
> - um print ou uma gravação de tela do efeito que você quer;
> - o que aproveitar dela (ritmo da rolagem, entrada dos elementos, transição entre seções, camadas, carrossel).
>
> [Se a tarefa já tiver referências do PO: "O PO pôs estas referências na tarefa: … Servem ou você manda outra?"]
> Vou criar a página em rascunho no projeto "[projeto]" do V4 Pages. Pode ser?
> Os arquivos vão para [link da pasta `07 - Design` do cliente], na pasta `[nº]`. [Ou: "Não achei a pasta do cliente no Drive, ou não tenho acesso. Vou deixar tudo em `Downloads/LPs/[nº]` para você subir. Se souber a pasta, me mande o link."]
> Pendências que não travam: [lista].
> [Se faltou insumo: "Não achei na tarefa: [itens]. Se está em anexo ou comentário, me mande aqui. Se não existe, diga 'devolve ao PO' que eu comento na tarefa."]

Espere a resposta. Não monte a página antes dela.

## Etapa 3 — Montar a página

1. **Analise a referência antes de tudo.** Abra o link e veja o print ou a gravação. Escreva na `ficha.md`, em até 5 linhas, o que vai aproveitar e o que não conseguiu ver. Se não abrir o site e não houver print, peça o print. Não invente o efeito.
2. **Chame as skills de base, nesta ordem**, com a ferramenta Skill:
   - `landing-page`: confere a estrutura de conversão (ordem das seções, oferta, prova, CTA, formulário) sem mexer na copy;
   - `landing-page-designer`: layout responsivo a partir da marca, da copy e da referência, com microinterações e animação;
   - `design-taste-frontend-v1`: acabamento moderno, sem cara de página feita por IA;
   - `senior-frontend`: código limpo, acessível e rápido.
3. Escreva o site em `<nºtarefa>_LP/`, mobile primeiro. Formulário com os campos do briefing, validação e UTMs ocultas. Destino pendente fica marcado no código e na ficha.
4. **Confira de verdade**, como manda a parte B de `referencias/checklist.md`:
   - rode `python "C:/Users/DELL/.claude/skills/lp-orquestradora/scripts/print_lp.py" "file:///C:/Users/DELL/Downloads/LPs/<nºtarefa>/<nºtarefa>_LP/index.html" --saida "C:/Users/DELL/Downloads/LPs/<nºtarefa>/prints" --nome <nºtarefa> --primeira-tela` (sem `-I`: o Playwright está instalado no usuário);
   - abra e olhe os prints de 1440 e 375;
   - compare o movimento com a referência.
5. Se a leitura estiver confusa, chame `visual-hierarchy`. Antes de subir, chame `heuristic-evaluation`. Corrija o que apontarem sem mexer na copy.
6. Passe o checklist da seção 9 do POP (parte C de `referencias/checklist.md`), item a item. O que falhar, corrija e confira de novo.
7. Marque `em_producao` no registro.

## Etapa 4 — Subir como rascunho no V4 Pages

1. Monte `<nºtarefa>_LP.zip` com o `index.html` na raiz e o que ele usa ao lado.
2. Chame `pages_upload_start`, envie com `curl --fail-with-body -T <nºtarefa>_LP.zip "<upload_url>"` e chame `pages_import_html` com:
   - `title`: `<nºtarefa>_LP · <cliente>`;
   - `id_project`: o projeto confirmado na parada;
   - `upload_id`.
3. Leia o relatório: formulários reconhecidos, imagens pendentes e o que não foi resolvido. Formulário não reconhecido: corrija e suba de novo com `pages_html_sync`.
4. Pegue o link da prévia com `pages_get`.
5. **Conector caiu ou expirou:** peça ao humano para religar e tente de novo na mesma página, sem criar outra do zero. Se não voltar, use o modelo C de `referencias/comentarios-ekyte.md` e marque `excecao`.

## Etapa 5 — Entregar

1. **Salve no Drive do cliente**, se a pasta `07 - Design` deixa salvar:
   - crie a pasta `<nºtarefa>` dentro dela, se ainda não existir (`create_file` com `mimeType` de pasta);
   - suba `<nºtarefa>_LP.zip`, os prints, os arquivos de `referencia/` e a `ficha.md` com `create_file`, `parentId` da pasta `<nºtarefa>` e `disableConversionToGoogleType: true`;
   - para cada arquivo, `python "C:/Users/DELL/.claude/skills/lp-orquestradora/scripts/ref_drive.py" <arquivo>` dá a referência para pôr em `base64Content`;
   - numa nova versão, suba o zip novo com o nome `<nºtarefa>_LP_V2.zip`, como manda a nomenclatura do POP de governança.
2. **Não deu para salvar no Drive:** deixe tudo em `Downloads/LPs/<nºtarefa>` e diga ao humano que falta subir essa pasta para `07 - Design` do cliente.
3. Comente na tarefa com o modelo B de `referencias/comentarios-ekyte.md`.
4. Responda ao humano com o mesmo resumo e os prints.
5. Marque `previa_pronta` no registro, com o ID da página, o link da prévia e onde ficaram os arquivos.
6. Não mova a fase. O humano confere no celular de verdade e segue o fluxo do POP.

## Ajuste em página que já existe

1. Ache a página no V4 Pages (`pages_list` no projeto, pelo título `<nºtarefa>_LP` ou pelo link). Se ela não estiver no V4 Pages, pare e avise: fica fora desta skill.
2. Leia o pedido como lista: o que mudar e o motivo.
3. `pages_html_get` (anote a `revision`), mude só o que foi pedido, `pages_html_sync` com a `revision`.
4. Preserve todos os atributos `data-gp-*` e `data-conversao`. Nunca use `accept_conversion_loss` sem o humano pedir.
5. Comente na tarefa o que mudou, item por item, com o link da prévia.

## Modo rotina (verificação diária)

A rotina "Verificar tarefas de LP no Ekyte" roda nos dias úteis às 9h e usa esta seção. Ela só pega tarefa que está com a pessoa que usa a skill, na etapa de criação.

**Pessoa que usa a skill:** Sarah Souza, `c8f22286-183f-4885-b663-8b215bba1e5b`. Quando outro designer instalar a skill, troque pelo nome e pelo ID dele (`ekyte_list_users` com `search`).

1. Leia o registro. Tarefa que já está nele não começa de novo.
2. Liste com `ekyte_list_tasks`, `status` 10, `executor_id` da pessoa e `response_format` "json", três vezes: `search` "LP", `search` "landing" e `search` "site". Junte sem repetir. O `executor_id` funciona; os filtros de tipo e de data não.
3. **É tarefa de LP** quando o título tem "LP", "landing page" ou "site", ou o tipo é de landing page (como "Otimização/Criação LP de conversão com botão de WhatsApp", "Criação de landing page", "LANDING PAGE" ou "Landing Page - Alteração/Modificação").
4. **Não é:** título que começa com "CREATIVE OPS" (tarefas do projeto), e tarefas de tráfego, rastreamento, pixel, Meta Ads, Google Ads ou análise de concorrente, mesmo com "LP" ou "site" no título.
5. **Só entra se a etapa atual for de criação.** É de criação a etapa com "Criação" ou "Execução" no nome, ou a que se chama só "Design". Não vale "Revisão design" nem "Aprovação design". As que já conhecemos, pelo `phase_id`:
   - `91930` Execução (fluxo "Padrão de Tarefas Alfradique & Co");
   - `3561` Design (fluxo "Padrão V4");
   - `88692` Execução Criativo [DES] (fluxo "Flagship");
   - outro `phase_id`: veja o nome com `ekyte_list_task_flow_phases`.
6. Tarefa fora da etapa de criação não entra no registro, e a rotina olha de novo no dia seguinte.
7. Para cada tarefa que entrou, uma de cada vez: acrescente a linha no registro e faça a Etapa 1, a Etapa 2 e a PARADA. O humano responde na conversa da rotina, e você continua daí.
8. Tarefa do registro em `aguardando_referencia` com `detectada_em` de outro dia: lembre o humano no fim da mensagem, com o número e o cliente.
9. Sem tarefa nova e sem lembrete, a mensagem é só "Nenhuma tarefa nova de LP hoje."

## Ao terminar

Devolva: o link da prévia, os prints conferidos, o que aproveitou da referência, os microtextos que a IA escreveu, os botões sem destino, o que é IA e o que não deu para testar (envio real do lead e celular de verdade).
