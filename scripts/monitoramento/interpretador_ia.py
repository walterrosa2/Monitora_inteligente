from dotenv import load_dotenv
import os
from openai import OpenAI

# Carrega a variável de ambiente
load_dotenv(override=True)
import os, textwrap
print("🔑 IA key:", textwrap.shorten(os.getenv("OPENAI_API_KEY",""), 20))
API_KEY = os.getenv("OPENAI_API_KEY")

# Inicializa cliente corretamente
client = OpenAI(api_key=API_KEY)

def interpretar_com_ia(texto: str, tarefas: list) -> dict:
    print("🔎 TAREFAS RECEBIDAS:")
    print(tarefas)

    nomes_tarefas = [t['tarefa'] if isinstance(t, dict) else t for t in tarefas]

    prompt = f"""
Você é um assistente que ajuda a classificar documentos de RH.
Dado o conteúdo abaixo, diga qual das tarefas a seguir ele mais se relaciona:

TAREFAS:
{chr(10).join(f'- {t}' for t in nomes_tarefas)}

DOCUMENTO:
{texto[:2000]}

Responda com:
{{
  "tarefa_sugerida": "<nome da tarefa ou vazio se nenhuma>",
  "score_confianca": <0.0 a 1.0>,
  "justificativa": "<texto curto>"
}}
"""

    print("\n📝 PROMPT FINAL ENVIADO À IA:")
    print(prompt)

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        resposta = response.choices[0].message.content

        print("\n🧠 RESPOSTA BRUTA DA IA:")
        print(resposta)
        return eval(resposta)
    except Exception as e:
        print(f"❌ ERRO AO CONSULTAR IA: {e}")
        return {"tarefa_sugerida": "", "score_confianca": 0.0, "justificativa": f"Erro: {e}"}
