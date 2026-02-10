# scripts/monitoramento/tarefas_handler.py
from .normalizador_frequencia import interpretar_frequencia
from .calculador_status import calcular_status
from .historico_entregas import periodo_e_janela, consultar_evidencia
from datetime import datetime
import pandas as pd, re
import logging
from .debug import get_logger  # ⬅️ novo
from logging.handlers import RotatingFileHandler
import os

LOG_PATH = "logs/debug_monitoramento.log"
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

# Evita recriar múltiplos handlers
logger = logging.getLogger()
if not logger.handlers:
    handler = RotatingFileHandler(
        LOG_PATH,
        mode='a',
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding='utf-8',
        delay=True  # <<< evita travamento por arquivo em uso
    )
    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)

log = get_logger("handler")

def _extrair_dia(value):
    if pd.isna(value):
        return None
    # datetime-like
    if hasattr(value, "day"):
        try: return int(value.day)
        except: return None
    s = str(value).strip().replace(",", ".")
    # float tipo "20.0"
    try:
        f = float(s)
        if 1 <= int(f) <= 31: return int(f)
    except: pass
    # texto com dígitos ("20", "dia 20", "20/09")
    m = re.search(r"(\d{1,2})", s)
    return int(m.group(1)) if m else None

def gerar_lista_de_tarefas(df) -> list:
    tarefas = []
    agora = datetime.now().astimezone()
    for idx, row in df.iterrows():
        tarefa = str(row.get('TAREFA', '')).strip()
        freq_raw = row.get('FREQUENCIA', '')
        freq = interpretar_frequencia(freq_raw)

        data_limite_raw = row.get('DATA LIMITE', None)
        dia_alvo = _extrair_dia(data_limite_raw) if freq in ("mensal","mensal_sem_dia") else None

        # promove "mensal" → "mensal_diaNN" quando possível
        freq_before = freq
        if freq in ("mensal","mensal_sem_dia") and dia_alvo:
            freq = f"mensal_dia{dia_alvo:02}"

        # constrói data_limite (apenas para exibição/consistência)
        data_limite = None
        if dia_alvo:
            try:
                data_limite = agora.replace(day=dia_alvo, hour=0, minute=0, second=0, microsecond=0)
            except ValueError:
                # mês com menos dias → usa o último dia
                from calendar import monthrange
                ultimo = monthrange(agora.year, agora.month)[1]
                data_limite = agora.replace(day=ultimo, hour=0, minute=0, second=0, microsecond=0)

        # janela do período
        periodo_chave, jan_ini, jan_fim = periodo_e_janela(freq, agora, dia_alvo)


        

        # entrega registrada?
        entrega = consultar_evidencia(tarefa, periodo_chave) or {}
        status = calcular_status(data_limite, freq, agora)

        # 🔎 DEBUG linha a linha
        logging.debug(
            f"[row={idx}] TAREFA={tarefa!r} | FREQ_RAW={freq_raw!r} -> FREQ_NORM={freq_before} -> FREQ_FINAL={freq} | "
            f"DATA_LIMITE_RAW={data_limite_raw!r} -> DIA_ALVO={dia_alvo} -> DATA_LIMITE={data_limite} | "
            f"PERIODO={periodo_chave} | JANELA_INI={jan_ini.isoformat()} | JANELA_FIM={jan_fim.isoformat()} | "
            f"EVIDENCIA={bool(entrega.get('entregue'))} | STATUS={status}"
        )

        tarefa_dict = {
            "tarefa": tarefa,
            "frequencia": freq,
            "periodo_chave": periodo_chave,
            "janela_inicio": jan_ini.isoformat(),
            "janela_fim": jan_fim.isoformat(),
            "data_limite": data_limite,
            "evidencia_encontrada": bool(entrega.get("entregue")),
            "arquivo_evidencia": entrega.get("arquivo_evidencia"),
            "status": (
                "Entregue"
                if (entrega.get("entregue") and entrega.get("arquivo_evidencia"))
                else calcular_status(data_limite, freq, agora)
            ),
            "logs": [],
            "tipo_evidencia": str(row.get('TIPO EVIDENCIA', '')).strip(),
            "explicacao": str(row.get('EXPLICAÇÃO', '')).strip(),
            "endereco_pasta": str(row.get('ENDERECO_PASTA', '')).strip()
        }
        tarefas.append(tarefa_dict)
    return tarefas
