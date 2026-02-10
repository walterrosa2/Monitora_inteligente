# scripts/interpretador_ia.py

from __future__ import annotations

import os
import re
import json
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import OpenAI

# === Config OpenAI (lê do .env) ===
load_dotenv(override=True)
API_KEY = os.getenv("OPENAI_API_KEY", "")

if not API_KEY or not API_KEY.startswith("sk-"):
    # Dica: defina OPENAI_API_KEY no .env na raiz do projeto
    # Ex.: OPENAI_API_KEY=sk-XXXXXXXXXXXXXXXXXXXXXXXX
    raise ValueError(
        "❌ OPENAI_API_KEY não encontrada ou inválida. "
        "Verifique seu arquivo .env na raiz do projeto."
    )

client = OpenAI(api_key=API_KEY)

# === Utilidades de parsing seguro de JSON vindos da IA ===

_JSON_KEYS = [
    "tarefa_sugerida",
    "score_confianca",
    "justificativa",
    "colaborador",
    "tipo_documento",
    "data_documento",
    "resumo",
]

def _schema_vazio(erro: str = "") -> Dict[str, Any]:
    return {
        "tarefa_sugerida": "",
        "score_confianca": 0.0,
        "justificativa": ("Erro ao interpretar JSON: " + erro) if erro else "",
        "colaborador": "",
        "tipo_documento": "",
        "data_documento": "",
        "resumo": "",
    }

def _limpar_cercas_codigo(texto: str) -> str:
    """
    Remove cercas de código (```json ... ```) e espaços extras.
    """
    t = texto.strip()
    # remove ```json ... ``` ou ``` ...
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t, flags=re.IGNORECASE | re.DOTALL).strip()
    return t

def _tentar_json_loads(bruto: str) -> Dict[str, Any] | None:
    """
    Tenta várias estratégias para obter JSON válido.
    1) json.loads direto
    2) Remover cercas de código
    3) Capturar o primeiro bloco que pareça um objeto JSON com regex
    4) Remover vírgulas finais antes de chaves/colchetes de fechamento
    """
    candidatos: List[str] = []

    # 1) original
    candidatos.append(bruto)

    # 2) sem cercas de código
    candidatos.append(_limpar_cercas_codigo(bruto))

    # 3) capturar bloco JSON com regex grosseiro
    #    pega maior bloco entre { ... }
    match = re.search(r"\{[\s\S]*\}", bruto)
    if match:
        candidatos.append(match.group(0))

    # 4) remove vírgulas antes de } ]
    def remove_trailing_commas(txt: str) -> str:
        # vírgula antes de }  -> }
        txt = re.sub(r",\s*}", "}", txt)
        # vírgula antes de ]  -> ]
        txt = re.sub(r",\s*]", "]", txt)
        return txt

    # tentar cada candidato com e sem trailing commas
    vistos = set()
    for cand in candidatos:
        if not cand or cand in vistos:
            continue
        vistos.add(cand)
        try:
            return json.loads(cand)
        except json.JSONDecodeError:
            pass
        try:
            return json.loads(remove_trailing_commas(cand))
        except json.JSONDecodeError:
            pass

    return None

def _normalizar_schema(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Garante que as chaves esperadas existam e com tipos adequados.
    """
    out = _schema_vazio()
    for k in _JSON_KEYS:
        if k in data:
            out[k] = data[k]

    # Tipagens mínimas
    # score_confiança como float
    try:
        out["score_confianca"] = float(out.get("score_confianca", 0.0))
    except Exception:
        out["score_confianca"] = 0.0

    # strings
    for k in ["tarefa_sugerida", "justificativa", "colaborador", "tipo_documento", "data_documento", "resumo"]:
        out[k] = "" if out.get(k) is None else str(out.get(k))

    return out

# === Função principal ===

def interpretar_com_ia(texto: str, tarefas: List[Dict[str, Any]], nome_pasta_origem: str = "") -> Dict[str, Any]:
    """
    Classifica documentos de RH/DP e retorna JSON estruturado.

    :param texto: conteúdo do documento (puro)
    :param tarefas: lista de tarefas (dicts com chave 'tarefa', 'tipo_evidencia', 'explicacao', 'endereco_pasta')
    :param nome_pasta_origem: nome da pasta onde o arquivo foi encontrado
    :return: dict com o schema esperado
    """

    # Formata a lista de tarefas para o prompt com detalhes ricos
    lista_tarefas_formatada = []
    for t in tarefas:
        nome = t.get("tarefa", "N/A")
        tipo = t.get("tipo_evidencia", "")
        expl = t.get("explicacao", "")
        pasta_esperada = t.get("endereco_pasta", "")
        
        # Extrai apenas o nome final da pasta esperada se for um caminho completo
        if pasta_esperada:
            pasta_esperada = os.path.basename(pasta_esperada)

        detalhes = f"- TAREFA: {nome}\n"
        if tipo:
            detalhes += f"  TIPO EVIDÊNCIA: {tipo}\n"
        if expl:
            detalhes += f"  EXPLICAÇÃO: {expl}\n"
        if pasta_esperada:
            detalhes += f"  PASTA ESPERADA: {pasta_esperada}\n"
        
        lista_tarefas_formatada.append(detalhes)

    prompt = f"""
Você é um assistente que classifica documentos do Departamento Pessoal.

Dado o conteúdo abaixo, identifique:
- Qual tarefa o documento representa
- Quem é o colaborador (se aplicável)
- Qual o tipo de documento
- A data do documento (formato: AAAA-MM-DD)
- Um resumo do conteúdo (até 3 linhas)

O arquivo foi encontrado na pasta: "{nome_pasta_origem}"
Use essa informação para correlacionar com a 'PASTA ESPERADA' das tarefas.

TAREFAS POSSÍVEIS:
{chr(10).join(lista_tarefas_formatada)}

DOCUMENTO:
{texto[:2000]}

Responda SOMENTE com um JSON válido no seguinte formato (sem explicações antes/depois):

{{
  "tarefa_sugerida": "<nome da tarefa ou vazio se nenhuma>",
  "score_confianca": <número entre 0.0 e 1.0>,
  "justificativa": "<texto curto>",
  "colaborador": "<nome do colaborador ou vazio>",
  "tipo_documento": "<tipo do documento>",
  "data_documento": "<AAAA-MM-DD>",
  "resumo": "<resumo curto do conteúdo>"
}}
""".strip()

    try:
        resp = client.chat.completions.create(
            model="gpt-4o",
            temperature=0.2,
            messages=[{"role": "user", "content": prompt}],
        )
        bruto = (resp.choices[0].message.content or "").strip()

        # === Parsing seguro (substitui o antigo eval) ===
        # (Motivo: eval falha com JSON puro e é inseguro). :contentReference[oaicite:2]{index=2}
        data = _tentar_json_loads(bruto)
        if not data:
            return _schema_vazio("JSON inválido retornado pela IA")

        return _normalizar_schema(data)

    except Exception as e:
        # Em caso de falha na API, retornamos schema vazio com justificativa
        return _schema_vazio(str(e))
