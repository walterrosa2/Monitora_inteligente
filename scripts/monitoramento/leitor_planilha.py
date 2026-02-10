# scripts/monitoramento/leitor_planilha.py
import pandas as pd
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


def carregar_planilha(caminho_arquivo: str) -> pd.DataFrame:
    try:
        df = pd.read_excel(caminho_arquivo, sheet_name='Planilha1')
        logging.info(f"Planilha carregada com sucesso: {caminho_arquivo}")

        # ⬇️ DEBUG linha a linha (tarefa, frequencia, data limite, tipos)
        log = get_logger("planilha")
        for i, row in df.iterrows():
            fl = row.get('FREQUENCIA')
            dl = row.get('DATA LIMITE')
            log.debug(f"[row={i}] TAREFA={row.get('TAREFA')!r} | "
                      f"FREQUENCIA={fl!r} ({type(fl).__name__}) | "
                      f"DATA_LIMITE={dl!r} ({type(dl).__name__})")

        return df
    except Exception as e:
        logging.error(f"Erro ao carregar planilha: {e}")
        raise
