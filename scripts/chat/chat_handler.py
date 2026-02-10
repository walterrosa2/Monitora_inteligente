from scripts.chat.chat_index import buscar_contexto
from scripts.agente_openai import consultar_ia
from scripts.chat_history import append_history

def chat_ia_local(pergunta: str) -> str:
    docs_relevantes = buscar_contexto(pergunta)
    if not docs_relevantes:
        return "⚠️ Nenhum conteúdo relevante encontrado. Execute a indexação primeiro."

    contexto = "\n\n".join([f"📄 {d['documento']}:\n{d['conteudo']}" for d in docs_relevantes])

    resposta = consultar_ia(pergunta, contexto)
    append_history(pergunta, resposta)
    return resposta
