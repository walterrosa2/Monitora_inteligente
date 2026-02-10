import time
import os

log_path = os.path.join("logs", "evidencias.log")

if not os.path.exists(log_path):
    print("Arquivo de log ainda não existe.")
    exit(1)

print(f"📝 Monitorando: {log_path}\nPressione CTRL+C para encerrar.\n")

with open(log_path, "r", encoding="utf-8") as f:
    # Pula para o final do arquivo
    f.seek(0, os.SEEK_END)

    while True:
        line = f.readline()
        if not line:
            time.sleep(0.5)
            continue
        print(line, end='')
