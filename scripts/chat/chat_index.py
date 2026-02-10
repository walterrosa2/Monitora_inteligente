import json
import os
from difflib import get_close_matches

INDEX_PATH = "dados/index/chat_index.json"

def carregar_base() -> list:
    if not os.path.exists(INDEX_PATH):
        print("⚠️ Base indexada ainda não existe.")
        return []
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def buscar_contexto(pergunta: str, top_k=3) -> list:
    base = carregar_base()
    matches = []

    for doc in base:
        if pergunta.lower() in doc['conteudo'].lower():
            matches.append(doc)
        else:
            semelhantes = get_close_matches(pergunta.lower(), [doc['conteudo'].lower()], n=1, cutoff=0.4)
            if semelhantes:
                matches.append(doc)

    return matches[:top_k]
