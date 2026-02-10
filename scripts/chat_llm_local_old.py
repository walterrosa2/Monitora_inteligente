# scripts/chat_llm_local.py

import streamlit as st
from sentence_transformers import SentenceTransformer
from llama_cpp import Llama
import pandas as pd
import faiss
import json
import numpy as np
from datetime import datetime
import os

# === Configurações ===
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
INDEX_PATH = "vectordb/index.faiss"
METADATA_PATH = "vectordb/metadata.json"
LLM_PATH = "models/phi-2.gguf"
TOP_K = 3
MAX_TOKENS = 500

@st.cache_resource
def load_components():
    embedder = SentenceTransformer(EMBEDDING_MODEL)
    index = faiss.read_index(INDEX_PATH)
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadados = json.load(f)
    llm = Llama(model_path=LLM_PATH, n_ctx=2048, n_threads=4, verbose=False)
    return embedder, index, metadados, llm

embedder, index, metadados, llm = load_components()

df = pd.DataFrame(metadados)
df['data_documento'] = pd.to_datetime(df['data_documento'], errors='coerce')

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
    df_filtrado = df_filtrado[
        (df_filtrado['data_documento'] >= pd.to_datetime(inicio)) &
        (df_filtrado['data_documento'] <= pd.to_datetime(fim))
    ]

if len(df_filtrado) == 0:
    st.warning("Nenhum documento encontrado com os filtros aplicados.")
    st.stop()

st.title("💬 Consulta Inteligente - Histórico RH")
pergunta = st.text_input("Digite sua pergunta:")

if pergunta:
    st.info("Consultando IA local...")

    textos_filtrados = []
    for _, row in df_filtrado.iterrows():
        texto = (
            f"Colaborador: {row['colaborador']}
"
            f"Tipo: {row['tipo']}
"
            f"Data Documento: {row.get('data_documento')}
"
            f"Resumo: {row['resumo_texto']}
"
            f"Texto: {row['texto_original'][:1000]}"
        )
        textos_filtrados.append(texto)

    embeddings = embedder.encode(textos_filtrados, convert_to_numpy=True)
    temp_index = faiss.IndexFlatL2(embeddings.shape[1])
    temp_index.add(embeddings)

    vetor = embedder.encode([pergunta])
    D, I = temp_index.search(np.array(vetor), TOP_K)

    contexto = ""
    fontes = []
    for idx in I[0]:
        doc = df_filtrado.iloc[idx].to_dict()
        trecho = (
            f"[{doc['id']}]
"
            f"Colaborador: {doc.get('colaborador')}
"
            f"Tipo: {doc.get('tipo')}
"
            f"Data Documento: {doc.get('data_documento')}
"
            f"Resumo: {doc.get('resumo_texto')}"
        )
        contexto += f"
- {trecho}"
        fontes.append(doc.get("id"))

    prompt = f"""Você é um assistente do RH. Com base nos documentos abaixo, responda de forma clara e objetiva.

DOCUMENTOS:
{contexto}

PERGUNTA:
{pergunta}

RESPOSTA:
"""
    resposta = llm(prompt=prompt, max_tokens=MAX_TOKENS, stop=["\n\n"])
    texto = resposta["choices"][0]["text"].strip()

    st.subheader("🤖 Resposta")
    st.write(texto)

    with st.expander("📎 Documentos utilizados"):
        for trecho in contexto.split("\n-")[1:]:
            st.markdown(f"- {trecho}")

    os.makedirs("logs", exist_ok=True)
    log_chat = {
        "timestamp": datetime.now().isoformat(),
        "pergunta_usuario": pergunta,
        "resposta_ia": texto,
        "documentos_usados": fontes,
        "filtros_aplicados": {
            "colaborador": colabs,
            "tipo": tipos,
            "periodo": [str(datas[0]), str(datas[1])] if len(datas) == 2 else None
        }
    }
    with open("logs/chat_ia_local.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(log_chat, ensure_ascii=False) + "\n")