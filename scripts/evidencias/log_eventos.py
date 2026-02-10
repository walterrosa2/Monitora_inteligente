import os, datetime

def log_evento(tipo, mensagem):
    os.makedirs("logs", exist_ok=True)
    caminho = "logs/debug_monitoramento.log"
    with open(caminho, "a", encoding="utf-8") as f:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{ts}] [{tipo.upper()}] {mensagem}\n")

