import os
import time
from dotenv import load_dotenv
from openai import OpenAI

# Carregar variáveis do .env
load_dotenv(override=True)
API_KEY = os.getenv("OPENAI_API_KEY")

# ✅ Verificação antes de usar a chave
if not API_KEY:
    raise ValueError("❌ OPENAI_API_KEY não foi encontrada. Verifique seu arquivo .env.")

# Inicializa cliente com a chave
client = OpenAI(api_key=API_KEY)

def consultar_ia(pergunta: str, contexto: str) -> str:
    inicio = time.time()
    prompt = f"""Você é um assistente do departamento pessoal. Com base nas tarefas abaixo, responda de forma clara:

TAREFAS:
{contexto}

PERGUNTA:
{pergunta}
"""
    try:
        resposta = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4
        )
        texto = resposta.choices[0].message.content.strip()
        duracao = time.time() - inicio
        with open("logs/chat.log", "a", encoding="utf-8") as log:
            log.write(f"[Q] {pergunta}\n[A] {texto}\n[TEMPO] {duracao:.2f}s\n\n")
        return texto
    except Exception as e:
        return f"Erro ao consultar IA: {e}"
