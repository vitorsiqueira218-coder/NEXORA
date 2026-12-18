# NEXORA — site + bot gratuito de ofertas (MVP)

## O que este projeto faz
- Pesquisa produtos de tecnologia e setup na busca pública do Mercado Livre.
- Calcula desconto usando `original_price` e `price` quando os dois valores são fornecidos pela fonte.
- Guarda candidatos em `data/pending.json`.
- Só coloca no site ofertas cujo ID esteja em `data/approved_ids.json` E tenha URL em `data/affiliate_links.json`.
- Atualiza `data/offers.json`, que o site lê automaticamente.

## Importante
Este MVP é uma base técnica, não uma garantia de que toda oferta será encontrada. A disponibilidade, os campos e os limites da API podem mudar. Respeite os termos e limites da plataforma. Preços e estoque precisam ser conferidos antes de recomendar.
O bot não gera links de afiliado. Você precisa participar de um programa de afiliados permitido, obter os links por meios autorizados e cadastrar cada URL manualmente.
Como o responsável pelo projeto é menor de idade, cadastro em programas, contratos, recebimentos e contas que exijam maioridade precisam ser feitos/administrados por um responsável legal, seguindo as regras de cada serviço.
Não coloque senhas, tokens ou dados pessoais no código.

## Como colocar no ar (GitHub)
1. Um responsável deve criar/administrar a conta e o repositório, conforme as regras de idade do serviço.
2. Envie todos os arquivos desta pasta para um repositório GitHub.
3. Em Settings > Actions > General, permita que workflows tenham permissão de escrita no conteúdo do repositório, se necessário.
4. Em Actions, execute "NEXORA Bot - buscar ofertas" com "Run workflow" para testar.
5. O agendamento roda a cada 6 horas UTC depois que o workflow estiver na branch padrão.
6. Para hospedar o site gratuitamente, ative GitHub Pages nas configurações do repositório, usando a branch padrão e a pasta `/ (root)`.

## Como aprovar uma oferta
Depois de uma execução, abra `data/pending.json`.
1. Escolha um item após conferir manualmente preço, vendedor, frete, estoque e condições na loja.
2. Copie o `item_id` para a lista `ids` em `data/approved_ids.json`.
3. Em `data/affiliate_links.json`, adicione uma entrada com o mesmo ID e o seu link de afiliado autorizado:
   `{ "MLB123456789": "https://seu-link-de-afiliado..." }`
4. Faça commit dessas duas alterações.
5. Na próxima execução, se o item ainda estiver sendo encontrado, ele entra em `data/offers.json` e aparece no site.
Para retirar uma oferta, remova o ID de `approved_ids.json` ou seu link de `affiliate_links.json`.

## Ajustes
- `MIN_DISCOUNT` padrão: 10%. Pode ser alterado nas variáveis do workflow ou no código.
- As buscas ficam no início de `bot.py`, em `QUERIES`.
- A frequência é definida em `.github/workflows/scan.yml`.

## Limitações do MVP
- A API pode limitar/bloquear requisições ou alterar o acesso.
- Desconto percentual só é calculado quando a API retorna preço original maior que o preço atual; isso não prova o histórico real de preço.
- Não há painel de aprovação com login; a aprovação inicial é feita editando os arquivos JSON no GitHub.
- O site mostra apenas ofertas aprovadas com URL de afiliado cadastrada.
- GitHub Actions pode atrasar execuções programadas e tem limites de uso; consulte as regras atuais do GitHub.
