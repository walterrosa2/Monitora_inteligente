# scripts/indexador_llm_local.py

from sentence_transformers import SentenceTransformer
import faiss
import json
import os

# === Caminhos ===
JSONL = "dados/evidencias.jsonl"
INDEX = "vectordb/index.faiss"
METADATA = "vectordb/metadata.json"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# === Garantir pastas ===
os.makedirs("vectordb", exist_ok=True)

# === Carregar modelo ===
model = SentenceTransformer(EMBEDDING_MODEL)

# === Coletar documentos ===
documentos = []
texts = []

if not os.path.exists(JSONL):
    print("❌ Arquivo evidencias.jsonl não encontrado.")
    exit(1)

with open(JSONL, "r", encoding="utf-8") as f:
    for linha in f:
        doc = json.loads(linha)

        colaborador = doc.get("colaborador", "")
        tipo = doc.get("tipo", "")
        data = doc.get("data_documento", "")
        resumo = doc.get("resumo_texto", "")
        texto = doc.get("texto_original", "")[:1000]

        conteudo = f"""Colaborador: {colaborador}
Tipo: {tipo}
Data Documento: {data}
Resumo: {resumo}
Texto: {texto}"""

        texts.append(conteudo)
        documentos.append(doc)

# === Gerar embeddings ===
embeddings = model.encode(texts, convert_to_numpy=True)

# === Criar índice FAISS ===
index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(embeddings)
faiss.write_index(index, INDEX)

# === Salvar metadados ===
with open(METADATA, "w", encoding="utf-8") as f:
    json.dump(documentos, f, indent=2, ensure_ascii=False)

print("✅ Indexação concluída. Documentos embutidos e FAISS salvo.")