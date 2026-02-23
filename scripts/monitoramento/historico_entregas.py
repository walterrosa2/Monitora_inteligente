from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import os, json
import logging
from logging.handlers import RotatingFileHandler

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



TZ = ZoneInfo("America/Sao_Paulo")
HIST_PATH = "dados/historico_entregas.jsonl"
os.makedirs("dados", exist_ok=True)

@dataclass
class Entrega:
    tarefa: str
    frequencia: str
    periodo_chave: str
    janela_inicio: str
    janela_fim: str
    entregue: bool = False
    entregue_em: str | None = None
    arquivo_evidencia: str | None = None

def _week_key(dt: datetime) -> str:
    iso_year, iso_week, _ = dt.isocalendar()
    return f"{iso_year}-W{iso_week:02d}"

def _range_diario(base: datetime) -> tuple[datetime, datetime]:
    a = base.replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=TZ)
    b = a + timedelta(days=1) - timedelta(seconds=1)
    return a, b

def _range_semanal(base: datetime) -> tuple[datetime, datetime]:
    base = base.astimezone(TZ)
    seg = (base - timedelta(days=base.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    sex_18 = seg + timedelta(days=4, hours=18)
    return seg, sex_18

def _range_quinzenal(base: datetime) -> tuple[datetime, datetime, str]:
    from calendar import monthrange
    base = base.astimezone(TZ)
    dia = base.day
    if dia <= 15:
        ini = base.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        fim = base.replace(day=15, hour=18, minute=0, second=0, microsecond=0)
        key = f"{base.year}-{base.month:02d}-15"
    else:
        ini = base.replace(day=16, hour=0, minute=0, second=0, microsecond=0)
        _, ultimo_dia = monthrange(base.year, base.month)
        fim = base.replace(day=ultimo_dia, hour=18, minute=0, second=0, microsecond=0)
        key = f"{base.year}-{base.month:02d}-{ultimo_dia}"
    return ini, fim, key

def _range_mensal_dia(base: datetime, dia_alvo: int) -> tuple[datetime, datetime]:
    base = base.astimezone(TZ)
    ano, mes = base.year, base.month

    ini = base.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    try:
        fim = base.replace(day=dia_alvo, hour=18, minute=0, second=0, microsecond=0)
    except ValueError:
        from calendar import monthrange
        ultimo_dia = monthrange(ano, mes)[1]
        fim = base.replace(day=ultimo_dia, hour=18, minute=0, second=0, microsecond=0)

    return ini, fim

def periodo_e_janela(frequencia: str, data_ref: datetime, dia_alvo: int | None = None) -> tuple[str, datetime, datetime]:
    data_ref = data_ref.astimezone(TZ)
    f = frequencia.lower()

    # Logs de entrada
    logging.debug(f"periodo_e_janela | IN freq={f} | dia_alvo={dia_alvo} | data_ref={data_ref.isoformat()}")


    if f == "diario":
        a,b = _range_diario(data_ref)
        logging.debug(f"periodo_e_janela | BRANCH=diario | fim={b.isoformat()}")
        return (a.date().isoformat(), a, b)
    if f == "semanal":
        a,b = _range_semanal(data_ref)
        logging.debug(f"periodo_e_janela | BRANCH=semanal | fim={b.isoformat()}")
        return (_week_key(data_ref), a, b)
    if f == "quinzenal":
        a,b,key = _range_quinzenal(data_ref)
        logging.debug(f"periodo_e_janela | BRANCH=quinzenal | key={key} | fim={b.isoformat()}")
        return (key, a, b)
    if f.startswith("mensal_dia"):
        dia = int(f.split("mensal_dia")[1])
        a,b = _range_mensal_dia(data_ref, dia)
        logging.debug(f"periodo_e_janela | BRANCH=mensal_dia | dia={dia} | fim={b.isoformat()}")
        return (f"{data_ref.year}-{data_ref.month:02d}", a, b)

    # ✅ Failsafe: “mensal” com dia_alvo informado
    if f == "mensal" and dia_alvo is not None:
        a,b = _range_mensal_dia(data_ref, dia_alvo)
        logging.debug(f"periodo_e_janela | BRANCH=mensal+dia_alvo | dia={dia_alvo} | fim={b.isoformat()}")
        return (f"{data_ref.year}-{data_ref.month:02d}", a, b)

    # Fallback para mensal_sem_dia -> último dia do mês às 18h
    from calendar import monthrange
    _, last_day = monthrange(data_ref.year, data_ref.month)
    
    a = data_ref.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    b = data_ref.replace(day=last_day, hour=18, minute=0, second=0, microsecond=0)
    logging.warning(f"periodo_e_janela | BRANCH=fallback_mensal_sem_dia | fim={b.isoformat()} (verifique freq/dia)")
    return (f"{data_ref.year}-{data_ref.month:02d}", a, b)

def registrar_entrega(tarefa: str, frequencia: str, periodo_chave: str,
                      janela_inicio: datetime, janela_fim: datetime,
                      arquivo_evidencia: str | None = None,
                      entregue_em: datetime | None = None) -> None:
    rec = Entrega(
        tarefa=tarefa,
        frequencia=frequencia,
        periodo_chave=periodo_chave,
        janela_inicio=janela_inicio.isoformat(),
        janela_fim=janela_fim.isoformat(),
        entregue=arquivo_evidencia is not None,
        entregue_em=(entregue_em or datetime.now(TZ)).isoformat() if arquivo_evidencia else None,
        arquivo_evidencia=arquivo_evidencia
    )
    with open(HIST_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(rec), ensure_ascii=False) + "\n")

def consultar_entrega(tarefa: str, periodo_chave: str) -> dict | None:
    if not os.path.exists(HIST_PATH):
        return None
    with open(HIST_PATH, "r", encoding="utf-8") as f:
        for line in reversed(list(f)):
            try:
                doc = json.loads(line)
                if doc.get("tarefa")==tarefa and doc.get("periodo_chave")==periodo_chave:
                    return doc
            except json.JSONDecodeError:
                continue
    return None

def consultar_evidencia(tarefa: str, periodo_chave: str) -> dict | None:
    """
    Consulta se existe evidência registrada no evidencias.jsonl
    para a tarefa informada.
    Retorna dict com { "entregue": bool, "arquivo_evidencia": str }
    """
    jsonl_path = "dados/evidencias.jsonl"
    if not os.path.exists(jsonl_path):
        return None

    try:
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for linha in reversed(list(f)):
                try:
                    registro = json.loads(linha)
                    if registro.get("classificacao_ia", "").strip().lower() == tarefa.strip().lower():
                        return {
                            "entregue": True,
                            "arquivo_evidencia": registro.get("origem_arquivo", "")
                        }
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"[ERRO] Falha ao ler evidencias.jsonl: {e}")
        return None

    return None

