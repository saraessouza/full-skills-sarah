# Entrega opcional no Google Drive

O servidor de Instagram não tem ferramenta de upload. Este modo depende de o Claude dispor de um conector/integração com escrita no Drive. Uma conexão que apenas lê arquivos não é suficiente.

Quando o pedido incluir envio:

1. Confirmar a pasta pelo link/ID fornecido, lendo seus metadados. Listar filhos diretamente para conferir arquivos existentes; pesquisa indexada pode demorar a refletir uploads.
2. Se o usuário tiver autorizado criar uma subpasta, criar ou reutilizar uma pasta identificada sem misturar perfis. Não reutilizar pastas de exemplos ou de outros clientes.
3. Baixar os vídeos selecionados para arquivos locais, conferindo sucesso, bytes, duração e dimensões. Manter um registro de ranking, shortcode, URL, arquivo local e nome de entrega.
4. Consultar o catálogo do conector para encontrar a operação de upload e seus parâmetros atuais. Em conectores que os aceitem, usar referência local absoluta, nome final, MIME `video/mp4` ou `text/csv` e ID da pasta de destino. Não enviar credenciais nos arquivos.
5. Evitar repetir uma escrita após timeout sem primeiro verificar se o arquivo já foi criado. Atualizar a mesma planilha quando apenas o conteúdo/ranking precisar de correção, se o conector suportar substituição dos bytes.
6. Ler a listagem da pasta ao final, seguir toda paginação e comparar os IDs e tamanhos dos arquivos enviados. Conferir que a numeração dos vídeos coincide com o ranking final. Só então informar a entrega e o link observado da pasta.

Preservar a organização e as permissões existentes. Sem conector com escrita, deixar os arquivos locais disponíveis e informar que o upload depende dessa integração. A autorização para analisar um perfil não autoriza por si só enviar arquivos para terceiros.
