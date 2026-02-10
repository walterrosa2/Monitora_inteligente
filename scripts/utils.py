# scripts/utils.py
import os

from datetime import datetime

def inicializar_pastas():
    os.makedirs("logs", exist_ok=True)
    os.makedirs("entrada", exist_ok=True)
    os.makedirs("saida", exist_ok=True)
    os.makedirs("config", exist_ok=True)


def calcular_status(data_limite, frequencia: str, hoje: datetime = datetime.today()) -> str:
    dia_atual = hoje.day
    semana_atual = hoje.weekday()  # 0=segunda, 6=domingo

    if frequencia == "diario":
        return "Em dia"

    elif frequencia == "semanal":
        return "Próximo a data execução - 1 dias" if semana_atual >= 4 else "Em dia"

    elif frequencia == "quinzenal":
        if dia_atual <= 15:
            dias_restantes = 15 - dia_atual
        else:
            dias_restantes = 30 - dia_atual

        if dias_restantes < 0:
            return "Atrasado"
        elif dias_restantes <= 1:
            return "Próximo a data execução - 1 dias"
        elif dias_restantes <= 2:
            return "Próximo a data execução - 2 dias"
        elif dias_restantes <= 5:
            return "Próximo a data execução - 5 dias"
        else:
            return "Em dia"

    elif isinstance(data_limite, (int, float)):
        try:
            data_limite_int = int(data_limite)
            dias_restantes = data_limite_int - dia_atual
            if dias_restantes < 0:
                return "Atrasado"
            elif dias_restantes <= 1:
                return "Próximo a data execução - 1 dias"
            elif dias_restantes <= 2:
                return "Próximo a data execução - 2 dias"
            elif dias_restantes <= 5:
                return "Próximo a data execução - 5 dias"
            else:
                return "Em dia"
        except ValueError:
            return "Indefinido"
    else:
        return "Indefinido"
