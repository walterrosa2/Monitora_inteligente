# scripts/consulta_llm_local.py

from sentence_transformers import SentenceTransformer
from llama_cpp import Llama
import faiss
import json
import numpy as np
import os

# === Caminhos ===
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
FAISS_INDEX = "vectordb/index.faiss"
METADATA_PATH = "vectordb/metadata.json"
LLM_PATH = "models/phi-2.gguf"

# === Parâmetros ===
TOP_K = 3
MAX_TOKENS = 500

# === Validações iniciais ===
if not os.path.exists(FAISS_INDEX) or not os.path.exists(METADATA_PATH):
    print("❌ Índice ou metadados não encontrados. Rode o indexador antes.")
    exit(1)

# === Carregar componentes ===
print("📦 Carregando modelo de embeddings...")
embedder = SentenceTransformer(EMBEDDING_MODEL)

print("📦 Carregando índice FAISS...")
index = faiss.read_index(FAISS_INDEX)

print("📦 Lendo metadados...")
with open(METADATA_PATH, "r", encoding="utf-8") as f:
    metadados = json.load(f)

print("🧠 Carregando modelo local...")
llm = Llama(
    model_path=LLM_PATH,
    n_ctx=2048,
    n_threads=4,
    verbose=False
)

# === Entrada do usuário ===
pergunta = input("\n❓ Pergunta: ")

# === Embedding da pergunta ===
vetor = embedder.encode([pergunta])
D, I = index.search(np.array(vetor), TOP_K)

# === Recuperar documentos ===
contexto = ""
for idx in I[0]:
    doc = metadados[idx]
    trecho = f"[ID: {doc['id']}]\nColaborador: {doc.get('colaborador')}\nTipo: {doc.get('tipo')}\nData Documento: {doc.get('data_documento')}\nResumo: {doc.get('resumo_texto')}"
    contexto += trecho + "\n\n"

# === Montar prompt ===
prompt = f"""
Você é um assistente do RH. Com base nos documentos abaixo, responda de forma objetiva e clara:

DOCUMENTOS:
{contexto}

PERGUNTA:
{pergunta}

RESPOSTA:
"""
st.code(prompt, language="markdown")


# === Consulta ao modelo local ===
print("🧠 PROMPT ENVIADO À LLM LOCAL:")
print(prompt)

resposta = llm(prompt=prompt, max_tokens=MAX_TOKENS, stop=["\n\n"])
print("\n🤖 Resposta:")
print(resposta["choices"][0]["text"].strip())