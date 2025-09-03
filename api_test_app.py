import streamlit as st
import requests
import json
import pandas as pd

# --- Configuração da Página ---
st.set_page_config(
    page_title="Teste de API do Coda",
    page_icon="🔧",
    layout="wide"
)

# --- Funções da API ---
# Estas funções fazem chamadas reais para a API do Coda.

def get_coda_headers(api_key):
    """Retorna os headers padrão para as requisições à API do Coda."""
    return {"Authorization": f"Bearer {api_key}"}

def handle_api_error(err):
    """Centraliza o tratamento de erros de requisição."""
    if isinstance(err, requests.exceptions.HTTPError):
        return {"status": "error", "message": f"Erro HTTP: {err.response.status_code}", "details": err.response.json()}
    return {"status": "error", "message": f"Erro de Requisição: {err}"}

def list_docs(api_key):
    """Lista os documentos acessíveis pela chave de API fornecida."""
    if not api_key:
        return {"status": "error", "message": "Chave da API não fornecida."}
    url = "https://coda.io/apis/v1/docs"
    try:
        response = requests.get(url, headers=get_coda_headers(api_key))
        response.raise_for_status()
        return {"status": "success", "data": response.json()}
    except requests.exceptions.RequestException as err:
        return handle_api_error(err)

def list_tables(api_key, doc_id):
    """Lista as tabelas de um documento específico."""
    if not all([api_key, doc_id]):
        return {"status": "error", "message": "Chave da API ou ID do Documento não fornecidos."}
    url = f"https://coda.io/apis/v1/docs/{doc_id}/tables"
    try:
        response = requests.get(url, headers=get_coda_headers(api_key))
        response.raise_for_status()
        return {"status": "success", "data": response.json()}
    except requests.exceptions.RequestException as err:
        return handle_api_error(err)

def list_columns(api_key, doc_id, table_id):
    """Lista as colunas de uma tabela específica."""
    if not all([api_key, doc_id, table_id]):
        return {"status": "error", "message": "Faltam parâmetros para listar colunas."}
    url = f"https://coda.io/apis/v1/docs/{doc_id}/tables/{table_id}/columns"
    try:
        response = requests.get(url, headers=get_coda_headers(api_key))
        response.raise_for_status()
        return {"status": "success", "data": response.json()}
    except requests.exceptions.RequestException as err:
        return handle_api_error(err)

def get_table_rows(api_key, doc_id, table_id):
    """Busca as linhas de uma tabela específica."""
    if not all([api_key, doc_id, table_id]):
        return {"status": "error", "message": "Faltam parâmetros para buscar linhas."}
    url = f"https://coda.io/apis/v1/docs/{doc_id}/tables/{table_id}/rows"
    try:
        response = requests.get(url, headers=get_coda_headers(api_key))
        response.raise_for_status()
        return {"status": "success", "data": response.json()}
    except requests.exceptions.RequestException as err:
        return handle_api_error(err)

def add_row_to_table(api_key, doc_id, table_id, form_data, columns):
    """Adiciona uma nova linha na tabela com dados de um formulário."""
    if not all([api_key, doc_id, table_id]):
        return {"status": "error", "message": "Faltam parâmetros para o envio."}

    cells = []
    for col in columns:
        col_id = col['id']
        col_name = col['name']
        if form_data.get(col_name) is not None:
             cells.append({"column": col_id, "value": form_data[col_name]})

    payload = {"rows": [{"cells": cells}]}
    
    url = f"https://coda.io/apis/v1/docs/{doc_id}/tables/{table_id}/rows"
    try:
        response = requests.post(url, headers=get_coda_headers(api_key), json=payload)
        response.raise_for_status()
        return {"status": "success", "message": "Nova linha adicionada com sucesso!", "data": response.json()}
    except requests.exceptions.RequestException as err:
        return handle_api_error(err)

# --- Interface do Streamlit ---

# Inicializa o estado da sessão
if 'output' not in st.session_state:
    st.session_state.output = "Insira sua chave de API e clique em 'Carregar Documentos' para começar."
if 'docs' not in st.session_state:
    st.session_state.docs = []
if 'tables' not in st.session_state:
    st.session_state.tables = []
if 'columns' not in st.session_state:
    st.session_state.columns = []
if 'table_data' not in st.session_state:
    st.session_state.table_data = None
if 'selected_doc_id' not in st.session_state:
    st.session_state.selected_doc_id = None
if 'selected_table_id' not in st.session_state:
    st.session_state.selected_table_id = None
if 'api_key' not in st.session_state:
    st.session_state.api_key = ""

# --- Barra Lateral (Sidebar) de Configuração ---
with st.sidebar:
    st.header("⚙️ Configurações da API")
    
    api_key_input = st.text_input("Chave da API (API Key)", type="password", help="Sua chave de API do Coda.")

    if st.button("Carregar Documentos"):
        st.session_state.api_key = api_key_input
        # Reseta o estado
        st.session_state.docs, st.session_state.tables, st.session_state.columns = [], [], []
        st.session_state.selected_doc_id, st.session_state.selected_table_id, st.session_state.table_data = None, None, None
        st.session_state.output = ""

        if not st.session_state.api_key:
            st.warning("Por favor, insira uma chave de API.")
        else:
            with st.spinner("Buscando documentos..."):
                result = list_docs(st.session_state.api_key)
                if result.get("status") == "success":
                    st.session_state.docs = result['data'].get('items', [])
                    msg = f"{len(st.session_state.docs)} documentos encontrados."
                    st.session_state.output = {"status": "success", "message": msg}
                else:
                    st.session_state.output = result

    if st.session_state.docs:
        doc_options = {doc['name']: doc['id'] for doc in st.session_state.docs}
        doc_names = ["Selecione um documento..."] + list(doc_options.keys())
        selected_doc_name = st.selectbox("Selecione o Documento", options=doc_names)

        if selected_doc_name != "Selecione um documento...":
            if st.session_state.selected_doc_id != doc_options[selected_doc_name]:
                st.session_state.selected_doc_id = doc_options[selected_doc_name]
                st.session_state.tables, st.session_state.columns, st.session_state.table_data, st.session_state.selected_table_id = [], [], None, None
                with st.spinner("Buscando tabelas..."):
                    result = list_tables(st.session_state.api_key, st.session_state.selected_doc_id)
                    st.session_state.tables = result['data'].get('items', []) if result.get("status") == "success" else []
        else:
            st.session_state.selected_doc_id = None

    if st.session_state.selected_doc_id and st.session_state.tables:
        table_options = {table['name']: table['id'] for table in st.session_state.tables}
        table_names = ["Selecione uma tabela..."] + list(table_options.keys())
        selected_table_name = st.selectbox("Selecione a Tabela", options=table_names)
        st.session_state.selected_table_id = table_options.get(selected_table_name)
    else:
        st.info("Selecione um documento para ver as tabelas disponíveis.")

# --- Área Principal ---
st.title("🔧 Teste da API do Coda")
st.markdown("Interface para testar e ajustar as configurações da API do Coda de forma interativa.")

is_configured = st.session_state.selected_doc_id and st.session_state.selected_table_id

if is_configured:
    if st.button("📋 Carregar Dados e Estrutura da Tabela", use_container_width=True):
        with st.spinner("Buscando estrutura e dados da tabela..."):
            st.session_state.columns, st.session_state.table_data = [], None
            cols_result = list_columns(st.session_state.api_key, st.session_state.selected_doc_id, st.session_state.selected_table_id)
            rows_result = get_table_rows(st.session_state.api_key, st.session_state.selected_doc_id, st.session_state.selected_table_id)
            if cols_result.get("status") == "success":
                st.session_state.columns = cols_result['data'].get('items', [])
            if rows_result.get("status") == "success":
                st.session_state.table_data = rows_result['data'].get('items', [])
            st.session_state.output = {"columns_result": cols_result, "rows_result": rows_result}

    st.markdown("---")

    # Layout para formulário e resultados
    col1, col2 = st.columns([1, 1.5])

    with col1:
        if st.session_state.columns:
            st.subheader("➕ Adicionar Nova Linha")
            with st.form("new_row_form"):
                form_data = {}
                for col in st.session_state.columns:
                    form_data[col['name']] = st.text_input(label=col['name'])
                
                submitted = st.form_submit_button("Adicionar Linha na Tabela", type="primary", use_container_width=True)
                if submitted:
                    with st.spinner("Enviando dados..."):
                        result = add_row_to_table(st.session_state.api_key, st.session_state.selected_doc_id, st.session_state.selected_table_id, form_data, st.session_state.columns)
                        st.session_state.output = result
                        # Recarrega os dados da tabela após o envio
                        if result.get("status") == "success":
                            rows_result = get_table_rows(st.session_state.api_key, st.session_state.selected_doc_id, st.session_state.selected_table_id)
                            if rows_result.get("status") == "success":
                                st.session_state.table_data = rows_result['data'].get('items', [])

    with col2:
        st.header("📊 Resultados")
        tab1, tab2 = st.tabs(["Visão em Tabela", "Visão em JSON"])

        with tab1:
            st.subheader("Visualização da Tabela")
            if st.session_state.table_data is not None and st.session_state.columns:
                column_id_to_name = {col['id']: col['name'] for col in st.session_state.columns}
                column_names_ordered = [col['name'] for col in st.session_state.columns]

                data_for_df = []
                for row in st.session_state.table_data:
                    row_values = {}
                    for col_id, value in row['values'].items():
                        if col_id in column_id_to_name:
                            column_name = column_id_to_name[col_id]
                            row_values[column_name] = value
                    data_for_df.append(row_values)

                df = pd.DataFrame(data_for_df, columns=column_names_ordered)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("Clique em 'Carregar Dados e Estrutura da Tabela' para ver os dados aqui.")

        with tab2:
            st.subheader("Saída da API (JSON)")
            output = st.session_state.output
            if isinstance(output, dict):
                if output.get("status") == "error":
                    st.error(f"**Erro:** {output.get('message', 'Ocorreu um erro desconhecido.')}")
                    if 'details' in output:
                        st.json(output['details'])
                else:
                    st.success(output.get("message", "**Sucesso!**"))
                    if 'data' in output: st.json(output['data'])
                    elif 'columns_result' in output: st.json(output)
            elif output:
                st.code(output, language=None)
else:
    st.info("⬅️ Configure sua API e selecione um documento e uma tabela na barra lateral para começar.")

