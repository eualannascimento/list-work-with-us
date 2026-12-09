# List: Work With Us

## 📚 Introdução
O objetivo deste repositório é facilitar o acesso e a busca por oportunidades de trabalho em diferentes empresas, centralizando as plataformas em um só lugar.  
Sinta-se à vontade para contribuir adicionando ou atualizando a lista de empresas.  
Este repositório contém uma lista com: 
- Data de Entrada (quando entrou na lista);
- Nome da Empresa;
- Segmento da Empresa (12 categorias macro);
- Plataforma para processo seletivo;
- Link para acesso ao site;
- Status da URL (se o link está ativo ou não, atualizado pelo CI).
<br><br>  
## 🔧 Processo
O processo de atualização do README.md para acesso rápido é automatizado por meio do GitHub Actions.  
- O fluxo `verify-and-update-list.yml` roda em pull request, em push na branch `main`, por disparo manual e semanalmente.
- No pull request o CI executa `pytest`. Depois do merge, o mesmo fluxo roda `main.py`: lê `src/data/input/list.csv` e `src/data/input/header.md`, verifica as URLs, ordena por nome e gera o `README.md`.
<br><br>
## 🤝 Como contribuir
1. Faça um fork do repositório.
2. Edite `src/data/input/new_items.csv` ou `src/data/input/list.csv`.
3. Faça o commit e o push no fork.
4. Abra um pull request. O CI roda os testes. A checagem dos links e a atualização do README ocorrem depois do merge.
5. Aguarde a revisão e o merge.
<br><br>
## 🏢 Acesso rápido
Para obter data de entrada e status da URL, baixe `src/data/input/list.csv`.  
A tabela abaixo mostra o nome com link, o segmento e a plataforma.
<br><br>
## 📝 Licença
MIT. Ver [LICENSE](./LICENSE).
<br>