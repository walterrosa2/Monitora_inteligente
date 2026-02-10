# scripts/monitoramento/calculador_status.py
from datetime import datetime
from zoneinfo import ZoneInfo
from .historico_entregas import periodo_e_janela
from .debug import get_logger  # ⬅️ novo

TZ = ZoneInfo("America/Sao_Paulo")
log = get_logger("status")

def _rotular(dias_restantes: float) -> str:
    if dias_restantes < 0: return "Atrasado"
    if dias_restantes <= 1: return "Próximo a data execução - 1 dias"
    if dias_restantes <= 2: return "Próximo a data execução - 2 dias"
    if dias_restantes <= 5: return "Próximo a data execução - 5 dias"
    return "Em dia"

def calcular_status(data_limite, frequencia: str, hoje: datetime | None = None) -> str:
    agora = (hoje or datetime.now(TZ)).astimezone(TZ)
    try:
        _, _, janela_fim = periodo_e_janela(frequencia, agora)
        delta_dias = (janela_fim - agora).total_seconds() / 86400.0
        rotulo = _rotular(delta_dias)
        log.debug(f"calcular_status | freq={frequencia} | data_limite={data_limite} | "
                  f"agora={agora.isoformat()} | fim={janela_fim.isoformat()} | "
                  f"delta_dias={delta_dias:.2f} | status={rotulo}")
        return rotulo
    except Exception as e:
        log.exception(f"calcular_status | erro inesperado: {e}")
        return "Indefinido"
