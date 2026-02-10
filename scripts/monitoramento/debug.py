# scripts/monitoramento/debug.py
import os, logging
from logging.handlers import RotatingFileHandler

def get_logger(name="alplastic.monitoramento"):
    os.makedirs("logs", exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:  # evita handlers duplicados
        return logger
    logger.setLevel(logging.DEBUG)
    fh = RotatingFileHandler("logs/debug_monitoramento.log",
                             maxBytes=2_000_000, backupCount=3, encoding="utf-8")
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s | %(message)s")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger
