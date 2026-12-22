# Framework de Gestão de Frentes

Para criar uma nova frente, chame explicitamente `$framework-gestao-frentes`.

Os cinco comandos são `Avançar`, `Voltar`, `Salvar rascunho`, `Cancelar` e `Finish`. Envie o comando sozinho, exatamente como escrito.

As sete etapas são sequenciais e não podem ser puladas. `Avançar` confirma a etapa atual quando seus requisitos estão completos; `Voltar` reabre a etapa anterior para revisão.

`Salvar rascunho` preserva o briefing parcial em `briefing-<slug>.json`, sem produzir arquivos finais ou concluir a etapa. Exige o nome da frente e a estrutura mínima dos dados; permite retomar o planejamento depois.

`Finish` fica disponível após confirmar as sete etapas, validar os dados e confirmar os destinos. Produz somente a planilha de gestão com nove abas (`.xlsx`) e o Documento de Planejamento (`.docx`).

Após verificar e entregar os dois arquivos, a skill encerra o planejamento com handoff ao chairman ou gestor. Execução, atualização e acompanhamento começam em fluxo próprio.
