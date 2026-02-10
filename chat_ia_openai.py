import streamlit as st
import pandas as pd
import json
import faiss
import numpy as np
import os
from datetime import datetime
from sentence_transformers import SentenceTransformer
from scripts.agente_openai import consultar_ia
from scripts.indexador_llm_local import indexar_evidencias
from scripts.evidencias.evidencias_handler import json_ja_existente, processar_arquivo
from scripts.tarefas_handler import gerar_lista_de_tarefas
from scripts.monitoramento.leitor_planilha import carregar_planilha

# Caminhos
METADATA_PATH = "vectordb/metadata.json"
PLANILHA_TAREFAS = "CONTROLE ENTREGAVEIS.xlsx"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 3

@st.cache_resource
def load_components():
    if not os.path.exists(METADATA_PATH):
        st.warning("Metadados ainda não foram gerados. Você pode rodar a indexação manual.")
        return [], SentenceTransformer(EMBEDDING_MODEL)

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadados = json.load(f)

    embedder = SentenceTransformer(EMBEDDING_MODEL)
    return metadados, embedder

menu = st.sidebar.selectbox("📌 Menu", ["💬 Perguntar à IA", "📁 Histórico de Documentos", "📌 Indexação Manual", "🧭 Verificar Arquivos Existentes"])

if menu == "📌 Indexação Manual":
    st.title("📌 Indexação de Evidências")
    if st.button("🔁 Rodar indexação agora"):
        with st.spinner("Executando indexação..."):
            indexar_evidencias()
        st.success("✅ Indexação concluída com sucesso!")
    st.stop()

if menu == "🧭 Verificar Arquivos Existentes":
    st.title("📂 Verificação de Arquivos Não Processados")
    if not os.path.exists(PLANILHA_TAREFAS):
        st.error("Planilha de tarefas não encontrada.")
        st.stop()

    df_plan = carregar_planilha(PLANILHA_TAREFAS)
    tarefas = gerar_lista_de_tarefas(df_plan)
    arquivos_novos = []

    for tarefa in tarefas:
        pasta = tarefa.get("ENDERECO_PASTA") or tarefa.get("endereco_pasta")
        if not pasta or not os.path.exists(pasta):
            continue
        for nome in os.listdir(pasta):
            caminho = os.path.join(pasta, nome)
            if os.path.isfile(caminho) and not json_ja_existente(caminho):
                arquivos_novos.append(caminho)

    st.info(f"🔍 {len(arquivos_novos)} arquivos não processados detectados.")
    if arquivos_novos:
        for caminho in arquivos_novos:
            st.markdown(f"- {caminho}")
        if st.button("🚀 Processar todos agora"):
            with st.spinner("Processando..."):
                for caminho in arquivos_novos:
                    processar_arquivo(caminho, tarefas)
            st.success("✅ Todos os arquivos foram processados com sucesso!")
    else:
        st.success("🎉 Nenhum arquivo pendente de processamento encontrado.")
    st.stop()

metadados, embedder = load_components()
df = pd.DataFrame(metadados)
df['data_documento'] = pd.to_datetime(df['data_documento'], errors='coerce')

if menu == "💬 Perguntar à IA":
    st.sidebar.header("🔍 Filtros")
    colabs = st.sidebar.multiselect("Colaboradores", sorted(df['colaborador'].dropna().unique()))
    tipos = st.sidebar.multiselect("Tipo de Documento", sorted(df['tipo'].dropna().unique()))
    datas = st.sidebar.date_input("Período", [])

    df_filtrado = df.copy()
    if colabs:
        df_filtrado = df_filtrado[df_filtrado['colaborador'].isin(colabs)]
    if tipos:
        df_filtrado = df_filtrado[df_filtrado['tipo'].isin(tipos)]
    if len(datas) == 2:
        inicio, fim = datas
        df_filtrado = df_filtrado[(df_filtrado['data_documento'] >= pd.to_datetime(inicio)) & (df_filtrado['data_documento'] <= pd.to_datetime(fim))]

    if len(df_filtrado) == 0:
        st.warning("Nenhum documento encontrado com os filtros aplicados.")
        st.stop()

    st.title("💬 Consulta Inteligente com IA - OpenAI")
    pergunta = st.text_input("Digite sua pergunta:")

    if pergunta:
        st.info("Consultando a IA da OpenAI...")

        contexto = ""
        fontes = []
        for _, row in df_filtrado.iterrows():
            trecho = (
                f"[ID: {row['id']}]\nColaborador: {row.get('colaborador')}\nTipo: {row.get('tipo')}\nData Documento: {row.get('data_documento')}\nResumo: {row.get('resumo_texto')}"
            )
            contexto += trecho + "\n\n"
            fontes.append(row.get("id"))

        resposta = consultar_ia(pergunta, contexto)

        st.subheader("🤖 Resposta")
        st.write(resposta)

        with st.expander("📎 Documentos utilizados"):
            for trecho in contexto.split("\n\n"):
                st.markdown(f"- {trecho}")

        os.makedirs("logs", exist_ok=True)
        log_chat = {
            "timestamp": datetime.now().isoformat(),
            "pergunta_usuario": pergunta,
            "resposta_ia": resposta,
            "documentos_usados": fontes,
            "filtros_aplicados": {
                "colaborador": colabs,
                "tipo": tipos,
                "periodo": [str(datas[0]), str(datas[1])] if len(datas) == 2 else None
            }
        }
        with open("logs/chat_ia_openai.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(log_chat, ensure_ascii=False) + "\n")

elif menu == "📁 Histórico de Documentos":
    st.title("📁 Histórico Completo de Documentos Lidos")

    colabs = st.sidebar.multiselect("Colaboradores", sorted(df['colaborador'].dropna().unique()), key="hist_colab")
    tipos = st.sidebar.multiselect("Tipos de Documento", sorted(df['tipo'].dropna().unique()), key="hist_tipo")
    datas = st.sidebar.date_input("Período", key="hist_data")

    df_filtrado = df.copy()
    if colabs:
        df_filtrado = df_filtrado[df_filtrado['colaborador'].isin(colabs)]
    if tipos:
        df_filtrado = df_filtrado[df_filtrado['tipo'].isin(tipos)]
    if len(datas) == 2:
        inicio, fim = datas
        df_filtrado = df_filtrado[(df_filtrado['data_documento'] >= pd.to_datetime(inicio)) & (df_filtrado['data_documento'] <= pd.to_datetime(fim))]

    st.info(f"{len(df_filtrado)} registros encontrados com os filtros aplicados.")
    st.dataframe(df_filtrado, use_container_width=True)

    if st.button("📥 Baixar Excel com Registros"):
        nome_arquivo = f"historico_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df_filtrado.to_excel(nome_arquivo, index=False)
        with open(nome_arquivo, "rb") as f:
            st.download_button("📥 Clique para baixar", f, file_name=nome_arquivo)
        st.success("Arquivo gerado com sucesso!")
