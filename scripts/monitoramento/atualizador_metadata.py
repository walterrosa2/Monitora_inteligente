import json
import os

def gerar_metadata():
    origem = "dados/evidencias.jsonl"
    destino = "vectordb/metadata.json"
    os.makedirs("vectordb", exist_ok=True)
    metadados = []

    if not os.path.exists(origem):
        return

    with open(origem, "r", encoding="utf-8") as f:
        for linha in f:
            try:
                doc = json.loads(linha)
                metadados.append({
                    "id": doc.get("id"),
                    "colaborador": doc.get("colaborador"),
                    "tipo": doc.get("tipo"),
                    "data_documento": doc.get("data_documento"),
                    "resumo_texto": doc.get("resumo_texto"),
                    "texto_original": doc.get("texto_original"),
                    "origem_arquivo": doc.get("origem_arquivo"),
                    "classificacao_ia": doc.get("classificacao_ia"),
                    "justificativa_ia": doc.get("justificativa_ia"),
                    "score_ia": doc.get("score_ia")
                })
            except json.JSONDecodeError:
                continue

    with open(destino, "w", encoding="utf-8") as f:
        json.dump(metadados, f, indent=2, ensure_ascii=False)
