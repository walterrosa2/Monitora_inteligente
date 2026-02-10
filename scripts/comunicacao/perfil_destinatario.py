import json
import os
import unicodedata

def normalizar(texto: str) -> str:
    return unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode().lower().strip()

def obter_destinatarios_por_tipo(tarefa: dict) -> list[str]:
    caminho = os.path.join("config", "destinatarios.json")
    with open(caminho, "r", encoding="utf-8") as f:
        mapa_raw = json.load(f)

    # Normaliza todas as chaves
    mapa = {normalizar(k): v for k, v in mapa_raw.items()}

    chave = normalizar(tarefa.get("tarefa", ""))
    return mapa.get(chave, [])
