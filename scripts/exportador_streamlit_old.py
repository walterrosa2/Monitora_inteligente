# scripts/exportador_streamlit.py

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

st.title("📤 Exportação de Histórico de Evidências")

METADATA_PATH = "vectordb/metadata.json"

# Verificação do arquivo
if not os.path.exists(METADATA_PATH):
    st.error("Arquivo de metadados não encontrado.")
    st.stop()

# Carrega os dados
with open(METADATA_PATH, "r", encoding="utf-8") as f:
    evidencias = json.load(f)

df = pd.DataFrame(evidencias)
df['data_documento'] = pd.to_datetime(df['data_documento'], errors='coerce')

# === Filtros ===
st.sidebar.header("🔍 Filtros para Exportação")

colabs = st.sidebar.multiselect("Colaboradores", sorted(df['colaborador'].dropna().unique()))
tipos = st.sidebar.multiselect("Tipos de Documento", sorted(df['tipo'].dropna().unique()))
datas = st.sidebar.date_input("Período", [])

df_filtrado = df.copy()
if colabs:
    df_filtrado = df_filtrado[df_filtrado['colaborador'].isin(colabs)]
if tipos:
    df_filtrado = df_filtrado[df_filtrado['tipo'].isin(tipos)]
if len(datas) == 2:
    inicio, fim = datas
    df_filtrado = df_filtrado[
        (df_filtrado['data_documento'] >= pd.to_datetime(inicio)) &
        (df_filtrado['data_documento'] <= pd.to_datetime(fim))
    ]

# Visualização parcial
st.info(f"{len(df_filtrado)} registros encontrados.")
st.dataframe(df_filtrado.head(10))

# Botão para exportar
if st.sidebar.button("📥 Exportar Histórico (.xlsx)"):
    nome_arquivo = f"historico_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df_filtrado.to_excel(nome_arquivo, index=False)
    st.success(f"Arquivo gerado: {nome_arquivo}")

    with open(nome_arquivo, "rb") as f:
        st.download_button("📥 Baixar Arquivo", f, file_name=nome_arquivo)
