import os
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from datetime import datetime

PASTA_TXT = "dados/evidencias/"
VECTORDB_DIR = "vectordb"
METADATA_PATH = os.path.join(VECTORDB_DIR, "metadata.json")
INDEX_PATH = os.path.join(VECTORDB_DIR, "index.faiss")

def extrair_metadados(nome_arquivo: str) -> dict:
    partes = nome_arquivo.replace(".txt", "").split(" - ")
    return {
        "id": nome_arquivo.replace(".txt", ""),
        "colaborador": partes[0] if len(partes) > 0 else "Desconhecido",
        "tipo": partes[1] if len(partes) > 1 else "Desconhecido",
        "data_documento": partes[2] if len(partes) > 2 else datetime.today().strftime("%Y-%m-%d"),
        "origem_arquivo": nome_arquivo
    }

def executar_indexacao():
    os.makedirs(VECTORDB_DIR, exist_ok=True)
    model = SentenceTransformer("all-MiniLM-L6-v2")

    textos, metadados, embeds = [], [], []

    for nome in os.listdir(PASTA_TXT):
        if not nome.endswith(".txt"):
            continue
        caminho = os.path.join(PASTA_TXT, nome)
        with open(caminho, "r", encoding="utf-8") as f:
            conteudo = f.read().strip()

        meta = extrair_metadados(nome)
        meta["resumo_texto"] = conteudo[:1000]
        meta["texto_original"] = conteudo
        textos.append(f"{meta['colaborador']} – {meta['tipo']}: {conteudo}")
        metadados.append(meta)

    if not textos:
        print("❌ Nenhum texto para indexar.")
        return

    embs = model.encode(textos, convert_to_numpy=True, show_progress_bar=True)
    index = faiss.IndexFlatL2(embs.shape[1])
    index.add(embs)

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadados, f, indent=2, ensure_ascii=False)
    faiss.write_index(index, INDEX_PATH)
    print("✅ Indexação finalizada com sucesso.")
