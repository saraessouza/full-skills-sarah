---
name: ee-s5-organizar-drive
description: "Organiza e disponibiliza no Google Drive todo o conteúdo apresentado ao cliente durante projetos de diagnóstico e planejamento de marketing. Use obrigatoriamente na quinta semana, antes do encerramento do projeto, para consolidar entregáveis, validar acessos e registrar o link final."
---

# Organizar e disponibilizar o Drive

Executar esta tarefa na semana 5 de todo projeto de diagnóstico ou planejamento de marketing, tenha ou não módulo de vendas. Não marcar o projeto como concluído antes desta tarefa.

## Entradas obrigatórias

1. Ler `clientes/{slug}/client.json`.
2. Inventariar `clientes/{slug}/outputs/`, pastas semanais e materiais efetivamente apresentados ao cliente.
3. Consultar `client.json.history[]` e a base de conhecimento para identificar apresentações, relatórios, planos e arquivos complementares compartilhados em reuniões.
4. Confirmar a conta e uma pasta-mãe de destino no Google Drive que já esteja compartilhada com o contato do cliente. Se não houver acesso ao Drive ou a pasta-mãe ainda não estiver compartilhada, parar antes da publicação e solicitar o link ou o compartilhamento necessário.

## Checkpoints

### 1. Inventário

Montar uma lista com nome do arquivo, semana, tipo, versão, data de apresentação e status (`incluir`, `duplicado`, `rascunho` ou `interno`). Não incluir rascunhos, dados brutos sensíveis, credenciais ou materiais exclusivamente internos.

### 2. Estrutura e nomenclatura

Organizar a pasta final:

```text
{Cliente} - Diagnóstico e Planejamento de Marketing/
  00 - Leia-me e índice/
  01 - Diagnósticos/
  02 - Pesquisa e posicionamento/
  03 - Planejamento e plano de ação/
  04 - Materiais apresentados/
  05 - Anexos aprovados/
```

Usar nomes claros, sem `final-final`, e manter somente a versão aprovada de cada entrega. No índice, relacionar cada item ao encontro ou semana em que foi apresentado.

### 3. Publicação e acesso

Criar a estrutura final dentro da pasta-mãe já compartilhada e fazer upload ou mover os arquivos. Validar por metadados que a pasta está no destino correto e que os arquivos foram publicados.

O conector pode não permitir compartilhar uma pasta diretamente. Nesse caso:

1. não tentar simular ou declarar o compartilhamento;
2. solicitar ao operador que compartilhe a pasta-mãe com o contato do cliente;
3. continuar somente depois de confirmar a herança de acesso ou receber evidência real de abertura pelo cliente;
4. usar compartilhamento individual de arquivos apenas se isso for aprovado pelo operador e fizer sentido para o projeto.

Nunca declarar acesso validado apenas porque o link foi gerado.

### 4. Conferência e disponibilização

Comparar o inventário com o conteúdo publicado. Conferir:

- todos os materiais apresentados estão presentes;
- links internos abrem;
- não há credenciais nem dados sensíveis indevidos;
- permissões estão corretas;
- índice e ordem das pastas estão atualizados;
- a mensagem de entrega contém link, descrição e orientação de navegação.

Apresentar o checklist ao operador e obter aprovação antes de enviar/disponibilizar ao cliente.

## Conclusão

Salvar `clientes/{slug}/outputs/ee-s5-organizar-drive.json` com:

```json
{
  "summary": "Drive final organizado e disponibilizado ao cliente.",
  "client": "Nome do cliente",
  "drive_url": "https://drive.google.com/...",
  "published_at": "ISO-8601",
  "access_validated": true,
  "validated_for": ["contato@cliente.com"],
  "inventory": [],
  "excluded_items": [],
  "checklist": {
    "all_presented_materials_included": true,
    "links_working": true,
    "permissions_validated": true,
    "sensitive_data_reviewed": true,
    "index_updated": true,
    "operator_approved": true
  }
}
```

Não usar valores fictícios. Se algum requisito não puder ser validado, manter a skill `in_progress`, registrar a pendência e não preencher `access_validated: true`.

Após aprovação:

1. Atualizar `progress.skills["ee-s5-organizar-drive"]` para `completed`, com `completed_at`.
2. Registrar em `history[]` o link, quem teve o acesso validado e a aprovação do operador.
3. Só então permitir o encerramento do projeto.
