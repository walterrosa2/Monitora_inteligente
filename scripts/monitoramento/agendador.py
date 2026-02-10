# scripts/monitoramento/agendador.py

import schedule
import time
import threading
from scripts.monitoramento.atualizador_status import atualizar_status_de_todas_tarefas

def iniciar_agendamento():
    schedule.every().day.at("09:00").do(atualizar_status_de_todas_tarefas)

    def loop_agendador():
        while True:
            schedule.run_pending()
            time.sleep(60)  # Verifica a cada minuto

    t = threading.Thread(target=loop_agendador, daemon=True)
    t.start()
    print("🕒 Agendamento diário às 09:00 iniciado.")
