# scripts/monitoramento/normalizador_frequencia.py
import re, pandas as pd
from .debug import get_logger  # ⬅️ novo
log = get_logger("freq")

def interpretar_frequencia(valor) -> str:
    raw = valor  # guarda para log
    if pd.isna(valor):
        res = "mensal_sem_dia"
        log.debug(f"interpretar_frequencia | raw={raw!r} -> {res}")
        return res

    if not isinstance(valor, str):
        valor = str(valor)

    v = valor.strip().lower()
    if any(x in v for x in ["diaria", "diário", "diariamente"]):
        res = "diario"
        log.debug(f"interpretar_frequencia | raw={raw!r} -> {res}")
        return res
    if "semanal" in v:
        res = "semanal"
        log.debug(f"interpretar_frequencia | raw={raw!r} -> {res}")
        return res
    if "quinzenal" in v:
        res = "quinzenal"
        log.debug(f"interpretar_frequencia | raw={raw!r} -> {res}")
        return res

    m = re.search(r"(\d{1,2})", v)
    if m:
        dia = max(1, min(31, int(m.group(1))))
        res = f"mensal_dia{dia:02}"
        log.debug(f"interpretar_frequencia | raw={raw!r} -> {res}")
        return res

    if "mensal" in v and re.search(r"\d{1,2}", v) is None:
        res = "mensal"
        log.debug(f"interpretar_frequencia | raw={raw!r} -> {res}")
        return res

    res = "mensal_sem_dia"
    log.debug(f"interpretar_frequencia | raw={raw!r} -> {res}")
    return res
