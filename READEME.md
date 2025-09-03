# Teste de API do Coda

Este projeto é uma aplicação Streamlit para testar e interagir com a API do Coda, permitindo listar documentos, tabelas, colunas e adicionar linhas em tabelas de forma visual.

## Funcionalidades

- Autenticação via chave de API do Coda
- Listagem de documentos disponíveis
- Seleção de documento e tabela
- Visualização dos dados da tabela em formato tabular e JSON
- Adição de novas linhas em tabelas via formulário

## Como usar

1. Instale as dependências:
    ```sh
    pip install streamlit requests pandas
    ```

2. Execute o aplicativo:
    ```sh
    streamlit run api_test_app.py
    ```

3. Insira sua chave de API do Coda na barra lateral e clique em "Carregar Documentos".

4. Selecione o documento e a tabela desejada.

5. Visualize os dados e adicione novas linhas conforme necessário.

## Estrutura

- `api_test_app.py`: Código principal da aplicação Streamlit.

## Requisitos

- Python 3.7+
- Conta e chave de API do [Coda](https://coda.io/developers/apis/v1beta1#section/Authentication)

## Licença

Este projeto é apenas para fins de demonstração e