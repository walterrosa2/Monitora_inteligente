import json
import os
from datetime import datetime

HISTORICO_PATH = "logs/chat_history.json"

def append_history(pergunta: str, resposta: str):
    os.makedirs("logs", exist_ok=True)
    historico = []

    if os.path.exists(HISTORICO_PATH):
        with open(HISTORICO_PATH, "r", encoding="utf-8") as f:
            try:
                historico = json.load(f)
            except json.JSONDecodeError:
                historico = []

    historico.append({
        "pergunta": pergunta,
        "resposta": resposta,
        "timestamp": datetime.now().isoformat()
    })

    with open(HISTORICO_PATH, "w", encoding="utf-8") as f:
        json.dump(historico, f, indent=2, ensure_ascii=False)

def get_history() -> list:
    if os.path.exists(HISTORICO_PATH):
        with open(HISTORICO_PATH, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []
